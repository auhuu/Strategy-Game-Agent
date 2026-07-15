import re
from typing import List, Optional

from backend.app.schemas.enums import PlatformName, UserProfileType
from backend.app.schemas.parser import ParsedTask
from backend.app.schemas.task import UserInput


class TaskParser:
    _structured_labels = ["平台", "内容目标", "用户画像", "执行模式", "已有文案", "优化目标", "约束"]

    def parse(self, raw_input: str, user_input: Optional[UserInput] = None) -> ParsedTask:
        normalized = raw_input.strip()
        if not normalized:
            raise ValueError("Task input cannot be empty.")

        structured_goal = self._extract_structured_field(normalized, "内容目标")
        semantic_text = user_input.content_goal if user_input else structured_goal or normalized
        platform = user_input.platform if user_input else self._infer_platform(normalized)
        user_profile, profile_source, target_audience = self._resolve_profile(
            f"{normalized} {semantic_text}",
            user_input,
        )
        constraints = self._resolve_constraints(normalized, semantic_text, user_input)

        return ParsedTask(
            content_goal=user_input.content_goal if user_input else self._infer_goal(semantic_text),
            platform=platform,
            content_type=self._infer_content_type(semantic_text),
            user_profile=user_profile,
            profile_source=profile_source,
            target_audience=target_audience,
            constraints=constraints,
            topic=self._infer_topic(semantic_text),
            raw_input=normalized,
            existing_content=user_input.existing_content if user_input else None,
            optimization_goal=user_input.optimization_goal if user_input else self._infer_optimization_goal(f"{normalized} {semantic_text}"),
        )

    def _extract_structured_field(self, text: str, label: str) -> Optional[str]:
        marker = re.search(rf"{re.escape(label)}\s*[：:]", text)
        if marker is None:
            return None

        start = marker.end()
        next_starts: List[int] = []
        for candidate_label in self._structured_labels:
            if candidate_label == label:
                continue
            next_marker = re.search(rf"(?:^|\s){re.escape(candidate_label)}\s*[：:]", text[start:], re.MULTILINE)
            if next_marker is not None:
                next_starts.append(start + next_marker.start())

        end = min(next_starts) if next_starts else len(text)
        value = text[start:end].strip(" \t\r\n，。")
        return value or None

    def _infer_platform(self, text: str) -> PlatformName:
        if "小红书" in text or "笔记" in text:
            return PlatformName.xiaohongshu
        return PlatformName.xiaohongshu

    def _resolve_profile(self, text: str, user_input: Optional[UserInput]) -> tuple:
        if user_input and user_input.user_profile != UserProfileType.auto:
            return user_input.user_profile, "user_specified", self._audience_for_profile(user_input.user_profile)

        inferred_profile = self._infer_user_profile(text)
        return inferred_profile, "system_inferred", self._infer_target_audience(text, inferred_profile)

    def _infer_user_profile(self, text: str) -> UserProfileType:
        compact_text = text.replace(" ", "")
        if any(keyword in compact_text for keyword in ["AI副业", "AI做副业"]):
            return UserProfileType.benefit_oriented
        if any(keyword in text for keyword in ["新手", "小白", "刚开始", "零基础"]):
            return UserProfileType.benefit_oriented
        if any(keyword in text for keyword in ["职场", "上班族", "副业", "下班"]):
            return UserProfileType.rational
        if any(keyword in text for keyword in ["涨粉", "爆款", "跟风", "热点"]):
            return UserProfileType.trend_following
        if any(keyword in text for keyword in ["焦虑", "共鸣", "情绪"]):
            return UserProfileType.emotional
        return UserProfileType.rational

    def _infer_target_audience(self, text: str, profile: UserProfileType) -> str:
        explicit_audience = self._extract_target_audience(text)
        if explicit_audience:
            return explicit_audience

        compact_text = text.replace(" ", "")
        if any(keyword in compact_text for keyword in ["AI副业", "AI做副业"]):
            return "AI 副业新手"
        if any(keyword in text for keyword in ["副业新手", "小白", "零基础", "新手"]):
            return "AI 副业新手"
        if any(keyword in text for keyword in ["职场", "上班族", "下班"]):
            return "职场人"
        if any(keyword in text for keyword in ["内容创作者", "博主", "涨粉", "小红书运营"]):
            return "低经验内容创作者"
        return self._audience_for_profile(profile)

    def _extract_target_audience(self, text: str) -> Optional[str]:
        patterns = [
            r"(?:目标用户|目标人群|目标受众|用户画像|面向|适合|给)(?:是|为|：|:)?\s*([^，。；;\n]+)",
        ]
        stop_words = ["希望", "要求", "不要", "避免", "提高", "输出", "执行模式", "约束"]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match is None:
                continue
            audience = match.group(1).strip(" 的，。；;：:")
            for stop_word in stop_words:
                if stop_word in audience:
                    audience = audience.split(stop_word, 1)[0].strip(" 的，。；;：:")
            if 1 < len(audience) <= 20:
                return audience
        return None

    def _audience_for_profile(self, profile: UserProfileType) -> str:
        mapping = {
            UserProfileType.emotional: "情绪驱动型用户",
            UserProfileType.rational: "理性分析型用户",
            UserProfileType.benefit_oriented: "利益导向型用户",
            UserProfileType.trend_following: "跟风型用户",
            UserProfileType.auto: "系统推断用户",
        }
        return mapping[profile]

    def _infer_goal(self, text: str) -> str:
        for prefix in ["帮我", "请帮我", "我想"]:
            if text.startswith(prefix):
                return text[len(prefix) :].strip(" ，。")
        return text

    def _infer_topic(self, text: str) -> str:
        topic_keywords = [
            "健身减脂",
            "减脂",
            "健身",
            "AI副业",
            "AI 副业",
            "小红书涨粉",
            "涨粉",
            "B2B SaaS 获客",
            "获客",
        ]
        for keyword in topic_keywords:
            if keyword in text:
                return keyword.replace(" ", "")
        extracted_topic = self._extract_topic_from_free_text(text)
        if extracted_topic:
            return extracted_topic
        return self._infer_goal(text)[:40]

    def _extract_topic_from_free_text(self, text: str) -> Optional[str]:
        patterns = [
            r"(?:主题是|主题为|关于|围绕)\s*([^，。；;\n]+)",
            r"(?:卖|推广|推荐|介绍)\s*([^，。；;\n]+)",
            r"(?:写一篇|生成一篇|优化一篇|做一篇)\s*(?:关于)?\s*([^，。；;\n]+?)(?:小红书|笔记|内容|文案|文章|脚本|$)",
        ]
        noise_words = ["帮我", "请帮我", "我想", "一篇", "关于", "的"]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match is None:
                continue
            topic = match.group(1).strip(" ，。；;：:")
            for word in noise_words:
                topic = topic.replace(word, "")
            topic = topic.strip(" 的，。；;：:")
            if 1 < len(topic) <= 30:
                return topic
        return None

    def _infer_content_type(self, text: str) -> str:
        if "标题" in text:
            return "标题"
        if "开头" in text:
            return "开头"
        if "脚本" in text:
            return "脚本"
        if "正文" in text or len(text) > 120:
            return "正文"
        return "图文笔记"

    def _infer_constraints(self, text: str) -> List[str]:
        constraints: List[str] = []
        if "不要太标题党" in text or "避免标题党" in text:
            constraints.append("避免标题党")
        if "不要夸大" in text or "避免夸大" in text:
            constraints.append("避免夸大承诺")
        if "低风险" in text:
            constraints.append("保持低风险表达")
        if any(keyword in text for keyword in ["口语化", "像朋友聊天", "自然一点"]):
            constraints.append("口语化表达")
        if any(keyword in text for keyword in ["专业", "理性", "数据", "逻辑"]):
            constraints.append("保持专业可信")
        if any(keyword in text for keyword in ["不要营销感", "避免营销感", "别太像广告", "弱营销"]):
            constraints.append("降低营销感")
        if any(keyword in text for keyword in ["提高收藏", "收藏"]):
            constraints.append("增强收藏价值")
        if any(keyword in text for keyword in ["提高评论", "评论区", "互动"]):
            constraints.append("增强互动引导")
        if any(keyword in text for keyword in ["不要焦虑", "避免焦虑", "不制造焦虑", "避免身材焦虑"]):
            constraints.append("避免制造焦虑")
        constraints.extend(self._extract_explicit_requirement_clauses(text))
        return self._dedupe(constraints)

    def _resolve_constraints(self, raw_input: str, semantic_text: str, user_input: Optional[UserInput]) -> List[str]:
        inferred_constraints = self._infer_constraints(f"{raw_input} {semantic_text}")
        if user_input is None:
            return inferred_constraints
        return self._dedupe([*user_input.constraints, *inferred_constraints])

    def _extract_explicit_requirement_clauses(self, text: str) -> List[str]:
        clauses: List[str] = []
        for segment in re.split(r"[。；;\n]", text):
            for part in re.split(r"[，,、]", segment):
                clause = part.strip(" ，。；;")
                if not any(
                    clause.startswith(prefix)
                    for prefix in ["要求", "希望", "需要", "必须", "注意", "不要", "避免", "不能", "禁止"]
                ):
                    continue
                if 2 < len(clause) <= 36:
                    clauses.append(clause)
        return clauses

    def _dedupe(self, values: List[str]) -> List[str]:
        deduped: List[str] = []
        for value in values:
            normalized = value.strip()
            if normalized and normalized not in deduped:
                deduped.append(normalized)
        return deduped

    def _infer_optimization_goal(self, text: str) -> Optional[str]:
        if "提高点击" in text or "点击率" in text:
            return "提高点击率"
        if "提高收藏" in text or "收藏" in text:
            return "提高收藏率"
        if "提高评论" in text or "互动" in text:
            return "提高互动率"
        if "转化" in text or "种草" in text:
            return "提高转化与种草效果"
        if "涨粉" in text:
            return "提高关注转化"
        if "优化" in text:
            return "优化内容表现"
        return None
