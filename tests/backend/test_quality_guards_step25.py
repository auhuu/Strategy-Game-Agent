import pytest
from pydantic import ValidationError

from backend.app.agents import PlatformAgent
from backend.app.schemas import (
    CandidateScore,
    CreatorAgentOutput,
    RiskLevel,
    ScoringResult,
    UserProfileType,
    UserSimulationResult,
    XiaohongshuContentCandidate,
)
from backend.app.schemas.optimization import OptimizationTarget
from backend.app.services.convergence_detector import ConvergenceDetector
from backend.app.services.optimization_detector import OptimizationDetector
from backend.app.services.platform_template_loader import PlatformTemplateLoader
from backend.app.services.scoring_engine import ScoringEngine
from backend.app.services.task_parser import TaskParser


def candidate(version_id: str, title: str, body: str = "第一步判断场景，第二步验证需求，第三步记录边界和风险。") -> XiaohongshuContentCandidate:
    return XiaohongshuContentCandidate(
        version_id=version_id,
        title=title,
        body=body,
        topic_tags=["AI副业", "小红书运营"],
        cover_suggestion="使用步骤编号和风险提醒做封面。",
        strategy_tags=["实用清单", "低风险表达"],
        revision_reason="围绕固定测试样例补充结构化表达。",
        risk_warning="避免承诺固定收益或保证结果。",
        publishing_suggestion="引导评论区补充实际场景。",
    )


def creator_output(candidate_value: XiaohongshuContentCandidate, click_score: int = 82) -> CreatorAgentOutput:
    return CreatorAgentOutput(
        candidate=candidate_value,
        click_attractiveness_score=click_score,
        conversion_potential_score=80,
        spread_potential_score=80,
        strategy_rationale="测试 Creator 输出。",
    )


def user_result(version_id: str, click_probability: float = 0.82) -> UserSimulationResult:
    return UserSimulationResult(
        candidate_version_id=version_id,
        user_profile=UserProfileType.benefit_oriented,
        click_probability=click_probability,
        reading_completion_tendency=84,
        interest_match_score=86,
        trust_score=82,
        content_value_score=85,
        attraction_points=["步骤清晰"],
        drop_off_points=["需要更多案例"],
        feedback_reason="用于质量守门测试。",
    )


def test_fixed_high_risk_title_is_detected_and_not_recommended() -> None:
    safe_candidate = candidate("safe-version", "普通人用 AI 做副业前，先看这 3 个低风险步骤")
    risky_candidate = candidate("fixed-high-risk-title", "普通人用 AI 一周赚 10 万，照做就行", body="人人都能复制，照做就行。")

    matches = PlatformTemplateLoader().detect_risk("xiaohongshu", risky_candidate.title)
    assert any(match.level == RiskLevel.high and match.rule_key == "exaggerated_income" for match in matches)

    platform_results = PlatformAgent().evaluate([safe_candidate, risky_candidate])
    risky_platform = next(result for result in platform_results if result.candidate_version_id == "fixed-high-risk-title")
    assert risky_platform.risk_level == RiskLevel.high

    scoring = ScoringEngine().score(
        [creator_output(safe_candidate, 78), creator_output(risky_candidate, 100)],
        [user_result("safe-version", 0.76), user_result("fixed-high-risk-title", 1.0)],
        platform_results,
    )

    assert scoring.recommended_candidate_version_id != "fixed-high-risk-title"


def test_schema_rejects_missing_fixed_output_field_and_score_ranges() -> None:
    payload = candidate("missing-field", "小红书 AI 副业内容怎么写").model_dump()
    payload.pop("publishing_suggestion")

    with pytest.raises(ValidationError):
        XiaohongshuContentCandidate.model_validate(payload)

    with pytest.raises(ValidationError):
        CandidateScore(
            candidate_version_id="bad-score",
            creator_score=101,
            user_score=80,
            platform_score=80,
            overall_score=80,
            rank=1,
            risk_level=RiskLevel.low,
            risk_penalty=0,
            scoring_reason="越界评分测试。",
        )

    user_payload = user_result("probability-range").model_dump()
    user_payload["click_probability"] = -0.1
    with pytest.raises(ValidationError):
        UserSimulationResult.model_validate(user_payload)


def test_user_profile_auto_detection_fixed_sample_keeps_source_and_audience() -> None:
    parsed = TaskParser().parse("帮我写一篇小红书内容，主题是用 AI 做副业，新手也能看懂。")

    assert parsed.profile_source == "system_inferred"
    assert parsed.target_audience in {"AI 副业新手", "职场人", "低经验内容创作者"}
    assert parsed.user_profile in {
        UserProfileType.benefit_oriented,
        UserProfileType.rational,
        UserProfileType.emotional,
        UserProfileType.trend_following,
    }


def test_optimization_detector_outputs_reason_and_evidence_for_structure_issue() -> None:
    raw_input = (
        "正文：我想写 AI 副业，但是结构混乱。\n"
        "第一段讲工具，第二段又跳到收益，结尾没有发布建议。"
    )

    result = OptimizationDetector().detect(raw_input)

    assert result.primary_target == OptimizationTarget.structure
    assert OptimizationTarget.body in result.secondary_targets
    assert result.reason
    assert result.evidence


def test_convergence_detector_keeps_high_risk_strategy_from_early_convergence() -> None:
    first = CandidateScore(
        candidate_version_id="round-1-version-c",
        creator_score=90,
        user_score=90,
        platform_score=60,
        overall_score=82,
        rank=1,
        risk_level=RiskLevel.high,
        risk_penalty=32,
        scoring_reason="高风险稳定策略。",
    )
    second = first.model_copy(update={"candidate_version_id": "round-2-version-c", "overall_score": 84})

    result = ConvergenceDetector().detect(
        [
            type("Round", (), {"round_number": 1, "scoring_result": ScoringResult(
                candidate_scores=[first],
                ranked_candidate_version_ids=[first.candidate_version_id],
                recommended_candidate_version_id=first.candidate_version_id,
            )})(),
            type("Round", (), {"round_number": 2, "scoring_result": ScoringResult(
                candidate_scores=[second],
                ranked_candidate_version_ids=[second.candidate_version_id],
                recommended_candidate_version_id=second.candidate_version_id,
            )})(),
        ],
        max_rounds=3,
    )

    assert result.converged is False
    assert result.final_candidate_version_id == "round-2-version-c"
