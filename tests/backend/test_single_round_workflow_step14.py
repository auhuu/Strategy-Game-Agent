from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.graphs import SingleRoundWorkflow
from backend.app.models import AgentEvaluation, Base, ContentCandidate, GameRound, OptimizationTask
from backend.app.schemas import TaskStatus


STANDARD_INPUT = (
    "平台：小红书\n"
    "内容目标：优化 AI 副业内容，提高点击和收藏，但不要标题党\n"
    "用户画像：职场新人，想用 AI 提升副业收入，但对夸大收益敏感\n"
    "约束：真实、实用、避免承诺具体收益\n"
    "执行模式：默认单轮"
)


def test_single_round_workflow_completes_full_xiaohongshu_flow() -> None:
    result = SingleRoundWorkflow().run(STANDARD_INPUT)

    assert result.status == TaskStatus.completed
    assert result.round_number == 1
    assert result.parsed_task.platform.value == "xiaohongshu"
    assert len(result.creator_outputs) >= 3
    assert len(result.user_results) == len(result.creator_outputs)
    assert len(result.platform_results) == len(result.creator_outputs)
    assert result.scoring_result.recommended_candidate_version_id == result.recommended_candidate.version_id


def test_workflow_result_contains_scores_recommendation_and_reason() -> None:
    result = SingleRoundWorkflow().run(STANDARD_INPUT)

    assert result.modification_reason
    assert result.scoring_result.candidate_scores
    assert result.scoring_result.ranked_candidate_version_ids
    assert result.recommended_candidate.revision_reason == result.modification_reason

    for score in result.scoring_result.candidate_scores:
        assert 0 <= score.creator_score <= 100
        assert 0 <= score.user_score <= 100
        assert 0 <= score.platform_score <= 100
        assert 0 <= score.overall_score <= 100
        assert score.candidate_version_id in result.scoring_result.ranked_candidate_version_ids


def test_fixed_standard_sample_returns_three_complete_candidates() -> None:
    result = SingleRoundWorkflow().run(STANDARD_INPUT)

    assert len(result.creator_outputs) >= 3
    for output in result.creator_outputs:
        candidate = output.candidate
        assert candidate.title
        assert candidate.body
        assert candidate.topic_tags
        assert candidate.cover_suggestion
        assert candidate.strategy_tags
        assert candidate.revision_reason
        assert candidate.risk_warning
        assert candidate.publishing_suggestion


def test_mock_llm_workflow_runs_without_real_api_key(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")

    result = SingleRoundWorkflow().run(STANDARD_INPUT)

    assert result.status == TaskStatus.completed
    assert result.recommended_candidate.version_id
    assert {node.node_name for node in result.node_outputs} == {
        "task_parser",
        "optimization_detector",
        "creator_agent",
        "user_agent",
        "platform_agent",
        "scoring_engine",
        "conflict_detector",
        "strategy_adjustment_generator",
        "final_report",
    }


def test_workflow_persists_complete_node_outputs_to_database() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, future=True)

    with Session() as session:
        result = SingleRoundWorkflow().run(STANDARD_INPUT, db_session=session)

        saved_task = session.query(OptimizationTask).one()
        candidates = session.query(ContentCandidate).all()
        rounds = session.query(GameRound).all()
        evaluations = session.query(AgentEvaluation).all()
        evaluation_names = {evaluation.agent_name for evaluation in evaluations}

        assert result.task_id == str(saved_task.id)
        assert saved_task.status == "completed"
        assert len(candidates) >= 3
        assert len(rounds) == 1
        assert isinstance(rounds[0].conflict_points, list)
        assert isinstance(rounds[0].adjustment_suggestions, list)
        assert {
            "task_parser",
            "optimization_detector",
            "creator",
            "user",
            "platform",
            "scoring_engine",
            "conflict_detector",
            "strategy_adjustment_generator",
            "final_report",
        }.issubset(evaluation_names)
        assert all(evaluation.structured_result for evaluation in evaluations)
