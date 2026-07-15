import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.graphs import DeepModeWorkflow
from backend.app.models import AgentEvaluation, Base, ContentCandidate, GameRound, OptimizationTask
from backend.app.schemas import TaskStatus


STANDARD_INPUT = (
    "平台：小红书\n"
    "内容目标：优化 AI 副业内容，提高点击和收藏，但不要标题党\n"
    "用户画像：职场新人，想用 AI 提升副业收入，但对夸大收益敏感\n"
    "约束：真实、实用、避免承诺具体收益\n"
    "执行模式：深度模式"
)


def test_deep_mode_runs_at_least_two_rounds_when_started_manually() -> None:
    result = DeepModeWorkflow().run(STANDARD_INPUT, max_rounds=2)

    assert result.status == TaskStatus.completed
    assert result.max_rounds == 2
    assert len(result.rounds) == 2
    assert [round_result.round_number for round_result in result.rounds] == [1, 2]


def test_deep_mode_stops_at_three_rounds() -> None:
    result = DeepModeWorkflow().run(STANDARD_INPUT, max_rounds=3)

    assert len(result.rounds) == 3
    assert [round_result.round_number for round_result in result.rounds] == [1, 2, 3]
    assert all(output.candidate.version_id.startswith("round-") for round_result in result.rounds for output in round_result.creator_outputs)


def test_deep_mode_rejects_round_count_outside_supported_range() -> None:
    with pytest.raises(ValueError, match="between 2 and 3"):
        DeepModeWorkflow().run(STANDARD_INPUT, max_rounds=4)


def test_each_deep_round_contains_candidates_scores_conflicts_and_adjustments() -> None:
    result = DeepModeWorkflow().run(STANDARD_INPUT, max_rounds=2)

    for round_result in result.rounds:
        assert len(round_result.creator_outputs) >= 3
        assert round_result.scoring_result.candidate_scores
        assert isinstance(round_result.conflict_points, list)
        assert isinstance(round_result.adjustment_instructions, list)
        assert round_result.scoring_result.recommended_candidate_version_id == round_result.recommended_candidate.version_id


def test_next_round_reads_previous_adjustment_instruction() -> None:
    result = DeepModeWorkflow().run(STANDARD_INPUT, max_rounds=2)
    second_round_reasons = [
        output.candidate.revision_reason
        for output in result.rounds[1].creator_outputs
    ]

    assert any("参考上一轮调整" in reason for reason in second_round_reasons)


def test_deep_mode_persists_round_records_in_order_and_async_compatible_status() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, future=True)

    with Session() as session:
        result = DeepModeWorkflow().run(STANDARD_INPUT, db_session=session, max_rounds=3)

        task = session.query(OptimizationTask).one()
        rounds = session.query(GameRound).order_by(GameRound.round_number).all()
        candidates = session.query(ContentCandidate).all()
        evaluations = session.query(AgentEvaluation).all()

        assert result.task_id == str(task.id)
        assert task.mode == "deep"
        assert task.status == "completed"
        assert task.status in {"pending", "running", "completed", "failed", "queued"}
        assert [round_record.round_number for round_record in rounds] == [1, 2, 3]
        assert len(candidates) >= 9
        assert all(isinstance(round_record.conflict_points, list) for round_record in rounds)
        assert all(isinstance(round_record.adjustment_suggestions, list) for round_record in rounds)
        assert {evaluation.agent_name for evaluation in evaluations}.issuperset(
            {
                "task_parser",
                "optimization_detector",
                "scoring_engine",
                "conflict_detector",
                "strategy_adjustment_generator",
                "final_report",
            }
        )
