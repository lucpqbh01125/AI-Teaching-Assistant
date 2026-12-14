"""Configurable async LLM provider supporting Gemini, OpenAI-compatible/Ollama, and legacy AI_SERVICE_URL."""

import asyncio
import logging
from typing import Dict, List, Optional

import httpx

from core.config import settings
from core.constants import CHAT_HISTORY_CONTEXT_LIMIT, CHAT_ROLE_AI, LLM_CONNECT_TIMEOUT_SECONDS

logger = logging.getLogger(__name__)

_shared_client: Optional[httpx.AsyncClient] = None
_shared_client_loop: Optional[asyncio.AbstractEventLoop] = None


def _current_loop() -> Optional[asyncio.AbstractEventLoop]:
    try:
        return asyncio.get_running_loop()
    except RuntimeError:
        return None


def get_http_client() -> httpx.AsyncClient:
    global _shared_client, _shared_client_loop
    running_loop = _current_loop()
    if (
        _shared_client is None
        or _shared_client.is_closed
        or _shared_client_loop is not running_loop
    ):
        stale_client = _shared_client
        stale_loop = _shared_client_loop
        if (
            stale_client is not None
            and not stale_client.is_closed
            and stale_loop is not None
            and not stale_loop.is_closed()
        ):
            try:
                stale_loop.call_soon_threadsafe(
                    lambda client=stale_client: asyncio.ensure_future(client.aclose())
                )
            except RuntimeError:
                pass
        connect_timeout = min(LLM_CONNECT_TIMEOUT_SECONDS, float(settings.AI_TIMEOUT_SECONDS))
        _shared_client = httpx.AsyncClient(
            timeout=httpx.Timeout(float(settings.AI_TIMEOUT_SECONDS), connect=connect_timeout)
        )
        _shared_client_loop = running_loop
    return _shared_client


async def close_http_client() -> None:
    global _shared_client, _shared_client_loop
    if _shared_client is not None and not _shared_client.is_closed:
        await _shared_client.aclose()
    _shared_client = None
    _shared_client_loop = None


class LLMProvider:
    """Routes chat completions to the configured LLM provider with graceful fallback."""

    def _resolve_provider(self) -> str:
        provider = settings.AI_PROVIDER
        if provider and provider != "auto":
            return provider
        if settings.GEMINI_API_KEY:
            return "gemini"
        if settings.OPENAI_API_KEY or (
            settings.OPENAI_BASE_URL
            and settings.OPENAI_BASE_URL != "https://api.openai.com/v1"
        ):
            return "openai"
        if settings.AI_SERVICE_URL:
            return "external"
        return "fallback"

    async def generate_reply(
        self,
        *,
        system_prompt: str,
        user_message: str,
        history: List[Dict[str, str]],
        user_id: int,
    ) -> Optional[str]:
        provider = self._resolve_provider()
        if provider == "fallback":
            return None

        try:
            if provider == "gemini":
                return await self._call_gemini(system_prompt, user_message, history)
            if provider in {"openai", "ollama"}:
                return await self._call_openai_compatible(system_prompt, user_message, history)
            if provider == "external":
                return await self._call_external_service(user_id, user_message, history)
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "LLM provider '%s' returned HTTP %s",
                provider,
                exc.response.status_code,
            )
            return None
        except Exception as exc:
            logger.warning(
                "LLM provider '%s' failed (%s: %s)",
                provider,
                type(exc).__name__,
                exc,
            )
            return None

        return None

    async def _call_gemini(
        self,
        system_prompt: str,
        user_message: str,
        history: List[Dict[str, str]],
    ) -> Optional[str]:
        if not settings.GEMINI_API_KEY:
            return None

        model = settings.AI_MODEL or "gemini-2.0-flash"
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent"
        )
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": settings.GEMINI_API_KEY,
        }
        contents = []
        for item in history[-CHAT_HISTORY_CONTEXT_LIMIT:]:
            role = "model" if item.get("role") == CHAT_ROLE_AI else "user"
            contents.append({"role": role, "parts": [{"text": item.get("content", "")}]})
        contents.append({"role": "user", "parts": [{"text": user_message}]})

        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 1200},
        }
        client = get_http_client()
        resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts).strip()
        return text or None

    async def _call_openai_compatible(
        self,
        system_prompt: str,
        user_message: str,
        history: List[Dict[str, str]],
    ) -> Optional[str]:
        base_url = (settings.OPENAI_BASE_URL or "https://api.openai.com/v1").rstrip("/")
        url = f"{base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if settings.OPENAI_API_KEY:
            headers["Authorization"] = f"Bearer {settings.OPENAI_API_KEY}"

        messages = [{"role": "system", "content": system_prompt}]
        for item in history[-CHAT_HISTORY_CONTEXT_LIMIT:]:
            role = "assistant" if item.get("role") == CHAT_ROLE_AI else "user"
            messages.append({"role": role, "content": item.get("content", "")})
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": settings.AI_MODEL or "gpt-4o-mini",
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 1200,
        }
        client = get_http_client()
        resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        choices = data.get("choices") or []
        if not choices:
            return None
        content = choices[0].get("message", {}).get("content", "")
        return content.strip() if isinstance(content, str) and content.strip() else None

    async def _call_external_service(
        self,
        user_id: int,
        user_message: str,
        history: List[Dict[str, str]],
    ) -> Optional[str]:
        if not settings.AI_SERVICE_URL:
            return None
        url = f"{settings.AI_SERVICE_URL.rstrip('/')}/chat"
        payload = {
            "user_id": user_id,
            "message": user_message,
            "history": history[-CHAT_HISTORY_CONTEXT_LIMIT:],
        }
        client = get_http_client()
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        reply = (
            data.get("reply")
            or data.get("answer")
            or data.get("output")
            or data.get("message")
        )
        return reply.strip() if isinstance(reply, str) and reply.strip() else None


llm_provider = LLMProvider()
