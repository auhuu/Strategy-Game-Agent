import pytest
from pydantic import ValidationError

from backend.app.schemas import (
    AgentRoundResult,
    CreatorAgentOutput,
    FinalRecommendation,
    PlatformEvaluationResult,
    RiskLevel,
    ScoreBreakdown,
    TaskStatus,
    UserInput,
    UserProfileType,
    UserSimulationResult,
    XiaohongshuContentCandidate,
)


def valid_candidate() -> XiaohongshuContentCandidate:
    return XiaohongshuContentCandidate(
        version_id="version-c",
        title="普通人做 AI 副业前，先想清楚这 3 件事",
        body="先判断自己的时间、技能和交付能力，再选择适合的小项目。",
        topic_tags=["AI副业", "小红书运营"],
        cover_suggestion="使用清晰问题句和简洁对比图。",
        strategy_tags=["理性分析", "低风险表达"],
        revision_reason="降低夸张承诺，突出可执行判断框架。",
        risk_warning="避免承诺固定收益或短期暴富。",
        publishing_suggestion="适合工作日晚间发布，并在评论区收集问题。",
    )


def valid_creator_output() -> CreatorAgentOutput:
    return CreatorAgentOutput(
        candidate=valid_candidate(),
        click_attractiveness_score=82,
        conversion_potential_score=70,
        spread_potential_score=76,
        strategy_rationale="用结果感标题吸引点击，同时保留理性边界。",
    )


def valid_user_result() -> UserSimulationResult:
    return UserSimulationResult(
        candidate_version_id="version-c",
        user_profile=UserProfileType.rational,
        click_probability=0.78,
        reading_completion_tendency=84,
        interest_match_score=88,
        trust_score=81,
        content_value_score=86,
        attraction_points=["标题具体", "风险表达克制"],
        drop_off_points=["需要补充案例"],
        feedback_reason="内容承诺较克制，适合理性用户继续阅读。",
    )


def valid_platform_result() -> PlatformEvaluationResult:
    return PlatformEvaluationResult(
        candidate_version_id="version-c",
        platform_score=87,
        recommendation_strength=80,
        risk_level=RiskLevel.low,
        risk_reasons=[],
        content_quality_score=86,
        user_experience_score=85,
        quality_improvement_suggestions=["补充真实案例或数据来源。"],
    )


def valid_score_breakdown() -> ScoreBreakdown:
    return ScoreBreakdown(
        creator_score=78,
        user_score=85,
        platform_score=87,
        overall_score=84,
    )


def test_valid_schema_samples_pass() -> None:
    user_input = UserInput(
        content_goal="优化 AI 副业小红书内容",
        optimization_goal="提高点击率但避免标题党",
    )
    round_result = AgentRoundResult(
        task_id="task-001",
        round_number=1,
        status=TaskStatus.completed,
        creator_outputs=[valid_creator_output()],
        user_results=[valid_user_result()],
        platform_results=[valid_platform_result()],
        score_breakdown=valid_score_breakdown(),
        conflict_points=["点击吸引力与平台风险之间需要平衡"],
        adjustment_suggestions=["保留具体收益场景，但移除绝对化承诺"],
    )
    final = FinalRecommendation(
        task_id="task-001",
        final_candidate=valid_candidate(),
        ranked_candidate_version_ids=["version-c"],
        score_breakdown=valid_score_breakdown(),
        conflict_summary="版本 C 在点击、价值和平台风险之间更平衡。",
        strategy_path=["生成初版", "降低营销感", "增强信息价值"],
        next_step_suggestions=["补充一个真实执行案例。"],
    )

    assert user_input.platform.value == "xiaohongshu"
    assert round_result.creator_outputs[0].candidate.version_id == "version-c"
    assert final.score_breakdown.overall_score == 84


def test_candidate_requires_title() -> None:
    payload = valid_candidate().model_dump()
    payload.pop("title")

    with pytest.raises(ValidationError):
        XiaohongshuContentCandidate.model_validate(payload)


def test_score_out_of_range_is_rejected() -> None:
    payload = valid_creator_output().model_dump()
    payload["click_attractiveness_score"] = 101

    with pytest.raises(ValidationError):
        CreatorAgentOutput.model_validate(payload)


def test_wrong_score_type_is_rejected() -> None:
    payload = valid_score_breakdown().model_dump()
    payload["overall_score"] = "high"

    with pytest.raises(ValidationError):
        ScoreBreakdown.model_validate(payload)


def test_probability_greater_than_one_is_rejected() -> None:
    payload = valid_user_result().model_dump()
    payload["click_probability"] = 1.2

    with pytest.raises(ValidationError):
        UserSimulationResult.model_validate(payload)


@pytest.mark.parametrize("field_name", ["topic_tags", "cover_suggestion", "risk_warning"])
def test_candidate_requires_xiaohongshu_output_fields(field_name: str) -> None:
    payload = valid_candidate().model_dump()
    payload.pop(field_name)

    with pytest.raises(ValidationError):
        XiaohongshuContentCandidate.model_validate(payload)


def test_agent_outputs_share_candidate_version_for_scoring_consumption() -> None:
    creator_output = valid_creator_output()
    user_result = valid_user_result()
    platform_result = valid_platform_result()

    assert creator_output.candidate.version_id == user_result.candidate_version_id
    assert creator_output.candidate.version_id == platform_result.candidate_version_id
