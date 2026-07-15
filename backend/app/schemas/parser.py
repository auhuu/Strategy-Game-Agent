from typing import List, Optional

from pydantic import Field

from backend.app.schemas.common import StrictSchema
from backend.app.schemas.enums import PlatformName, UserProfileType


class ParsedTask(StrictSchema):
    content_goal: str = Field(min_length=1)
    platform: PlatformName = PlatformName.xiaohongshu
    content_type: str = Field(min_length=1)
    user_profile: UserProfileType
    profile_source: str = Field(pattern="^(user_specified|system_inferred)$")
    target_audience: str = Field(min_length=1)
    constraints: List[str] = Field(default_factory=list)
    topic: str = Field(min_length=1)
    raw_input: str = Field(min_length=1)
    existing_content: Optional[str] = None
    optimization_goal: Optional[str] = None
