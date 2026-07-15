from backend.app.schemas import (
    AdjustmentAction,
    ConflictPoint,
    ConflictType,
)
from backend.app.services.strategy_adjustment_generator import StrategyAdjustmentGenerator


def conflict(
    conflict_type: ConflictType,
    version_id: str = "version-a",
    severity: int = 82,
) -> ConflictPoint:
    return ConflictPoint(
        conflict_type=conflict_type,
        candidate_version_id=version_id,
        severity=severity,
        explanation="测试冲突解释。",
        evidence=["Creator 点击吸引力 95", "Platform 风险等级 high"],
    )


def test_high_risk_title_generates_instruction_to_reduce_exaggerated_claims() -> None:
    instructions = StrategyAdjustmentGenerator().generate(
        [conflict(ConflictType.click_vs_platform_risk, severity=94)]
    )

    instruction = instructions[0]
    assert instruction.action == AdjustmentAction.reduce_risk
    assert instruction.priority >= 90
    assert "降低" in instruction.instruction
    assert "夸张承诺" in instruction.instruction
    assert any("不得承诺具体收益" in item for item in instruction.avoid)
    assert any("不可验证" in item for item in instruction.avoid)


def test_low_user_interest_generates_instruction_to_enhance_hook_or_relevance() -> None:
    instructions = StrategyAdjustmentGenerator().generate(
        [conflict(ConflictType.platform_vs_user_interest, severity=61)]
    )

    instruction = instructions[0]
    assert instruction.action == AdjustmentAction.enhance_user_relevance
    assert "开头钩子" in instruction.instruction
    assert "用户相关性" in instruction.instruction
    assert any("低风险表达" in item for item in instruction.preserve)


def test_value_spread_conflict_generates_instruction_to_improve_spread() -> None:
    instructions = StrategyAdjustmentGenerator().generate(
        [conflict(ConflictType.content_value_vs_spread, severity=55)]
    )

    instruction = instructions[0]
    assert instruction.action == AdjustmentAction.improve_spread
    assert "标题" in instruction.instruction
    assert "互动" in instruction.instruction
    assert any("核心方法" in item for item in instruction.preserve)


def test_adjustment_instructions_do_not_conflict_with_platform_risk_rules() -> None:
    conflicts = [
        conflict(ConflictType.click_vs_platform_risk, version_id="risk", severity=95),
        conflict(ConflictType.platform_vs_user_interest, version_id="interest", severity=65),
        conflict(ConflictType.content_value_vs_spread, version_id="spread", severity=52),
    ]

    instructions = StrategyAdjustmentGenerator().generate(conflicts)
    instruction_text = " ".join(
        [instruction.instruction + " ".join(instruction.avoid) for instruction in instructions]
    )

    forbidden_terms = ["保证有效", "照做就行", "一周赚 10 万", "月入10万"]
    assert all(term not in instruction_text for term in forbidden_terms)
    assert any("不得" in " ".join(instruction.avoid) for instruction in instructions)


def test_adjustment_instructions_are_sorted_by_priority() -> None:
    instructions = StrategyAdjustmentGenerator().generate(
        [
            conflict(ConflictType.content_value_vs_spread, version_id="low", severity=40),
            conflict(ConflictType.click_vs_platform_risk, version_id="high", severity=72),
        ]
    )

    assert [instruction.candidate_version_id for instruction in instructions] == ["high", "low"]


def test_no_conflict_generates_preserve_strength_instruction() -> None:
    instructions = StrategyAdjustmentGenerator().generate([])

    assert len(instructions) == 1
    assert instructions[0].action == AdjustmentAction.preserve_strength
    assert instructions[0].source_conflict_type == ConflictType.no_major_conflict
    assert "保持低风险表达" in instructions[0].instruction
