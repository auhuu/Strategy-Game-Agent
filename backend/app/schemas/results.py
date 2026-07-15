from typing import List

from pydantic import Field

from backend.app.schemas.common import ScoreBreakdown, StrictSchema
from backend.app.schemas.content import XiaohongshuContentCandidate
from backend.app.schemas.enums import RiskLevel, TaskStatus, UserProfileType


class CreatorAgentOutput(StrictSchema):
    candidate: XiaohongshuContentCandidate
    click_attractiveness_score: int = Field(ge=0, le=100)
    conversion_potential_score: int = Field(ge=0, le=100)
    spread_potential_score: int = Field(ge=0, le=100)
    strategy_rationale: str = Field(min_length=1)


class UserSimulationResult(StrictSchema):
    candidate_version_id: str = Field(min_length=1)
    user_profile: UserProfileType
    click_probability: float = Field(ge=0, le=1)
    reading_completion_tendency: int = Field(ge=0, le=100)
    interest_match_score: int = Field(ge=0, le=100)
    trust_score: int = Field(ge=0, le=100)
    content_value_score: int = Field(ge=0, le=100)
    attraction_points: List[str] = Field(default_factory=list)
    drop_off_points: List[str] = Field(default_factory=list)
    feedback_reason: str = Field(min_length=1)


class PlatformEvaluationResult(StrictSchema):
    candidate_version_id: str = Field(min_length=1)
    platform_score: int = Field(ge=0, le=100)
    recommendation_strength: int = Field(ge=0, le=100)
    risk_level: RiskLevel
    risk_reasons: List[str] = Field(default_factory=list)
    content_quality_score: int = Field(ge=0, le=100)
    user_experience_score: int = Field(ge=0, le=100)
    quality_improvement_suggestions: List[str] = Field(default_factory=list)


class AgentRoundResult(StrictSchema):
    task_id: str = Field(min_length=1)
    round_number: int = Field(ge=1)
    status: TaskStatus = TaskStatus.completed
    creator_outputs: List[CreatorAgentOutput] = Field(min_length=1)
    user_results: List[UserSimulationResult] = Field(min_length=1)
    platform_results: List[PlatformEvaluationResult] = Field(min_length=1)
    score_breakdown: ScoreBreakdown
    conflict_points: List[str] = Field(default_factory=list)
    adjustment_suggestions: List[str] = Field(default_factory=list)


class FinalRecommendation(StrictSchema):
    task_id: str = Field(min_length=1)
    status: TaskStatus = TaskStatus.completed
    final_candidate: XiaohongshuContentCandidate
    ranked_candidate_version_ids: List[str] = Field(min_length=1)
    score_breakdown: ScoreBreakdown
    conflict_summary: str = Field(min_length=1)
    strategy_path: List[str] = Field(default_factory=list)
    next_step_suggestions: List[str] = Field(default_factory=list)
