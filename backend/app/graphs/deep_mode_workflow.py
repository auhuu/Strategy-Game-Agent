from typing import Dict, Iterable, List, Optional

from sqlalchemy.orm import Session

from backend.app.agents.creator_agent import CreatorAgent
from backend.app.agents.platform_agent import PlatformAgent
from backend.app.agents.user_agent import UserAgent
from backend.app.models.agent_evaluation import AgentEvaluation
from backend.app.models.candidate import ContentCandidate
from backend.app.models.round import GameRound
from backend.app.models.task import OptimizationTask
from backend.app.schemas.adjustment import StrategyAdjustmentInstruction
from backend.app.schemas.content import XiaohongshuContentCandidate
from backend.app.schemas.enums import TaskMode, TaskStatus
from backend.app.schemas.results import CreatorAgentOutput, PlatformEvaluationResult, UserSimulationResult
from backend.app.schemas.scoring import ScoringResult
from backend.app.schemas.task import UserInput
from backend.app.schemas.workflow import DeepModeWorkflowResult, SingleRoundWorkflowResult, WorkflowNodeOutput
from backend.app.services.conflict_detector import ConflictDetector
from backend.app.services.convergence_detector import ConvergenceDetector
from backend.app.services.optimization_detector import OptimizationDetector
from backend.app.services.scoring_engine import ScoringEngine
from backend.app.services.strategy_adjustment_generator import StrategyAdjustmentGenerator
from backend.app.services.task_parser import TaskParser


