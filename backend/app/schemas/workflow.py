from typing import Dict, List

from pydantic import Field

from backend.app.schemas.adjustment import StrategyAdjustmentInstruction
from backend.app.schemas.common import StrictSchema
from backend.app.schemas.convergence import ConvergenceResult
from backend.app.schemas.conflict import ConflictPoint
from backend.app.schemas.content import XiaohongshuContentCandidate
from backend.app.schemas.enums import TaskStatus
from backend.app.schemas.optimization import OptimizationDetectionResult
from backend.app.schemas.parser import ParsedTask
from backend.app.schemas.results import CreatorAgentOutput, PlatformEvaluationResult, UserSimulationResult
from backend.app.schemas.scoring import ScoringResult


class WorkflowNodeOutput(StrictSchema):
    node_name: str = Field(min_length=1)
    output_type: str = Field(min_length=1)
    structured_output: Dict = Field(default_factory=dict)


class SingleRoundWorkflowResult(StrictSchema):
    task_id: str = Field(min_length=1)
    round_number: int = Field(default=1, ge=1)
    status: TaskStatus = TaskStatus.completed
    parsed_task: ParsedTask
    optimization: OptimizationDetectionResult
    creator_outputs: List[CreatorAgentOutput] = Field(min_length=1)
    user_results: List[UserSimulationResult] = Field(min_length=1)
    platform_results: List[PlatformEvaluationResult] = Field(min_length=1)
    scoring_result: ScoringResult
    conflict_points: List[ConflictPoint] = Field(default_factory=list)
    adjustment_instructions: List[StrategyAdjustmentInstruction] = Field(default_factory=list)
    recommended_candidate: XiaohongshuContentCandidate
    modification_reason: str = Field(min_length=1)
    node_outputs: List[WorkflowNodeOutput] = Field(min_length=1)


class DeepModeWorkflowResult(StrictSchema):
    task_id: str = Field(min_length=1)
    status: TaskStatus = TaskStatus.completed
    max_rounds: int = Field(ge=2, le=3)
    rounds: List[SingleRoundWorkflowResult] = Field(min_length=2, max_length=3)
    final_recommendation: XiaohongshuContentCandidate
    ranked_candidate_version_ids: List[str] = Field(min_length=1)
    convergence: ConvergenceResult
    strategy_path: List[str] = Field(min_length=1)
