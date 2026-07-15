import json
from pathlib import Path

from backend.app.agents import CreatorAgent, PlatformAgent
from backend.app.schemas import PlatformEvaluationResult, RiskLevel, XiaohongshuContentCandidate
from backend.app.services.optimization_detector import OptimizationDetector
from backend.app.services.task_parser import TaskParser


def build_candidates():
    raw_input = "帮我优化一篇关于 AI 副业的小红书内容，提高点击率但不要太标题党"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)
    return [output.candidate for output in CreatorAgent().generate(parsed, optimization)]


def high_risk_candidate() -> XiaohongshuContentCandidate:
    return XiaohongshuContentCandidate(
        version_id="risk-a",
        title="震惊！AI 副业月入10万，保证有效，不看后悔",
        body="这个方法人人都能复制，照做就行，马上下单私信领取。",
        topic_tags=["AI副业"],
        cover_suggestion="使用强刺激收益数字。",
        strategy_tags=["强刺激", "转化导向"],
        revision_reason="测试高风险规则。",
        risk_warning="缺少风险提示。",
        publishing_suggestion="引导用户私信领取。",
    )


def test_normal_content_gets_reasonable_recommendation_and_low_risk() -> None:
    result = PlatformAgent().evaluate(build_candidates()[:1])[0]

    assert result.risk_level == RiskLevel.low
    assert result.platform_score >= 70
    assert result.recommendation_strength >= 60
    assert result.quality_improvement_suggestions


def test_clickbait_or_exaggerated_content_outputs_high_risk_reasons() -> None:
    result = PlatformAgent().evaluate([high_risk_candidate()])[0]

    assert result.risk_level == RiskLevel.high
    assert any("夸大收益" in reason for reason in result.risk_reasons)
    assert any("不可验证承诺" in reason for reason in result.risk_reasons)
    assert result.recommendation_strength < 60


def test_high_risk_title_sample_is_marked_high_risk() -> None:
    candidate = high_risk_candidate()
    result = PlatformAgent().evaluate_candidate(candidate)

    assert result.risk_level == RiskLevel.high
    assert any("标题党" in reason or "夸大收益" in reason for reason in result.risk_reasons)


def test_modified_template_weight_changes_platform_score(tmp_path: Path) -> None:
    source_path = Path("backend/app/templates/platforms/xiaohongshu.json")
    payload = json.loads(source_path.read_text(encoding="utf-8"))
    for dimension in payload["scoring_dimensions"]:
        if dimension["key"] == "risk_control":
            dimension["weight"] = 0.7
        elif dimension["key"] == "title_attractiveness":
            dimension["weight"] = 0.1
        elif dimension["key"] == "content_quality":
            dimension["weight"] = 0.1
        elif dimension["key"] == "user_value":
            dimension["weight"] = 0.1
        else:
            dimension["weight"] = 0.0

    target_dir = tmp_path / "platforms"
    target_dir.mkdir()
    (target_dir / "xiaohongshu.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    candidate = high_risk_candidate()
    default_score = PlatformAgent().evaluate_candidate(candidate).platform_score
    modified_score = PlatformAgent(template_dir=target_dir).evaluate_candidate(candidate).platform_score

    assert modified_score < default_score


def test_platform_evaluation_passes_structured_schema_validation() -> None:
    result = PlatformAgent().evaluate(build_candidates()[:1])[0]
    validated = PlatformEvaluationResult.model_validate(result.model_dump())

    assert validated.candidate_version_id == result.candidate_version_id
    assert 0 <= validated.platform_score <= 100
    assert 0 <= validated.recommendation_strength <= 100
