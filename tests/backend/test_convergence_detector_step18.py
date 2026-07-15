from types import SimpleNamespace

from backend.app.graphs import DeepModeWorkflow
from backend.app.schemas import CandidateScore, ConvergenceStatus, RiskLevel, ScoringResult
from backend.app.services.convergence_detector import ConvergenceDetector


STANDARD_INPUT = (
    "平台：小红书\n"
    "内容目标：优化 AI 副业内容，提高点击和收藏，但不要标题党\n"
    "用户画像：职场新人，想用 AI 提升副业收入，但对夸大收益敏感\n"
    "约束：真实、实用、避免承诺具体收益\n"
    "执行模式：深度模式"
)


def round_result(round_number: int, version_id: str, score: int, risk_level: RiskLevel = RiskLevel.low):
    candidate_score = CandidateScore(
        candidate_version_id=version_id,
        creator_score=score,
        user_score=score,
        platform_score=score,
        overall_score=score,
        rank=1,
        risk_level=risk_level,
        risk_penalty=0,
        scoring_reason="测试收敛判断。",
    )
    return SimpleNamespace(
        round_number=round_number,
        scoring_result=ScoringResult(
            candidate_scores=[candidate_score],
            ranked_candidate_version_ids=[version_id],
            recommended_candidate_version_id=version_id,
        ),
    )


def test_consecutive_same_top_strategy_is_converged() -> None:
    result = ConvergenceDetector().detect(
        [
            round_result(1, "round-1-version-c", 82),
            round_result(2, "round-2-version-c", 84),
        ],
        max_rounds=3,
    )

    assert result.status == ConvergenceStatus.converged
    assert result.converged is True
    assert result.stable_top_candidate is True
    assert "连续两轮最高分候选策略一致" in result.reason


def test_low_score_improvement_is_converged_as_stable() -> None:
    result = ConvergenceDetector().detect(
        [
            round_result(1, "round-1-version-a", 80),
            round_result(2, "round-2-version-b", 81),
        ],
        max_rounds=3,
    )

    assert result.status == ConvergenceStatus.converged
    assert result.converged is True
    assert result.score_delta == 1
    assert "低于稳定阈值" in result.reason


def test_max_round_reached_returns_final_recommendation_without_convergence() -> None:
    result = ConvergenceDetector().detect(
        [
            round_result(1, "round-1-version-a", 70),
            round_result(2, "round-2-version-b", 78),
            round_result(3, "round-3-version-c", 86),
        ],
        max_rounds=3,
    )

    assert result.status == ConvergenceStatus.max_round_reached
    assert result.converged is False
    assert result.final_candidate_version_id == "round-3-version-c"
    assert "达到深度模式最大轮次" in result.reason


def test_high_risk_stable_top_does_not_converge_before_max_round() -> None:
    result = ConvergenceDetector().detect(
        [
            round_result(1, "round-1-version-c", 82, risk_level=RiskLevel.high),
            round_result(2, "round-2-version-c", 84, risk_level=RiskLevel.high),
        ],
        max_rounds=3,
    )

    assert result.status == ConvergenceStatus.not_converged
    assert result.converged is False


def test_deep_mode_result_contains_convergence_status_reason_and_strategy_path() -> None:
    result = DeepModeWorkflow().run(STANDARD_INPUT, max_rounds=3)

    assert result.convergence.reason
    assert result.strategy_path
    assert result.final_recommendation.version_id == result.convergence.final_candidate_version_id
    assert result.ranked_candidate_version_ids
