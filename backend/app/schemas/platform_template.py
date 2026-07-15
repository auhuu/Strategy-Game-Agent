from typing import List

from pydantic import Field

from backend.app.schemas.common import StrictSchema
from backend.app.schemas.enums import RiskLevel


class ScoringDimension(StrictSchema):
    key: str = Field(min_length=1)
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    weight: float = Field(ge=0, le=1)


class RiskRule(StrictSchema):
    key: str = Field(min_length=1)
    name: str = Field(min_length=1)
    level: RiskLevel
    description: str = Field(min_length=1)
    patterns: List[str] = Field(min_length=1)


class PromptFragments(StrictSchema):
    evaluation_focus: List[str] = Field(min_length=1)
    risk_review: List[str] = Field(min_length=1)
    improvement_guidance: List[str] = Field(min_length=1)


class PlatformTemplateConfig(StrictSchema):
    platform: str = Field(min_length=1)
    version: str = Field(min_length=1)
    name: str = Field(min_length=1)
    scoring_dimensions: List[ScoringDimension] = Field(min_length=1)
    risk_rules: List[RiskRule] = Field(min_length=1)
    prompt_fragments: PromptFragments


class RiskMatch(StrictSchema):
    rule_key: str = Field(min_length=1)
    rule_name: str = Field(min_length=1)
    level: RiskLevel
    matched_patterns: List[str] = Field(min_length=1)
