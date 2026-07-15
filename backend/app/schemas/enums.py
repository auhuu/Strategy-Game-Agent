from enum import Enum


class AgentName(str, Enum):
    creator = "creator"
    user = "user"
    platform = "platform"


class PlatformName(str, Enum):
    xiaohongshu = "xiaohongshu"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TaskMode(str, Enum):
    single_round = "single_round"
    deep = "deep"


class TaskStatus(str, Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    queued = "queued"


class UserProfileType(str, Enum):
    auto = "auto"
    emotional = "emotional"
    rational = "rational"
    benefit_oriented = "benefit_oriented"
    trend_following = "trend_following"
