from typing import Iterable, List

from backend.app.schemas.convergence import ConvergenceResult, ConvergenceStatus
from backend.app.schemas.enums import RiskLevel


class ConvergenceDetector:
    def __init__(self, stable_score_delta_threshold: int = 2) -> None:
        self.stable_score_delta_threshold = stable_score_delta_threshold

    def detect(self, rounds: Iterable, max_rounds: int) -> ConvergenceResult:
        round_list = list(rounds)
        if not round_list:
            raise ValueError("At least one round is required for convergence detection.")

        last_round = round_list[-1]
        last_top_score = self._top_score(last_round)
        strategy_path = self._strategy_path(round_list)

        if len(round_list) >= 2:
            previous_round = round_list[-2]
            previous_top_score = self._top_score(previous_round)
            stable_top = self._base_version(previous_top_score.candidate_version_id) == self._base_version(
                last_top_score.candidate_version_id
            )
            score_delta = last_top_score.overall_score - previous_top_score.overall_score
            risk_acceptable = last_top_score.risk_level != RiskLevel.high

            if stable_top and risk_acceptable:
                return ConvergenceResult(
                    status=ConvergenceStatus.converged,
                    converged=True,
                    reason="连续两轮最高分候选策略一致，且最终版本平台风险可接受，判断为收敛。",
                    final_candidate_version_id=last_top_score.candidate_version_id,
                    stable_top_candidate=True,
                    score_delta=score_delta,
                    strategy_path=strategy_path,
                )

            if abs(score_delta) <= self.stable_score_delta_threshold and risk_acceptable:
                return ConvergenceResult(
                    status=ConvergenceStatus.converged,
                    converged=True,
                    reason=f"最高分提升幅度为 {score_delta}，低于稳定阈值 {self.stable_score_delta_threshold}，判断为趋稳收敛。",
                    final_candidate_version_id=last_top_score.candidate_version_id,
                    stable_top_candidate=stable_top,
                    score_delta=score_delta,
                    strategy_path=strategy_path,
                )

        if len(round_list) >= max_rounds:
            return ConvergenceResult(
                status=ConvergenceStatus.max_round_reached,
                converged=False,
                reason="已达到深度模式最大轮次，停止继续生成，并返回当前最高分推荐版本。",
                final_candidate_version_id=last_top_score.candidate_version_id,
                stable_top_candidate=False,
                score_delta=self._score_delta(round_list),
                strategy_path=strategy_path,
            )

        return ConvergenceResult(
            status=ConvergenceStatus.not_converged,
            converged=False,
            reason="当前轮次尚未满足连续稳定、低提升幅度或最大轮次条件。",
            final_candidate_version_id=last_top_score.candidate_version_id,
            stable_top_candidate=False,
            score_delta=self._score_delta(round_list),
            strategy_path=strategy_path,
        )

    def _top_score(self, round_result):
        for score in round_result.scoring_result.candidate_scores:
            if score.candidate_version_id == round_result.scoring_result.recommended_candidate_version_id:
                return score
        return round_result.scoring_result.candidate_scores[0]

    def _score_delta(self, rounds: List) -> int:
        if len(rounds) < 2:
            return 0
        return self._top_score(rounds[-1]).overall_score - self._top_score(rounds[-2]).overall_score

    def _strategy_path(self, rounds: List) -> List[str]:
        path: List[str] = []
        for round_result in rounds:
            top_score = self._top_score(round_result)
            path.append(
                f"Round {round_result.round_number}: {top_score.candidate_version_id} 综合分 {top_score.overall_score}"
            )
        return path

    def _base_version(self, version_id: str) -> str:
        parts = version_id.split("-", 2)
        if len(parts) == 3 and parts[0] == "round" and parts[1].isdigit():
            return parts[2]
        return version_id
