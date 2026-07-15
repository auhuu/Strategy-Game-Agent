from typing import List, Optional

from pydantic import Field

from backend.app.schemas.common import StrictSchema
from backend.app.schemas.enums import PlatformName, TaskMode, TaskStatus, UserProfileType


class UserInput(StrictSchema):
    content_goal: str = Field(min_length=1)
    platform: PlatformName = PlatformName.xiaohongshu
    user_profile: UserProfileType = UserProfileType.auto
    existing_content: Optional[str] = None
    optimization_goal: Optional[str] = None
    constraints: List[str] = Field(default_factory=list)
    mode: TaskMode = TaskMode.single_round
    status: TaskStatus = TaskStatus.pending
