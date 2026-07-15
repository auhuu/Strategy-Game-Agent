import json
from pathlib import Path
from typing import Dict, List, Optional

from backend.app.schemas.platform_template import PlatformTemplateConfig, RiskMatch


class PlatformTemplateNotFoundError(ValueError):
    pass


class PlatformTemplateLoader:
    def __init__(self, template_dir: Optional[Path] = None) -> None:
        self.template_dir = template_dir or Path(__file__).resolve().parents[1] / "templates" / "platforms"

    def get_template(self, platform: str) -> PlatformTemplateConfig:
        template_path = self.template_dir / f"{platform}.json"
        if not template_path.exists():
            raise PlatformTemplateNotFoundError(f"Platform template '{platform}' was not found.")

        with template_path.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        return PlatformTemplateConfig.model_validate(payload)

    def get_scoring_weights(self, platform: str) -> Dict[str, float]:
        template = self.get_template(platform)
        return {dimension.key: dimension.weight for dimension in template.scoring_dimensions}

    def detect_risk(self, platform: str, text: str) -> List[RiskMatch]:
        normalized_text = text.lower()
        matches: List[RiskMatch] = []
        template = self.get_template(platform)

        for rule in template.risk_rules:
            matched_patterns = [pattern for pattern in rule.patterns if pattern.lower() in normalized_text]
            if matched_patterns:
                matches.append(
                    RiskMatch(
                        rule_key=rule.key,
                        rule_name=rule.name,
                        level=rule.level,
                        matched_patterns=matched_patterns,
                    )
                )

        return matches
