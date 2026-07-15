from typing import List

from pydantic import Field

from backend.app.schemas.common import StrictSchema
from backend.app.schemas.enums import RiskLevel


class CandidateScore(StrictSchema):
    candidate_version_id: str = Field(min_length=1)
    creator_score: int = Field(ge=0, le=100)
    user_score: int = Field(ge=0, le=100)
    platform_score: int = Field(ge=0, le=100)
    overall_score: int = Field(ge=0, le=100)
    rank: int = Field(ge=1)
    risk_level: RiskLevel
    risk_penalty: int = Field(ge=0, le=100)
    scoring_reason: str = Field(min_length=1)


class ScoringResult(StrictSchema):
    candidate_scores: List[CandidateScore] = Field(min_length=1)
    ranked_candidate_version_ids: List[str] = Field(min_length=1)
    recommended_candidate_version_id: str = Field(min_length=1)
