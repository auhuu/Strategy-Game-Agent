from enum import Enum
from typing import List

from pydantic import Field

from backend.app.schemas.common import StrictSchema


class OptimizationTarget(str, Enum):
    topic = "topic"
    title = "title"
    opening = "opening"
    structure = "structure"
    body = "body"
    full_content = "full_content"


class OptimizationDetectionResult(StrictSchema):
    primary_target: OptimizationTarget
    secondary_targets: List[OptimizationTarget] = Field(default_factory=list)
    reason: str = Field(min_length=1)
    evidence: List[str] = Field(min_length=1)
