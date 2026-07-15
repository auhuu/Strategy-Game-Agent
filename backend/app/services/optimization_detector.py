from typing import List, Optional

from backend.app.schemas.optimization import OptimizationDetectionResult, OptimizationTarget
from backend.app.schemas.parser import ParsedTask


class OptimizationDetector:
    def detect(self, raw_input: str, parsed_task: Optional[ParsedTask] = None) -> OptimizationDetectionResult:
        text = raw_input.strip()
        if not text:
            raise ValueError("Optimization input cannot be empty.")

        title_like = self._looks_like_title(text)
        has_body = self._has_body(text)
        structure_issue = self._has_structure_issue(text)

        if structure_issue and has_body:
            return OptimizationDetectionResult(
                primary_target=OptimizationTarget.structure,
                secondary_targets=[OptimizationTarget.body],
                reason="输入包含较完整正文，并明确出现结构混乱、顺序不清或段落问题，优先优化内容结构，其次优化正文表达。",
                evidence=self._collect_evidence(text, ["结构", "混乱", "段落", "逻辑", "顺序"]),
            )

        if title_like and not has_body:
            return OptimizationDetectionResult(
                primary_target=OptimizationTarget.title,
                secondary_targets=[OptimizationTarget.opening],
                reason="输入更像已有标题或标题改写请求，且没有提供完整正文，因此优先优化标题，并补充开头方向。",
                evidence=self._collect_evidence(text, ["标题", "题目", "开头"]),
            )

        if has_body:
            return OptimizationDetectionResult(
                primary_target=OptimizationTarget.body,
                secondary_targets=[OptimizationTarget.structure],
                reason="输入已经包含较长正文内容，适合优先优化正文表达，并检查结构是否需要同步调整。",
                evidence=["检测到较长正文或多段内容"],
            )

        if parsed_task and parsed_task.content_type == "图文笔记":
            return OptimizationDetectionResult(
                primary_target=OptimizationTarget.full_content,
                secondary_targets=[OptimizationTarget.topic],
                reason="输入只有内容方向且任务类型为图文笔记，需要从完整内容版本开始生成，同时保留选题优化。",
                evidence=["未检测到已有标题或正文", f"解析内容类型为 {parsed_task.content_type}"],
            )

        return OptimizationDetectionResult(
            primary_target=OptimizationTarget.topic,
            secondary_targets=[OptimizationTarget.full_content],
            reason="输入主要是主题或方向，没有提供现成标题和正文，因此优先优化选题，也可以生成完整内容版本。",
            evidence=["未检测到已有标题", "未检测到完整正文"],
        )

    def _looks_like_title(self, text: str) -> bool:
        if any(keyword in text for keyword in ["标题", "题目", "开头"]):
            return True
        return len(text) <= 45 and "\n" not in text and any(mark in text for mark in ["？", "?", "！", "!"])

    def _has_body(self, text: str) -> bool:
        return len(text) >= 120 or "\n" in text or any(keyword in text for keyword in ["正文", "第一段", "第二段", "结尾"])

    def _has_structure_issue(self, text: str) -> bool:
        return any(keyword in text for keyword in ["结构混乱", "结构", "逻辑不清", "顺序", "段落", "层次"])

    def _collect_evidence(self, text: str, keywords: List[str]) -> List[str]:
        evidence = [f"命中关键词：{keyword}" for keyword in keywords if keyword in text]
        return evidence or ["命中启发式判定规则"]
