from typing import List

from pydantic import Field

from backend.app.schemas.common import StrictSchema


class XiaohongshuContentCandidate(StrictSchema):
    version_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    topic_tags: List[str] = Field(min_length=1)
    cover_suggestion: str = Field(min_length=1)
    strategy_tags: List[str] = Field(min_length=1)
    revision_reason: str = Field(min_length=1)
    risk_warning: str = Field(min_length=1)
    publishing_suggestion: str = Field(min_length=1)
