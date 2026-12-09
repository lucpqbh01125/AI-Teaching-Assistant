"""Template routes delegating to TemplateServiceInterface."""

from typing import List, Optional

from fastapi import APIRouter, Depends, Path, Query

from core.constants import TemplateCategory
from dependencies.deps import PaginationParams, get_current_user, get_pagination
from dependencies.services import get_template_service
from models.user import User
from schemas.template import (
    Template,
    TemplateCreate,
    TemplatePreviewRequest,
    TemplatePreviewResponse,
    TemplateUpdate,
)
from services.interfaces import TemplateServiceInterface

router = APIRouter()


@router.post("", response_model=Template)
@router.post("/", response_model=Template, include_in_schema=False)
def create_template(
    template: TemplateCreate,
    template_service: TemplateServiceInterface = Depends(get_template_service),
    current_user: User = Depends(get_current_user),
):
    return template_service.create_template(template, current_user.id)


@router.get("", response_model=List[Template])
@router.get("/", response_model=List[Template], include_in_schema=False)
def list_templates(
    category: Optional[TemplateCategory] = Query(default=None),
    pagination: PaginationParams = Depends(get_pagination),
    template_service: TemplateServiceInterface = Depends(get_template_service),
    current_user: User = Depends(get_current_user),
):
    return template_service.get_templates(
        category=category.value if category else None,
        user_id=current_user.id,
        skip=pagination.skip,
        limit=pagination.limit,
    )


@router.get("/{template_id}", response_model=Template)
def get_template(
    template_id: int = Path(..., gt=0),
    template_service: TemplateServiceInterface = Depends(get_template_service),
    current_user: User = Depends(get_current_user),
):
    return template_service.get_template(template_id, current_user.id)


@router.put("/{template_id}", response_model=Template)
def update_template(
    template_update: TemplateUpdate,
    template_id: int = Path(..., gt=0),
    template_service: TemplateServiceInterface = Depends(get_template_service),
    current_user: User = Depends(get_current_user),
):
    return template_service.update_template(
        template_id, template_update, current_user.id
    )


@router.delete("/{template_id}")
def delete_template(
    template_id: int = Path(..., gt=0),
    template_service: TemplateServiceInterface = Depends(get_template_service),
    current_user: User = Depends(get_current_user),
):
    template_service.delete_template(template_id, current_user.id)
    return {"message": "Template deleted successfully"}


@router.post("/{template_id}/preview", response_model=TemplatePreviewResponse)
def preview_template(
    preview_request: TemplatePreviewRequest,
    template_id: int = Path(..., gt=0),
    template_service: TemplateServiceInterface = Depends(get_template_service),
    current_user: User = Depends(get_current_user),
):
    return template_service.preview_template(
        template_id, preview_request, current_user.id
    )
