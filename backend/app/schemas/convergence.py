from enum import Enum
from typing import List, Optional

from pydantic import Field

from backend.app.schemas.common import StrictSchema


class ConvergenceStatus(str, Enum):
    converged = "converged"
    max_round_reached = "max_round_reached"
    not_converged = "not_converged"


class ConvergenceResult(StrictSchema):
    status: ConvergenceStatus
    converged: bool
    reason: str = Field(min_length=1)
    final_candidate_version_id: str = Field(min_length=1)
    stable_top_candidate: bool = False
    score_delta: Optional[int] = None
    strategy_path: List[str] = Field(min_length=1)
