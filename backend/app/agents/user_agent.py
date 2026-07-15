from typing import Dict, Iterable, List

from backend.app.schemas.content import XiaohongshuContentCandidate
from backend.app.schemas.enums import UserProfileType
from backend.app.schemas.results import UserSimulationResult


class UserAgent:
    def evaluate(
        self,
        candidates: Iterable[XiaohongshuContentCandidate],
        user_profile: UserProfileType,
    ) -> List[UserSimulationResult]:
        return [self._evaluate_candidate(candidate, user_profile) for candidate in candidates]

    def evaluate_many_profiles(
        self,
        candidates: Iterable[XiaohongshuContentCandidate],
        user_profiles: Iterable[UserProfileType],
    ) -> Dict[UserProfileType, List[UserSimulationResult]]:
        candidate_list = list(candidates)
        return {profile: self.evaluate(candidate_list, profile) for profile in user_profiles}

    def summarize_profile_divergence(
        self,
        grouped_results: Dict[UserProfileType, List[UserSimulationResult]],
    ) -> List[str]:
        summaries: List[str] = []
        for profile, results in grouped_results.items():
            if not results:
                continue
            average_click = sum(result.click_probability for result in results) / len(results)
            average_trust = sum(result.trust_score for result in results) / len(results)
            summaries.append(
                f"{profile.value} 平均点击概率 {average_click:.2f}，平均信任感 {average_trust:.0f}。"
            )
        return summaries

    def _evaluate_candidate(
        self,
        candidate: XiaohongshuContentCandidate,
        user_profile: UserProfileType,
    ) -> UserSimulationResult:
        profile_weights = self._profile_weights(user_profile)
        title_signal = self._score_title(candidate.title)
        structure_signal = self._score_structure(candidate)
        trust_signal = self._score_trust(candidate)
        value_signal = self._score_value(candidate)

        interest_match = self._bounded_score(
            int(
                title_signal * profile_weights["title"]
                + structure_signal * profile_weights["structure"]
                + value_signal * profile_weights["value"]
                + trust_signal * profile_weights["trust"]
            )
        )
        trust_score = self._bounded_score(trust_signal + profile_weights["trust_bonus"])
        completion = self._bounded_score(int((structure_signal + value_signal + trust_score) / 3))
        click_probability = round(self._bounded_score(title_signal + profile_weights["click_bonus"]) / 100, 2)

        return UserSimulationResult(
            candidate_version_id=candidate.version_id,
            user_profile=user_profile,
            click_probability=click_probability,
            reading_completion_tendency=completion,
            interest_match_score=interest_match,
            trust_score=trust_score,
            content_value_score=value_signal,
            attraction_points=self._attraction_points(candidate, user_profile),
            drop_off_points=self._drop_off_points(candidate, user_profile),
            feedback_reason=self._feedback_reason(user_profile, candidate),
        )

    def _profile_weights(self, user_profile: UserProfileType) -> Dict[str, int]:
        if user_profile == UserProfileType.emotional:
            return {"title": 35, "structure": 15, "value": 25, "trust": 25, "click_bonus": 8, "trust_bonus": -2}
        if user_profile == UserProfileType.benefit_oriented:
            return {"title": 25, "structure": 20, "value": 35, "trust": 20, "click_bonus": 5, "trust_bonus": 0}
        if user_profile == UserProfileType.trend_following:
            return {"title": 35, "structure": 20, "value": 20, "trust": 25, "click_bonus": 7, "trust_bonus": -1}
        return {"title": 22, "structure": 26, "value": 27, "trust": 25, "click_bonus": 2, "trust_bonus": 4}

    def _score_title(self, title: str) -> int:
        score = 62
        if any(keyword in title for keyword in ["3", "清单", "自查", "判断"]):
            score += 12
        if any(keyword in title for keyword in ["朋友", "怎么劝"]):
            score += 9
        if len(title) <= 32:
            score += 6
        return self._bounded_score(score)

    def _score_structure(self, candidate: XiaohongshuContentCandidate) -> int:
        score = 64
        if "\n" in candidate.body:
            score += 8
        if any(tag in candidate.strategy_tags for tag in ["清单结构", "实用判断", "信息型标题"]):
            score += 10
        if len(candidate.body) >= 120:
            score += 6
        return self._bounded_score(score)

    def _score_trust(self, candidate: XiaohongshuContentCandidate) -> int:
        score = 66
        trust_terms = ["避免", "风险", "条件", "判断", "案例", "边界"]
        score += sum(4 for term in trust_terms if term in candidate.body or term in candidate.risk_warning)
        return self._bounded_score(score)

    def _score_value(self, candidate: XiaohongshuContentCandidate) -> int:
        score = 64
        value_terms = ["步骤", "清单", "判断", "自查", "案例", "复盘"]
        score += sum(5 for term in value_terms if term in candidate.body or term in candidate.title)
        return self._bounded_score(score)

    def _attraction_points(
        self,
        candidate: XiaohongshuContentCandidate,
        user_profile: UserProfileType,
    ) -> List[str]:
        if user_profile == UserProfileType.rational:
            return ["结构清晰", "风险边界明确", "判断框架具体"]
        if user_profile == UserProfileType.benefit_oriented:
            return ["能看到执行路径", "和实际收益目标相关", "有自查或步骤"]
        if user_profile == UserProfileType.emotional:
            return ["标题有代入感", "表达不生硬", "容易产生共鸣"]
        return ["选题贴近趋势", "标题容易被注意", "适合收藏或转发"]

    def _drop_off_points(
        self,
        candidate: XiaohongshuContentCandidate,
        user_profile: UserProfileType,
    ) -> List[str]:
        if user_profile == UserProfileType.rational:
            return ["还可以补充真实案例或数据"]
        if user_profile == UserProfileType.benefit_oriented:
            return ["转化路径可以更明确"]
        if user_profile == UserProfileType.emotional:
            return ["情绪张力仍然偏克制"]
        return ["热点感可以进一步增强"]

    def _feedback_reason(
        self,
        user_profile: UserProfileType,
        candidate: XiaohongshuContentCandidate,
    ) -> str:
        if user_profile == UserProfileType.rational:
            return "理性分析型用户更关注结构、证据和风险边界，该版本的克制表达有助于提升信任。"
        if user_profile == UserProfileType.benefit_oriented:
            return "利益导向型用户关注是否能落地执行，该版本通过步骤或清单增强了可操作感。"
        if user_profile == UserProfileType.emotional:
            return "情绪驱动型用户更容易被代入感和共鸣吸引，该版本需要保持真实但增加情绪连接。"
        return "跟风型用户更关注趋势和可传播性，该版本需要让标题与收藏价值更突出。"

    def _bounded_score(self, value: int) -> int:
        return max(0, min(100, value))