class DeepModeWorkflow:
    """Synchronous deep-mode workflow. Convergence is intentionally left for step 18."""

    def __init__(
        self,
        task_parser: Optional[TaskParser] = None,
        optimization_detector: Optional[OptimizationDetector] = None,
        creator_agent: Optional[CreatorAgent] = None,
        user_agent: Optional[UserAgent] = None,
        platform_agent: Optional[PlatformAgent] = None,
        scoring_engine: Optional[ScoringEngine] = None,
        conflict_detector: Optional[ConflictDetector] = None,
        adjustment_generator: Optional[StrategyAdjustmentGenerator] = None,
        convergence_detector: Optional[ConvergenceDetector] = None,
    ) -> None:
        self.task_parser = task_parser or TaskParser()
        self.optimization_detector = optimization_detector or OptimizationDetector()
        self.creator_agent = creator_agent or CreatorAgent()
        self.user_agent = user_agent or UserAgent()
        self.platform_agent = platform_agent or PlatformAgent()
        self.scoring_engine = scoring_engine or ScoringEngine()
        self.conflict_detector = conflict_detector or ConflictDetector()
        self.adjustment_generator = adjustment_generator or StrategyAdjustmentGenerator()
        self.convergence_detector = convergence_detector or ConvergenceDetector()

    def run(
        self,
        raw_input: str,
        db_session: Optional[Session] = None,
        user_input: Optional[UserInput] = None,
        max_rounds: int = 3,
        task_id: Optional[str] = None,
    ) -> DeepModeWorkflowResult:
        if max_rounds < 2 or max_rounds > 3:
            raise ValueError("Deep mode max_rounds must be between 2 and 3.")

        parsed_task = self.task_parser.parse(raw_input, user_input=user_input)
        optimization = self.optimization_detector.detect(raw_input, parsed_task=parsed_task)
        persisted_task = self._create_task(db_session, raw_input, parsed_task) if db_session is not None else None
        persisted_task_id = str(persisted_task.id) if persisted_task is not None else (task_id or "mock-deep-task")

        rounds: List[SingleRoundWorkflowResult] = []
        previous_adjustments: List[StrategyAdjustmentInstruction] = []

        for round_number in range(1, max_rounds + 1):
            round_result = self._run_round(
                round_number=round_number,
                task_id=persisted_task_id,
                parsed_task=parsed_task,
                optimization=optimization,
                previous_adjustments=previous_adjustments,
                db_session=db_session,
                persisted_task=persisted_task,
            )
            rounds.append(round_result)
            previous_adjustments = round_result.adjustment_instructions

        if db_session is not None and persisted_task is not None:
            persisted_task.status = TaskStatus.completed.value
            db_session.commit()

        final_round = rounds[-1]
        convergence = self.convergence_detector.detect(rounds, max_rounds=max_rounds)
        return DeepModeWorkflowResult(
            task_id=persisted_task_id,
            status=TaskStatus.completed,
            max_rounds=max_rounds,
            rounds=rounds,
            final_recommendation=final_round.recommended_candidate,
            ranked_candidate_version_ids=final_round.scoring_result.ranked_candidate_version_ids,
            convergence=convergence,
            strategy_path=convergence.strategy_path,
        )

    def _run_round(
        self,
        round_number: int,
        task_id: str,
        parsed_task,
        optimization,
        previous_adjustments: List[StrategyAdjustmentInstruction],
        db_session: Optional[Session],
        persisted_task: Optional[OptimizationTask],
    ) -> SingleRoundWorkflowResult:
        node_outputs: List[WorkflowNodeOutput] = [
            self._node_output("task_parser", parsed_task),
            self._node_output("optimization_detector", optimization),
        ]

        creator_outputs = self._with_round_version_ids(
            self.creator_agent.generate(parsed_task, optimization),
            round_number,
            previous_adjustments,
        )
        node_outputs.append(self._node_output("creator_agent", creator_outputs))

        candidates = [output.candidate for output in creator_outputs]
        user_results = self.user_agent.evaluate(candidates, parsed_task.user_profile)
        node_outputs.append(self._node_output("user_agent", user_results))

        platform_results = self.platform_agent.evaluate(candidates)
        node_outputs.append(self._node_output("platform_agent", platform_results))

        scoring_result = self.scoring_engine.score(creator_outputs, user_results, platform_results)
        node_outputs.append(self._node_output("scoring_engine", scoring_result))

        conflict_points = self.conflict_detector.detect(creator_outputs, user_results, platform_results)
        node_outputs.append(self._node_output("conflict_detector", conflict_points))

        adjustment_instructions = self.adjustment_generator.generate(conflict_points)
        node_outputs.append(self._node_output("strategy_adjustment_generator", adjustment_instructions))

        recommended_creator = self._recommended_creator(creator_outputs, scoring_result)
        node_outputs.append(
            WorkflowNodeOutput(
                node_name="final_report",
                output_type="dict",
                structured_output={
                    "round_number": round_number,
                    "recommended_candidate_version_id": scoring_result.recommended_candidate_version_id,
                    "ranked_candidate_version_ids": scoring_result.ranked_candidate_version_ids,
                    "conflict_count": len(conflict_points),
                    "adjustment_instruction_count": len(adjustment_instructions),
                    "modification_reason": recommended_creator.candidate.revision_reason,
                },
            )
        )

        if db_session is not None and persisted_task is not None:
            self._persist_round(
                db_session,
                persisted_task,
                round_number,
                creator_outputs,
                user_results,
                platform_results,
                scoring_result,
                conflict_points,
                adjustment_instructions,
                node_outputs,
            )

        return SingleRoundWorkflowResult(
            task_id=task_id,
            round_number=round_number,
            status=TaskStatus.completed,
            parsed_task=parsed_task,
            optimization=optimization,
            creator_outputs=creator_outputs,
            user_results=user_results,
            platform_results=platform_results,
            scoring_result=scoring_result,
            conflict_points=conflict_points,
            adjustment_instructions=adjustment_instructions,
            recommended_candidate=recommended_creator.candidate,
            modification_reason=recommended_creator.candidate.revision_reason,
            node_outputs=node_outputs,
        )

    def _create_task(self, db_session: Session, raw_input: str, parsed_task) -> OptimizationTask:
        task = OptimizationTask(
            content_goal=parsed_task.content_goal,
            platform=parsed_task.platform.value,
            mode=TaskMode.deep.value,
            status=TaskStatus.running.value,
            existing_content=parsed_task.existing_content or raw_input,
            optimization_goal=parsed_task.optimization_goal,
            constraints=parsed_task.constraints,
        )
        db_session.add(task)
        db_session.flush()
        return task

    def _persist_round(
        self,
        db_session: Session,
        task: OptimizationTask,
        round_number: int,
        creator_outputs: List[CreatorAgentOutput],
        user_results: List[UserSimulationResult],
        platform_results: List[PlatformEvaluationResult],
        scoring_result: ScoringResult,
        conflict_points,
        adjustment_instructions,
        node_outputs: List[WorkflowNodeOutput],
    ) -> None:
        scores_by_version = {score.candidate_version_id: score for score in scoring_result.candidate_scores}
        candidates_by_version: Dict[str, ContentCandidate] = {}

        for creator_output in creator_outputs:
            candidate = creator_output.candidate
            db_candidate = ContentCandidate(
                task=task,
                version_id=candidate.version_id,
                title=candidate.title,
                body=candidate.body,
                topic_tags=candidate.topic_tags,
                cover_suggestion=candidate.cover_suggestion,
                strategy_tags=candidate.strategy_tags,
                revision_reason=candidate.revision_reason,
                risk_warning=candidate.risk_warning,
                publishing_suggestion=candidate.publishing_suggestion,
                overall_score=scores_by_version[candidate.version_id].overall_score,
            )
            db_session.add(db_candidate)
            candidates_by_version[candidate.version_id] = db_candidate
        db_session.flush()

        round_record = GameRound(
            task=task,
            round_number=round_number,
            status=TaskStatus.completed.value,
            score_breakdown=self._score_breakdown(scoring_result),
            conflict_points=[conflict.model_dump(mode="json") for conflict in conflict_points],
            adjustment_suggestions=[
                instruction.model_dump(mode="json")
                for instruction in adjustment_instructions
            ],
        )
        db_session.add(round_record)
        db_session.flush()

        self._persist_round_outputs(
            db_session,
            task.id,
            round_record.id,
            candidates_by_version,
            creator_outputs,
            user_results,
            platform_results,
            scoring_result,
            node_outputs,
        )

    def _persist_round_outputs(
        self,
        db_session: Session,
        task_id: int,
        round_id: int,
        candidates_by_version: Dict[str, ContentCandidate],
        creator_outputs: List[CreatorAgentOutput],
        user_results: List[UserSimulationResult],
        platform_results: List[PlatformEvaluationResult],
        scoring_result: ScoringResult,
        node_outputs: List[WorkflowNodeOutput],
    ) -> None:
        scores_by_version = {score.candidate_version_id: score for score in scoring_result.candidate_scores}
        for node_output in node_outputs:
            if node_output.node_name in {"creator_agent", "user_agent", "platform_agent"}:
                continue
            db_session.add(
                AgentEvaluation(
                    task_id=task_id,
                    round_id=round_id,
                    agent_name=node_output.node_name,
                    raw_output=node_output.structured_output,
                    structured_result=node_output.structured_output,
                    score=None,
                )
            )

        for creator_output in creator_outputs:
            score = scores_by_version[creator_output.candidate.version_id]
            self._add_candidate_evaluation(
                db_session,
                task_id,
                round_id,
                candidates_by_version,
                "creator",
                creator_output.candidate.version_id,
                creator_output.model_dump(mode="json"),
                score.creator_score,
            )
        for user_result in user_results:
            score = scores_by_version[user_result.candidate_version_id]
            self._add_candidate_evaluation(
                db_session,
                task_id,
                round_id,
                candidates_by_version,
                "user",
                user_result.candidate_version_id,
                user_result.model_dump(mode="json"),
                score.user_score,
            )
        for platform_result in platform_results:
            score = scores_by_version[platform_result.candidate_version_id]
            self._add_candidate_evaluation(
                db_session,
                task_id,
                round_id,
                candidates_by_version,
                "platform",
                platform_result.candidate_version_id,
                platform_result.model_dump(mode="json"),
                score.platform_score,
            )

    def _add_candidate_evaluation(
        self,
        db_session: Session,
        task_id: int,
        round_id: int,
        candidates_by_version: Dict[str, ContentCandidate],
        agent_name: str,
        version_id: str,
        payload: Dict,
        score: int,
    ) -> None:
        db_session.add(
            AgentEvaluation(
                task_id=task_id,
                round_id=round_id,
                candidate_id=candidates_by_version[version_id].id,
                agent_name=agent_name,
                candidate_version_id=version_id,
                raw_output=payload,
                structured_result=payload,
                score=score,
            )
        )

    def _with_round_version_ids(
        self,
        creator_outputs: Iterable[CreatorAgentOutput],
        round_number: int,
        previous_adjustments: List[StrategyAdjustmentInstruction],
    ) -> List[CreatorAgentOutput]:
        outputs: List[CreatorAgentOutput] = []
        for output in creator_outputs:
            candidate = output.candidate
            round_candidate = candidate.model_copy(
                update={
                    "version_id": f"round-{round_number}-{candidate.version_id}",
                    "strategy_tags": self._strategy_tags(candidate, round_number),
                    "revision_reason": self._revision_reason(candidate, round_number, previous_adjustments),
                }
            )
            outputs.append(output.model_copy(update={"candidate": round_candidate}))
        return outputs

    def _strategy_tags(self, candidate: XiaohongshuContentCandidate, round_number: int) -> List[str]:
        if round_number == 1:
            return candidate.strategy_tags
        return candidate.strategy_tags + [f"第{round_number}轮调整"]

    def _revision_reason(
        self,
        candidate: XiaohongshuContentCandidate,
        round_number: int,
        previous_adjustments: List[StrategyAdjustmentInstruction],
    ) -> str:
        if round_number == 1 or not previous_adjustments:
            return candidate.revision_reason
        lead_instruction = previous_adjustments[0].instruction
        return f"{candidate.revision_reason} 第{round_number}轮参考上一轮调整：{lead_instruction}"

    def _recommended_creator(
        self,
        creator_outputs: Iterable[CreatorAgentOutput],
        scoring_result: ScoringResult,
    ) -> CreatorAgentOutput:
        for creator_output in creator_outputs:
            if creator_output.candidate.version_id == scoring_result.recommended_candidate_version_id:
                return creator_output
        raise ValueError("Recommended candidate is missing from creator outputs.")

    def _score_breakdown(self, scoring_result: ScoringResult) -> Dict:
        return {
            "recommended_candidate_version_id": scoring_result.recommended_candidate_version_id,
            "ranked_candidate_version_ids": scoring_result.ranked_candidate_version_ids,
            "candidate_scores": [score.model_dump(mode="json") for score in scoring_result.candidate_scores],
        }

    def _node_output(self, node_name: str, payload) -> WorkflowNodeOutput:
        return WorkflowNodeOutput(
            node_name=node_name,
            output_type=payload.__class__.__name__,
            structured_output=self._dump_payload(payload),
        )

    def _dump_payload(self, payload):
        if hasattr(payload, "model_dump"):
            return payload.model_dump(mode="json")
        if isinstance(payload, list):
            return {"items": [self._dump_payload(item) for item in payload]}
        return dict(payload)
