from backend.app.schemas import OptimizationTarget
from backend.app.services.optimization_detector import OptimizationDetector
from backend.app.services.task_parser import TaskParser


def test_topic_only_input_prioritizes_topic_or_full_content() -> None:
    result = OptimizationDetector().detect("AI 副业")

    assert result.primary_target == OptimizationTarget.topic
    assert OptimizationTarget.full_content in result.secondary_targets
    assert result.reason


def test_direction_input_with_parsed_note_prioritizes_full_content() -> None:
    raw_input = "帮我优化一篇关于 AI 副业的小红书内容"
    parsed = TaskParser().parse(raw_input)

    result = OptimizationDetector().detect(raw_input, parsed_task=parsed)

    assert result.primary_target == OptimizationTarget.full_content
    assert OptimizationTarget.topic in result.secondary_targets
    assert result.reason


def test_existing_title_without_body_prioritizes_title_and_opening() -> None:
    result = OptimizationDetector().detect("标题：普通人做 AI 副业，真的还有机会吗？")

    assert result.primary_target == OptimizationTarget.title
    assert OptimizationTarget.opening in result.secondary_targets
    assert "标题" in result.reason


def test_messy_full_body_prioritizes_structure_or_body() -> None:
    raw_input = (
        "这是一段正文，结构混乱，逻辑不清。\n"
        "先讲结果，又突然讲背景，然后重复讲 AI 副业适合谁。\n"
        "第二段没有承接，结尾也没有明确发布建议。"
    )

    result = OptimizationDetector().detect(raw_input)

    assert result.primary_target == OptimizationTarget.structure
    assert OptimizationTarget.body in result.secondary_targets
    assert result.evidence


def test_every_detection_has_readable_reason() -> None:
    detector = OptimizationDetector()

    samples = [
        "AI 副业",
        "标题：小红书涨粉还有机会吗？",
        "正文：我想讲一个 AI 副业故事，但是表达太散，需要优化正文。",
    ]

    for sample in samples:
        result = detector.detect(sample)
        assert len(result.reason) >= 10
        assert result.evidence
