from pathlib import Path
from typing import Dict, Iterable, List, Optional

from backend.app.schemas.content import XiaohongshuContentCandidate
from backend.app.schemas.enums import RiskLevel
from backend.app.schemas.results import PlatformEvaluationResult
from backend.app.services.platform_template_loader import PlatformTemplateLoader


class PlatformAgent:
    def __init__(self, platform: str = "xiaohongshu", template_dir: Optional[Path] = None) -> None:
        self.platform = platform
        self.template_loader = PlatformTemplateLoader(template_dir=template_dir)

    def evaluate(self, candidates: Iterable[XiaohongshuContentCandidate]) -> List[PlatformEvaluationResult]:
        return [self.evaluate_candidate(candidate) for candidate in candidates]

    def evaluate_candidate(self, candidate: XiaohongshuContentCandidate) -> PlatformEvaluationResult:
        dimension_scores = self._dimension_scores(candidate)
        weights = self.template_loader.get_scoring_weights(self.platform)
        risk_matches = self.template_loader.detect_risk(self.platform, self._candidate_text(candidate))
        risk_level = self._risk_level(risk_matches)
        risk_penalty = self._risk_penalty(risk_level)

        weighted_score = sum(dimension_scores[key] * weights[key] for key in weights)
        platform_score = self._bounded_score(round(weighted_score - risk_penalty))
        recommendation_strength = self._bounded_score(
            round(platform_score * 0.72 + dimension_scores["interaction_potential"] * 0.28 - risk_penalty)
        )

        return PlatformEvaluationResult(
            candidate_version_id=candidate.version_id,
            platform_score=platform_score,
            recommendation_strength=recommendation_strength,
            risk_level=risk_level,
            risk_reasons=self._risk_reasons(risk_matches),
            content_quality_score=dimension_scores["content_quality"],
            user_experience_score=self._bounded_score(
                round((dimension_scores["user_value"] + dimension_scores["risk_control"]) / 2)
            ),
            quality_improvement_suggestions=self._quality_suggestions(candidate, risk_level),
        )

    def _dimension_scores(self, candidate: XiaohongshuContentCandidate) -> Dict[str, int]:
        text = self._candidate_text(candidate)
        return {
            "title_attractiveness": self._score_title(candidate),
            "content_quality": self._score_content_quality(candidate),
            "user_value": self._score_user_value(candidate),
            "interaction_potential": self._score_interaction(candidate),
            "risk_control": self._score_risk_control(text),
            "marketing_feel": self._score_marketing_feel(text),
            "clickbait_risk": self._score_clickbait_alignment(candidate),
            "promise_credibility": self._score_promise_credibility(text),
        }

    def _candidate_text(self, candidate: XiaohongshuContentCandidate) -> str:
        return " ".join(
            [
                candidate.title,
                candidate.body,
                " ".join(candidate.topic_tags),
                candidate.cover_suggestion,
                " ".join(candidate.strategy_tags),
                candidate.revision_reason,
                candidate.risk_warning,
                candidate.publishing_suggestion,
            ]
        )

    def _risk_level(self, risk_matches) -> RiskLevel:
        levels = {match.level for match in risk_matches}
        if RiskLevel.high in levels:
            return RiskLevel.high
        if RiskLevel.medium in levels:
            return RiskLevel.medium
        return RiskLevel.low

    def _risk_penalty(self, risk_level: RiskLevel) -> int:
        if risk_level == RiskLevel.high:
            return 35
        if risk_level == RiskLevel.medium:
            return 14
        return 0

    def _risk_reasons(self, risk_matches) -> List[str]:
        return [
            f"{match.rule_name}：命中 {', '.join(match.matched_patterns)}"
            for match in risk_matches
            if match.level != RiskLevel.low
        ]

    def _quality_suggestions(self, candidate: XiaohongshuContentCandidate, risk_level: RiskLevel) -> List[str]:
        suggestions: List[str] = []
        if risk_level == RiskLevel.high:
            suggestions.append("移除夸大收益、不可验证承诺或标题党表达。")
        if "案例" not in candidate.body:
            suggestions.append("补充真实案例、边界条件或执行过程。")
        if len(candidate.topic_tags) < 2:
            suggestions.append("补充更具体的话题标签，提升平台理解度。")
        if not suggestions:
            suggestions.append("保持低风险表达，并继续强化正文兑现度。")
        return suggestions

    def _score_title(self, candidate: XiaohongshuContentCandidate) -> int:
        score = 68
        if any(token in candidate.title for token in ["3", "清单", "自查", "判断"]):
            score += 10
        if len(candidate.title) <= 32:
            score += 6
        return self._bounded_score(score)

    def _score_content_quality(self, candidate: XiaohongshuContentCandidate) -> int:
        score = 66
        if len(candidate.body) >= 120:
            score += 8
        if "\n" in candidate.body:
            score += 6
        if any(term in candidate.body for term in ["第一", "第二", "1.", "2.", "步骤"]):
            score += 8
        return self._bounded_score(score)

    def _score_user_value(self, candidate: XiaohongshuContentCandidate) -> int:
        score = 64
        for term in ["判断", "步骤", "清单", "案例", "复盘", "自查"]:
            if term in candidate.body or term in candidate.title:
                score += 5
        return self._bounded_score(score)

    def _score_interaction(self, candidate: XiaohongshuContentCandidate) -> int:
        score = 62
        if "留言" in candidate.publishing_suggestion or "评论" in candidate.publishing_suggestion:
            score += 12
        if any(tag in candidate.strategy_tags for tag in ["收藏导向", "共鸣表达", "清单结构"]):
            score += 8
        return self._bounded_score(score)

    def _score_risk_control(self, text: str) -> int:
        risk_matches = self.template_loader.detect_risk(self.platform, text)
        risk_level = self._risk_level(risk_matches)
        if risk_level == RiskLevel.high:
            return 35
        if risk_level == RiskLevel.medium:
            return 62
        return 84

    def _score_marketing_feel(self, text: str) -> int:
        risk_matches = self.template_loader.detect_risk(self.platform, text)
        has_marketing_risk = any(match.rule_key == "over_marketing" for match in risk_matches)
        return 42 if has_marketing_risk else 82

    def _score_clickbait_alignment(self, candidate: XiaohongshuContentCandidate) -> int:
        risk_matches = self.template_loader.detect_risk(self.platform, candidate.title)
        has_clickbait = any(match.rule_key == "clickbait" for match in risk_matches)
        return 38 if has_clickbait else 80

    def _score_promise_credibility(self, text: str) -> int:
        risk_matches = self.template_loader.detect_risk(self.platform, text)
        has_promise_risk = any(match.rule_key in {"exaggerated_income", "unverifiable_promise"} for match in risk_matches)
        return 34 if has_promise_risk else 82

    def _bounded_score(self, value: int) -> int:
        return max(0, min(100, value))
