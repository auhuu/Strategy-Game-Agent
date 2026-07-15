import pytest

from backend.app.schemas import (
    ConflictType,
    CreatorAgentOutput,
    PlatformEvaluationResult,
    RiskLevel,
    UserProfileType,
    UserSimulationResult,
    XiaohongshuContentCandidate,
)
from backend.app.services.conflict_detector import ConflictDetector


def candidate(version_id: str = "version-conflict") -> XiaohongshuContentCandidate:
    return XiaohongshuContentCandidate(
        version_id=version_id,
        title="普通人做 AI 副业前，先看清风险和机会",
        body="先判断能力、时间和交付边界，再决定是否投入。",
        topic_tags=["AI副业", "内容策略"],
        cover_suggestion="封面突出风险和机会对比。",
        strategy_tags=["实用判断", "低风险表达"],
        revision_reason="用理性判断降低营销感。",
        risk_warning="避免承诺具体收益。",
        publishing_suggestion="适合晚间发布，引导评论区讨论。",
    )


def creator_output(
    version_id: str,
    click_score: int = 82,
    spread_score: int = 78,
) -> CreatorAgentOutput:
    return CreatorAgentOutput(
        candidate=candidate(version_id),
        click_attractiveness_score=click_score,
        conversion_potential_score=70,
        spread_potential_score=spread_score,
        strategy_rationale="测试冲突识别。",
    )


def user_result(
    version_id: str,
    click_probability: float = 0.72,
    interest_match_score: int = 80,
    content_value_score: int = 82,
) -> UserSimulationResult:
    return UserSimulationResult(
        candidate_version_id=version_id,
        user_profile=UserProfileType.rational,
        click_probability=click_probability,
        reading_completion_tendency=78,
        interest_match_score=interest_match_score,
        trust_score=76,
        content_value_score=content_value_score,
        attraction_points=["结构清晰"],
        drop_off_points=["案例仍可补充"],
        feedback_reason="理性用户关注结构和边界。",
    )


def platform_result(
    version_id: str,
    platform_score: int = 82,
    risk_level: RiskLevel = RiskLevel.low,
    content_quality_score: int = 82,
) -> PlatformEvaluationResult:
    return PlatformEvaluationResult(
        candidate_version_id=version_id,
        platform_score=platform_score,
        recommendation_strength=78,
        risk_level=risk_level,
        risk_reasons=["测试风险原因"] if risk_level == RiskLevel.high else [],
        content_quality_score=content_quality_score,
        user_experience_score=80,
        quality_improvement_suggestions=["补充案例"],
    )


def detect_single(creator, user, platform):
    return ConflictDetector().detect([creator], [user], [platform])


def test_high_click_high_risk_candidate_is_detected_as_click_vs_platform_risk() -> None:
    version_id = "high-click-risk"

    conflicts = detect_single(
        creator_output(version_id, click_score=95),
        user_result(version_id, click_probability=0.92),
        platform_result(version_id, platform_score=42, risk_level=RiskLevel.high),
    )

    conflict = next(item for item in conflicts if item.conflict_type == ConflictType.click_vs_platform_risk)
    assert conflict.candidate_version_id == version_id
    assert conflict.severity > 70
    assert any("Platform 风险等级 high" in evidence for evidence in conflict.evidence)


def test_high_platform_score_low_user_interest_is_detected_as_platform_user_conflict() -> None:
    version_id = "platform-user-gap"

    conflicts = detect_single(
        creator_output(version_id, click_score=72),
        user_result(version_id, interest_match_score=45),
        platform_result(version_id, platform_score=88, risk_level=RiskLevel.low),
    )

    assert any(conflict.conflict_type == ConflictType.platform_vs_user_interest for conflict in conflicts)


def test_high_content_value_low_spread_is_detected_as_value_spread_conflict() -> None:
    version_id = "value-spread-gap"

    conflicts = detect_single(
        creator_output(version_id, click_score=70, spread_score=55),
        user_result(version_id, content_value_score=92),
        platform_result(version_id, content_quality_score=88),
    )

    assert any(conflict.conflict_type == ConflictType.content_value_vs_spread for conflict in conflicts)


def test_each_conflict_can_be_traced_to_candidate_and_score_evidence() -> None:
    version_id = "traceable-conflict"

    conflicts = detect_single(
        creator_output(version_id, click_score=96, spread_score=54),
        user_result(version_id, click_probability=0.95, content_value_score=91),
        platform_result(version_id, platform_score=40, risk_level=RiskLevel.high, content_quality_score=90),
    )

    assert conflicts
    for conflict in conflicts:
        assert conflict.candidate_version_id == version_id
        assert conflict.explanation
        assert conflict.evidence
        assert 0 <= conflict.severity <= 100
        assert any(str(number) in " ".join(conflict.evidence) for number in range(40, 101))


def test_missing_candidate_inputs_are_rejected() -> None:
    version_id = "missing-platform"

    with pytest.raises(ValueError, match=version_id):
        ConflictDetector().detect([creator_output(version_id)], [user_result(version_id)], [])
