import pytest
from pydantic import ValidationError

from backend.app.agents import CreatorAgent, UserAgent
from backend.app.schemas import UserProfileType, UserSimulationResult
from backend.app.services.optimization_detector import OptimizationDetector
from backend.app.services.task_parser import TaskParser


def build_candidates():
    raw_input = "帮我优化一篇关于 AI 副业的小红书内容，提高点击率但不要太标题党"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)
    return [output.candidate for output in CreatorAgent().generate(parsed, optimization)]


def test_each_candidate_has_user_simulation_result() -> None:
    candidates = build_candidates()
    results = UserAgent().evaluate(candidates, UserProfileType.rational)

    assert len(results) == len(candidates)
    assert {result.candidate_version_id for result in results} == {candidate.version_id for candidate in candidates}


def test_different_profiles_have_distinct_feedback_reasons() -> None:
    candidate = build_candidates()[0]
    agent = UserAgent()

    rational = agent.evaluate([candidate], UserProfileType.rational)[0]
    emotional = agent.evaluate([candidate], UserProfileType.emotional)[0]

    assert rational.feedback_reason != emotional.feedback_reason
    assert "理性分析型" in rational.feedback_reason
    assert "情绪驱动型" in emotional.feedback_reason


def test_scores_stay_in_required_ranges() -> None:
    results = UserAgent().evaluate(build_candidates(), UserProfileType.benefit_oriented)

    for result in results:
        assert 0 <= result.click_probability <= 1
        assert 0 <= result.reading_completion_tendency <= 100
        assert 0 <= result.interest_match_score <= 100
        assert 0 <= result.trust_score <= 100
        assert 0 <= result.content_value_score <= 100


@pytest.mark.parametrize("probability", [-0.1, 1.1])
def test_probability_out_of_range_is_rejected(probability: float) -> None:
    payload = UserAgent().evaluate(build_candidates()[:1], UserProfileType.rational)[0].model_dump()
    payload["click_probability"] = probability

    with pytest.raises(ValidationError):
        UserSimulationResult.model_validate(payload)


def test_user_results_pass_structured_schema_validation() -> None:
    results = UserAgent().evaluate(build_candidates(), UserProfileType.trend_following)

    for result in results:
        validated = UserSimulationResult.model_validate(result.model_dump())
        assert validated.candidate_version_id == result.candidate_version_id


def test_multiple_profiles_can_be_evaluated_and_summarized() -> None:
    grouped = UserAgent().evaluate_many_profiles(
        build_candidates()[:2],
        [UserProfileType.rational, UserProfileType.emotional],
    )
    summary = UserAgent().summarize_profile_divergence(grouped)

    assert set(grouped.keys()) == {UserProfileType.rational, UserProfileType.emotional}
    assert all(len(results) == 2 for results in grouped.values())
    assert len(summary) == 2
