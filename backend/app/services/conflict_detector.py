from typing import Dict, Iterable, List

from backend.app.schemas.conflict import ConflictPoint, ConflictType
from backend.app.schemas.enums import RiskLevel
from backend.app.schemas.results import CreatorAgentOutput, PlatformEvaluationResult, UserSimulationResult


class ConflictDetector:
    def detect(
        self,
        creator_outputs: Iterable[CreatorAgentOutput],
        user_results: Iterable[UserSimulationResult],
        platform_results: Iterable[PlatformEvaluationResult],
    ) -> List[ConflictPoint]:
        creators = {output.candidate.version_id: output for output in creator_outputs}
        users = {result.candidate_version_id: result for result in user_results}
        platforms = {result.candidate_version_id: result for result in platform_results}

        conflicts: List[ConflictPoint] = []
        for version_id, creator in creators.items():
            if version_id not in users or version_id not in platforms:
                raise ValueError(f"Missing conflict inputs for candidate '{version_id}'.")

            user = users[version_id]
            platform = platforms[version_id]
            conflicts.extend(self._detect_candidate_conflicts(version_id, creator, user, platform))

        return sorted(conflicts, key=lambda conflict: conflict.severity, reverse=True)

    def _detect_candidate_conflicts(
        self,
        version_id: str,
        creator: CreatorAgentOutput,
        user: UserSimulationResult,
        platform: PlatformEvaluationResult,
    ) -> List[ConflictPoint]:
        conflicts: List[ConflictPoint] = []

        click_signal = max(creator.click_attractiveness_score, round(user.click_probability * 100))
        risk_signal = self._risk_score(platform.risk_level)
        if click_signal >= 80 and (platform.risk_level == RiskLevel.high or platform.platform_score <= 55):
            conflicts.append(
                ConflictPoint(
                    conflict_type=ConflictType.click_vs_platform_risk,
                    candidate_version_id=version_id,
                    severity=self._bounded_score(round(click_signal * 0.55 + risk_signal * 0.45)),
                    explanation="候选版本具备较强点击吸引力，但平台风险或平台评分会限制推荐。",
                    evidence=[
                        f"Creator 点击吸引力 {creator.click_attractiveness_score}",
                        f"User 点击概率 {user.click_probability:.2f}",
                        f"Platform 风险等级 {platform.risk_level.value}",
                        f"Platform 评分 {platform.platform_score}",
                    ],
                )
            )

        if platform.platform_score >= 75 and user.interest_match_score <= 60:
            conflicts.append(
                ConflictPoint(
                    conflict_type=ConflictType.platform_vs_user_interest,
                    candidate_version_id=version_id,
                    severity=self._bounded_score(round((platform.platform_score - user.interest_match_score) * 1.4)),
                    explanation="候选版本符合平台质量判断，但目标用户兴趣匹配偏低。",
                    evidence=[
                        f"Platform 评分 {platform.platform_score}",
                        f"User 兴趣匹配 {user.interest_match_score}",
                        f"User 反馈：{user.feedback_reason}",
                    ],
                )
            )

        content_value_signal = max(user.content_value_score, platform.content_quality_score)
        spread_signal = creator.spread_potential_score
        if content_value_signal >= 80 and spread_signal <= 65:
            conflicts.append(
                ConflictPoint(
                    conflict_type=ConflictType.content_value_vs_spread,
                    candidate_version_id=version_id,
                    severity=self._bounded_score(round((content_value_signal - spread_signal) * 1.5)),
                    explanation="候选版本内容价值较高，但传播潜力不足，可能需要增强标题、结构或互动钩子。",
                    evidence=[
                        f"User 内容价值 {user.content_value_score}",
                        f"Platform 内容质量 {platform.content_quality_score}",
                        f"Creator 传播潜力 {creator.spread_potential_score}",
                    ],
                )
            )

        return conflicts

    def summarize_by_candidate(self, conflicts: Iterable[ConflictPoint]) -> Dict[str, List[ConflictPoint]]:
        grouped: Dict[str, List[ConflictPoint]] = {}
        for conflict in conflicts:
            grouped.setdefault(conflict.candidate_version_id, []).append(conflict)
        return grouped

    def _risk_score(self, risk_level: RiskLevel) -> int:
        if risk_level == RiskLevel.high:
            return 100
        if risk_level == RiskLevel.medium:
            return 65
        return 20

    def _bounded_score(self, value: int) -> int:
        return max(0, min(100, value))
