from enum import Enum
from typing import List

from pydantic import Field

from backend.app.schemas.common import StrictSchema
from backend.app.schemas.conflict import ConflictType


class AdjustmentAction(str, Enum):
    reduce_risk = "reduce_risk"
    enhance_user_relevance = "enhance_user_relevance"
    improve_spread = "improve_spread"
    preserve_strength = "preserve_strength"


class StrategyAdjustmentInstruction(StrictSchema):
    candidate_version_id: str = Field(min_length=1)
    source_conflict_type: ConflictType
    priority: int = Field(ge=1, le=100)
    action: AdjustmentAction
    instruction: str = Field(min_length=1)
    rationale: str = Field(min_length=1)
    preserve: List[str] = Field(default_factory=list)
    avoid: List[str] = Field(min_length=1)
