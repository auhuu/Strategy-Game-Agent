from typing import Any, Dict

from pydantic import BaseModel, ConfigDict, Field


class StrictSchema(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ScoreBreakdown(StrictSchema):
    creator_score: int = Field(ge=0, le=100)
    user_score: int = Field(ge=0, le=100)
    platform_score: int = Field(ge=0, le=100)
    overall_score: int = Field(ge=0, le=100)


class RawAgentOutput(StrictSchema):
    agent_name: str = Field(min_length=1)
    raw_payload: Dict[str, Any] = Field(default_factory=dict)
