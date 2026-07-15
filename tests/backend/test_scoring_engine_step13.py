from backend.app.agents import CreatorAgent, PlatformAgent, UserAgent
from backend.app.schemas import (
    CreatorAgentOutput,
    PlatformEvaluationResult,
    RiskLevel,
    ScoringResult,
    UserProfileType,
    UserSimulationResult,
    XiaohongshuContentCandidate,
)
from backend.app.services.optimization_detector import OptimizationDetector
from backend.app.services.scoring_engine import ScoringEngine
from backend.app.services.task_parser import TaskParser


def build_pipeline_outputs():
    raw_input = "帮我优化一篇关于 AI 副业的小红书内容，提高点击率但不要太标题党"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)
    creator_outputs = CreatorAgent().generate(parsed, optimization)
    candidates = [output.candidate for output in creator_outputs]
    user_results = UserAgent().evaluate(candidates, UserProfileType.rational)
    platform_results = PlatformAgent().evaluate(candidates)
    return creator_outputs, user_results, platform_results


def high_risk_creator_output() -> CreatorAgentOutput:
    candidate = XiaohongshuContentCandidate(
        version_id="risk-high-click",
        title="震惊！AI 副业月入10万，保证有效",
        body="人人都能复制，马上下单私信领取。",
        topic_tags=["AI副业"],
        cover_suggestion="强刺激收益数字。",
        strategy_tags=["强刺激"],
        revision_reason="测试高点击高风险。",
        risk_warning="缺少风险边界。",
        publishing_suggestion="私信领取。",
    )
    return CreatorAgentOutput(
        candidate=candidate,
        click_attractiveness_score=100,
        conversion_potential_score=95,
        spread_potential_score=98,
        strategy_rationale="高点击测试样例。",
    )


def test_fixed_scoring_sample_is_stable_and_repeatable() -> None:
    creator_outputs, user_results, platform_results = build_pipeline_outputs()
    engine = ScoringEngine()

    first = engine.score(creator_outputs, user_results, platform_results)
    second = engine.score(creator_outputs, user_results, platform_results)

    assert first.model_dump() == second.model_dump()


def test_high_platform_risk_is_penalized_in_ranking() -> None:
    creator_outputs, user_results, platform_results = build_pipeline_outputs()
    high_risk_creator = high_risk_creator_output()
    high_risk_platform = PlatformAgent().evaluate([high_risk_creator.candidate])[0]
    high_risk_user = UserSimulationResult(
        candidate_version_id=high_risk_creator.candidate.version_id,
        user_profile=UserProfileType.trend_following,
        click_probability=1.0,
        reading_completion_tendency=95,
        interest_match_score=98,
        trust_score=90,
        content_value_score=92,
        attraction_points=["强刺激标题"],
        drop_off_points=["风险过高"],
        feedback_reason="高点击高风险测试样例。",
    )

    result = ScoringEngine().score(
        creator_outputs + [high_risk_creator],
        user_results + [high_risk_user],
        platform_results + [high_risk_platform],
    )

    risk_score = next(score for score in result.candidate_scores if score.candidate_version_id == "risk-high-click")
    assert risk_score.risk_level == RiskLevel.high
    assert risk_score.risk_penalty > 0
    assert result.recommended_candidate_version_id != "risk-high-click"


def test_each_candidate_has_independent_score_and_rank() -> None:
    creator_outputs, user_results, platform_results = build_pipeline_outputs()

    result = ScoringEngine().score(creator_outputs, user_results, platform_results)

    assert len(result.candidate_scores) == len(creator_outputs)
    assert [score.rank for score in result.candidate_scores] == [1, 2, 3]
    assert result.ranked_candidate_version_ids[0] == result.recommended_candidate_version_id


def test_overall_scores_stay_within_zero_to_one_hundred() -> None:
    creator_outputs, user_results, platform_results = build_pipeline_outputs()
    result = ScoringEngine().score(creator_outputs, user_results, platform_results)

    for score in result.candidate_scores:
        assert 0 <= score.creator_score <= 100
        assert 0 <= score.user_score <= 100
        assert 0 <= score.platform_score <= 100
        assert 0 <= score.overall_score <= 100


def test_scoring_result_passes_structured_schema_validation() -> None:
    creator_outputs, user_results, platform_results = build_pipeline_outputs()
    result = ScoringEngine().score(creator_outputs, user_results, platform_results)
    validated = ScoringResult.model_validate(result.model_dump())

    assert validated.recommended_candidate_version_id == result.recommended_candidate_version_id
