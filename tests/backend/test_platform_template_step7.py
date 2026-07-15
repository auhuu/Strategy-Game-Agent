import json
from pathlib import Path

import pytest

from backend.app.schemas import RiskLevel
from backend.app.services.platform_template_loader import PlatformTemplateLoader, PlatformTemplateNotFoundError


REQUIRED_DIMENSIONS = {
    "title_attractiveness",
    "content_quality",
    "user_value",
    "interaction_potential",
    "risk_control",
    "marketing_feel",
    "clickbait_risk",
    "promise_credibility",
}


def test_load_xiaohongshu_template_returns_complete_config() -> None:
    template = PlatformTemplateLoader().get_template("xiaohongshu")
    dimension_keys = {dimension.key for dimension in template.scoring_dimensions}
    risk_levels = {rule.level for rule in template.risk_rules}

    assert template.platform == "xiaohongshu"
    assert REQUIRED_DIMENSIONS.issubset(dimension_keys)
    assert {RiskLevel.low, RiskLevel.medium, RiskLevel.high}.issubset(risk_levels)
    assert template.prompt_fragments.evaluation_focus
    assert template.prompt_fragments.risk_review
    assert template.prompt_fragments.improvement_guidance


def test_modified_template_weight_can_be_loaded(tmp_path: Path) -> None:
    source_path = Path("backend/app/templates/platforms/xiaohongshu.json")
    payload = json.loads(source_path.read_text(encoding="utf-8"))
    payload["scoring_dimensions"][0]["weight"] = 0.21

    target_dir = tmp_path / "platforms"
    target_dir.mkdir()
    (target_dir / "xiaohongshu.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    weights = PlatformTemplateLoader(template_dir=target_dir).get_scoring_weights("xiaohongshu")

    assert weights["title_attractiveness"] == 0.21


def test_high_risk_title_is_detected_by_template_rules() -> None:
    matches = PlatformTemplateLoader().detect_risk(
        "xiaohongshu",
        "普通人做 AI 副业，月入10万，保证有效，不看后悔",
    )
    high_risk_keys = {match.rule_key for match in matches if match.level == RiskLevel.high}

    assert {"exaggerated_income", "unverifiable_promise", "clickbait"}.issubset(high_risk_keys)


def test_all_scoring_weights_are_readable_for_future_scoring() -> None:
    weights = PlatformTemplateLoader().get_scoring_weights("xiaohongshu")

    assert REQUIRED_DIMENSIONS.issubset(weights.keys())
    assert all(isinstance(value, float) for value in weights.values())
    assert round(sum(weights.values()), 2) == 1.0


def test_missing_platform_template_returns_clear_error() -> None:
    with pytest.raises(PlatformTemplateNotFoundError, match="does-not-exist"):
        PlatformTemplateLoader().get_template("does-not-exist")
