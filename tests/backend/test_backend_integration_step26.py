from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.graphs import DeepModeWorkflow, SingleRoundWorkflow
from backend.app.models import AgentEvaluation, Base, ContentCandidate, GameRound, OptimizationTask
from backend.app.schemas import RiskLevel, TaskStatus


STANDARD_SINGLE_ROUND_INPUT = (
    "平台：小红书\n"
    "内容目标：优化 AI 副业内容，提高点击和收藏，但不要标题党\n"
    "用户画像：职场新人，想用 AI 提升副业收入，但对夸大收益敏感\n"
    "约束：真实、实用、避免承诺具体收益\n"
    "执行模式：默认单轮"
)

STANDARD_DEEP_MODE_INPUT = (
    "平台：小红书\n"
    "内容目标：优化 AI 副业内容，提高点击和收藏，但不要标题党\n"
    "用户画像：职场新人，想用 AI 提升副业收入，但对夸大收益敏感\n"
    "约束：真实、实用、避免承诺具体收益\n"
    "执行模式：深度模式"
)

REQUIRED_AGENT_NAMES = {
    "task_parser",
    "optimization_detector",
    "creator",
    "user",
    "platform",
    "scoring_engine",
    "conflict_detector",
    "strategy_adjustment_generator",
    "final_report",
}


def session_factory():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, future=True)


def test_single_round_integration_returns_complete_result_and_persists_database_records(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")
    Session = session_factory()

    with Session() as session:
        result = SingleRoundWorkflow().run(STANDARD_SINGLE_ROUND_INPUT, db_session=session)

        task = session.query(OptimizationTask).one()
        candidates = session.query(ContentCandidate).all()
        rounds = session.query(GameRound).all()
        evaluations = session.query(AgentEvaluation).all()

        assert result.status == TaskStatus.completed
        assert result.task_id == str(task.id)
        assert result.parsed_task.platform.value == "xiaohongshu"
        assert result.recommended_candidate.version_id == result.scoring_result.recommended_candidate_version_id
        assert result.recommended_candidate.risk_warning
        assert len(result.creator_outputs) >= 3
        assert all(output.candidate.title for output in result.creator_outputs)
        assert all(output.candidate.body for output in result.creator_outputs)
        assert all(output.candidate.topic_tags for output in result.creator_outputs)
        assert all(output.candidate.cover_suggestion for output in result.creator_outputs)
        assert all(output.candidate.strategy_tags for output in result.creator_outputs)
        assert all(output.candidate.revision_reason for output in result.creator_outputs)
        assert all(output.candidate.risk_warning for output in result.creator_outputs)
        assert all(output.candidate.publishing_suggestion for output in result.creator_outputs)
        assert all(score.risk_level != RiskLevel.high for score in result.scoring_result.candidate_scores if score.candidate_version_id == result.recommended_candidate.version_id)

        assert task.status == "completed"
        assert task.mode == "single_round"
        assert task.platform == "xiaohongshu"
        assert len(candidates) >= 3
        assert len(rounds) == 1
        assert len(evaluations) >= len(candidates) * 3
        assert REQUIRED_AGENT_NAMES.issubset({evaluation.agent_name for evaluation in evaluations})
        assert all(candidate.overall_score is not None for candidate in candidates)
        assert rounds[0].score_breakdown["recommended_candidate_version_id"] == result.recommended_candidate.version_id
        assert rounds[0].score_breakdown["candidate_scores"]


def test_deep_mode_integration_runs_to_completion_and_persists_ordered_rounds(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")
    Session = session_factory()

    with Session() as session:
        result = DeepModeWorkflow().run(STANDARD_DEEP_MODE_INPUT, db_session=session, max_rounds=3)

        task = session.query(OptimizationTask).one()
        rounds = session.query(GameRound).order_by(GameRound.round_number).all()
        candidates = session.query(ContentCandidate).order_by(ContentCandidate.version_id).all()
        evaluations = session.query(AgentEvaluation).all()

        assert result.status == TaskStatus.completed
        assert result.task_id == str(task.id)
        assert result.max_rounds == 3
        assert len(result.rounds) == 3
        assert result.final_recommendation.version_id == result.rounds[-1].recommended_candidate.version_id
        assert result.convergence.status
        assert result.strategy_path

        assert task.mode == "deep"
        assert task.status == "completed"
        assert task.status in {"pending", "running", "completed", "failed", "queued"}
        assert [round_record.round_number for round_record in rounds] == [1, 2, 3]
        assert all(round_record.status == "completed" for round_record in rounds)
        assert all(round_record.score_breakdown["candidate_scores"] for round_record in rounds)
        assert all(isinstance(round_record.conflict_points, list) for round_record in rounds)
        assert all(isinstance(round_record.adjustment_suggestions, list) for round_record in rounds)
        assert len(candidates) >= 9
        assert all(candidate.version_id.startswith("round-") for candidate in candidates)
        assert len(evaluations) >= len(candidates) * 3
        assert REQUIRED_AGENT_NAMES.issubset({evaluation.agent_name for evaluation in evaluations})


def test_deep_mode_integration_uses_fixed_deep_mode_sample_and_records_each_round_scores() -> None:
    result = DeepModeWorkflow().run(STANDARD_DEEP_MODE_INPUT, max_rounds=2)

    assert len(result.rounds) == 2
    for round_result in result.rounds:
        assert round_result.parsed_task.platform.value == "xiaohongshu"
        assert len(round_result.creator_outputs) >= 3
        assert len(round_result.scoring_result.candidate_scores) == len(round_result.creator_outputs)
        assert round_result.scoring_result.recommended_candidate_version_id == round_result.recommended_candidate.version_id
        assert all(0 <= score.overall_score <= 100 for score in round_result.scoring_result.candidate_scores)
        assert all(score.risk_level != RiskLevel.high for score in round_result.scoring_result.candidate_scores if score.candidate_version_id == round_result.recommended_candidate.version_id)
