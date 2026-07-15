from typing import Iterable, List

from backend.app.schemas.adjustment import AdjustmentAction, StrategyAdjustmentInstruction
from backend.app.schemas.conflict import ConflictPoint, ConflictType


class StrategyAdjustmentGenerator:
    def generate(self, conflicts: Iterable[ConflictPoint]) -> List[StrategyAdjustmentInstruction]:
        conflict_list = list(conflicts)
        if not conflict_list:
            return [self._fallback_instruction()]
        instructions = [self._instruction_for_conflict(conflict) for conflict in conflict_list]
        return sorted(instructions, key=lambda instruction: instruction.priority, reverse=True)

    def _instruction_for_conflict(self, conflict: ConflictPoint) -> StrategyAdjustmentInstruction:
        if conflict.conflict_type == ConflictType.click_vs_platform_risk:
            return StrategyAdjustmentInstruction(
                candidate_version_id=conflict.candidate_version_id,
                source_conflict_type=conflict.conflict_type,
                priority=self._priority(conflict),
                action=AdjustmentAction.reduce_risk,
                instruction=(
                    "降低标题和正文中的夸张承诺、绝对化收益和强刺激表达，改为可验证的条件、步骤、"
                    "真实边界和风险提示。"
                ),
                rationale="该版本点击吸引力较强，但平台风险会限制推荐，需要先降风险再保留吸引力。",
                preserve=["保留用户关心的具体利益点", "保留清晰的行动入口"],
                avoid=["不得承诺具体收益", "不得使用不可验证的确定性表达", "不得强化标题党"],
            )

        if conflict.conflict_type == ConflictType.platform_vs_user_interest:
            return StrategyAdjustmentInstruction(
                candidate_version_id=conflict.candidate_version_id,
                source_conflict_type=conflict.conflict_type,
                priority=self._priority(conflict),
                action=AdjustmentAction.enhance_user_relevance,
                instruction=(
                    "增强开头钩子和用户相关性，把目标用户的具体场景、痛点或决策问题前置，"
                    "让正文更快回答为什么值得继续看。"
                ),
                rationale="该版本平台质量稳定，但用户兴趣不足，需要提升目标画像的即时相关感。",
                preserve=["保留低风险表达", "保留平台认可的内容结构"],
                avoid=["不得用夸大收益换取兴趣", "不得牺牲正文兑现度"],
            )

        return StrategyAdjustmentInstruction(
            candidate_version_id=conflict.candidate_version_id,
            source_conflict_type=conflict.conflict_type,
            priority=self._priority(conflict),
            action=AdjustmentAction.improve_spread,
            instruction=(
                "在不降低信息价值的前提下，优化标题可读性、段落节奏和互动问题，"
                "增加可收藏、可评论或可转发的表达。"
            ),
            rationale="该版本内容价值较高，但传播潜力不足，需要提升包装和互动触发。",
            preserve=["保留核心方法和信息密度", "保留可信边界"],
            avoid=["不得为了传播弱化实用信息", "不得增加平台风险表达"],
        )

    def _fallback_instruction(self) -> StrategyAdjustmentInstruction:
        return StrategyAdjustmentInstruction(
            candidate_version_id="round-level",
            source_conflict_type=ConflictType.no_major_conflict,
            priority=30,
            action=AdjustmentAction.preserve_strength,
            instruction="未发现主要冲突，下一轮保持低风险表达、清晰结构和用户价值，同时轻微优化标题可读性。",
            rationale="当前三方目标没有明显对抗，深度模式下一轮应以保留优势和小幅改良为主。",
            preserve=["保留低风险表达", "保留清晰结构", "保留用户价值"],
            avoid=["不得增加夸张承诺", "不得牺牲正文兑现度"],
        )

    def _priority(self, conflict: ConflictPoint) -> int:
        if conflict.conflict_type == ConflictType.click_vs_platform_risk:
            return max(80, conflict.severity)
        return conflict.severity
