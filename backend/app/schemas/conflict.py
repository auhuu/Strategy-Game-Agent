from enum import Enum
from typing import List

from pydantic import Field

from backend.app.schemas.common import StrictSchema


class ConflictType(str, Enum):
    click_vs_platform_risk = "click_vs_platform_risk"
    platform_vs_user_interest = "platform_vs_user_interest"
    content_value_vs_spread = "content_value_vs_spread"
    no_major_conflict = "no_major_conflict"


class ConflictPoint(StrictSchema):
    conflict_type: ConflictType
    candidate_version_id: str = Field(min_length=1)
    severity: int = Field(ge=0, le=100)
    explanation: str = Field(min_length=1)
    evidence: List[str] = Field(min_length=1)
