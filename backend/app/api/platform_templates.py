from fastapi import APIRouter, HTTPException

from backend.app.schemas.platform_template import PlatformTemplateConfig
from backend.app.services.platform_template_loader import PlatformTemplateLoader, PlatformTemplateNotFoundError

router = APIRouter(prefix="/platform-templates", tags=["platform-templates"])


@router.get("/{platform}", response_model=PlatformTemplateConfig)
async def get_platform_template(platform: str) -> PlatformTemplateConfig:
    try:
        return PlatformTemplateLoader().get_template(platform)
    except PlatformTemplateNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
