"""Standalone single-replica scheduler worker entrypoint for production deployments."""

import logging
import signal
import time

from core.config import settings
from core.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("app.worker.scheduler")


def main() -> None:
    settings.validate_security()
    running = True

    def _handle_signal(signum, _frame) -> None:
        nonlocal running
        logger.info("Received signal %s; shutting down scheduler worker", signum)
        running = False

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    start_scheduler()
    try:
        while running:
            time.sleep(1)
    finally:
        stop_scheduler(wait=True)
        logger.info("Scheduler worker exited cleanly")


if __name__ == "__main__":
    main()
