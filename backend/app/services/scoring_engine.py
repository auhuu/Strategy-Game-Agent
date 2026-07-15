from typing import Dict, Iterable, List

from backend.app.schemas.enums import RiskLevel
from backend.app.schemas.results import CreatorAgentOutput, PlatformEvaluationResult, UserSimulationResult
from backend.app.schemas.scoring import CandidateScore, ScoringResult


class ScoringEngine:
    def __init__(self, creator_weight: float = 0.3, user_weight: float = 0.35, platform_weight: float = 0.35) -> None:
        self.creator_weight = creator_weight
        self.user_weight = user_weight
        self.platform_weight = platform_weight

    def score(
        self,
        creator_outputs: Iterable[CreatorAgentOutput],
        user_results: Iterable[UserSimulationResult],
        platform_results: Iterable[PlatformEvaluationResult],
    ) -> ScoringResult:
        creators = {output.candidate.version_id: output for output in creator_outputs}
        users = {result.candidate_version_id: result for result in user_results}
        platforms = {result.candidate_version_id: result for result in platform_results}

        candidate_scores: List[CandidateScore] = []
        for version_id in creators:
            if version_id not in users or version_id not in platforms:
                raise ValueError(f"Missing scoring inputs for candidate '{version_id}'.")
            candidate_scores.append(
                self._score_candidate(version_id, creators[version_id], users[version_id], platforms[version_id])
            )

        ranked = sorted(candidate_scores, key=lambda score: score.overall_score, reverse=True)
        ranked_scores = [
            score.model_copy(update={"rank": index + 1})
            for index, score in enumerate(ranked)
        ]

        return ScoringResult(
            candidate_scores=ranked_scores,
            ranked_candidate_version_ids=[score.candidate_version_id for score in ranked_scores],
            recommended_candidate_version_id=ranked_scores[0].candidate_version_id,
        )

    def _score_candidate(
        self,
        version_id: str,
        creator: CreatorAgentOutput,
        user: UserSimulationResult,
        platform: PlatformEvaluationResult,
    ) -> CandidateScore:
        creator_score = self._creator_score(creator)
        user_score = self._user_score(user)
        platform_score = platform.platform_score
        risk_penalty = self._risk_penalty(platform.risk_level)

        weighted = (
            creator_score * self.creator_weight
            + user_score * self.user_weight
            + platform_score * self.platform_weight
            - risk_penalty
        )
        overall_score = self._bounded_score(round(weighted))

        return CandidateScore(
            candidate_version_id=version_id,
            creator_score=creator_score,
            user_score=user_score,
            platform_score=platform_score,
            overall_score=overall_score,
            rank=1,
            risk_level=platform.risk_level,
            risk_penalty=risk_penalty,
            scoring_reason=self._reason(creator_score, user_score, platform_score, platform.risk_level, risk_penalty),
        )

    def _creator_score(self, creator: CreatorAgentOutput) -> int:
        return self._bounded_score(
            round(
                creator.click_attractiveness_score * 0.4
                + creator.conversion_potential_score * 0.3
                + creator.spread_potential_score * 0.3
            )
        )

    def _user_score(self, user: UserSimulationResult) -> int:
        click_score = user.click_probability * 100
        return self._bounded_score(
            round(
                click_score * 0.25
                + user.reading_completion_tendency * 0.2
                + user.interest_match_score * 0.25
                + user.trust_score * 0.15
                + user.content_value_score * 0.15
            )
        )

    def _risk_penalty(self, risk_level: RiskLevel) -> int:
        if risk_level == RiskLevel.high:
            return 32
        if risk_level == RiskLevel.medium:
            return 12
        return 0

    def _reason(self, creator_score: int, user_score: int, platform_score: int, risk_level: RiskLevel, risk_penalty: int) -> str:
        if risk_level == RiskLevel.high:
            return f"平台风险为 high，综合分已降权 {risk_penalty} 分，避免高点击高风险内容优先推荐。"
        return f"综合平衡 Creator {creator_score}、User {user_score}、Platform {platform_score} 三方评分。"

    def _bounded_score(self, value: int) -> int:
        return max(0, min(100, value))
