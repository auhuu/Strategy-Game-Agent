import json
from os import getenv
from pathlib import Path
from typing import Dict, List, Optional

from backend.app.schemas.optimization import OptimizationDetectionResult
from backend.app.schemas.parser import ParsedTask
from backend.app.schemas.results import CreatorAgentOutput
from backend.app.schemas.content import XiaohongshuContentCandidate
from backend.app.core.env_loader import load_env_file
from backend.app.services.llm_client import LLMClient, normalize_llm_items


load_env_file()


class CreatorAgent:
    def __init__(self, llm_client: Optional[LLMClient] = None) -> None:
        self.llm_client = llm_client or LLMClient()

    def generate(
        self,
        task: ParsedTask,
        optimization: Optional[OptimizationDetectionResult] = None,
    ) -> List[CreatorAgentOutput]:
        if self._should_use_llm():
            return self._generate_with_llm(task, optimization)
        return self._generate_mock(task)

    def _generate_mock(self, task: ParsedTask) -> List[CreatorAgentOutput]:
        versions = [
            self._practical_version(task, "version-a"),
            self._story_version(task, "version-b"),
            self._checklist_version(task, "version-c"),
        ]
        return [CreatorAgentOutput.model_validate(version) for version in versions]

    def validate_structured_outputs(self, payloads: List[Dict]) -> List[CreatorAgentOutput]:
        return [CreatorAgentOutput.model_validate(payload) for payload in payloads]

    def _generate_with_llm(
        self,
        task: ParsedTask,
        optimization: Optional[OptimizationDetectionResult],
    ) -> List[CreatorAgentOutput]:
        payload = self.llm_client.complete_json(
            system_prompt=self._system_prompt(),
            user_prompt=self._user_prompt(task, optimization),
        )
        outputs = self.validate_structured_outputs(self._repair_llm_payloads(task, normalize_llm_items(payload)))
        if len(outputs) < 3:
            raise RuntimeError("Creator Agent LLM output must contain at least three candidates.")
        return outputs

    def _repair_llm_payloads(self, task: ParsedTask, payloads: List[Dict]) -> List[Dict]:
        return [self._repair_llm_payload(task, payload) for payload in payloads]

    def _repair_llm_payload(self, task: ParsedTask, payload: Dict) -> Dict:
        repaired = dict(payload)
        candidate = dict(repaired.get("candidate") or {})
        topic = self._safe_topic(task)

        candidate.setdefault("version_id", f"version-{len(candidate) + 1}")
        candidate.setdefault("topic_tags", [topic, "小红书"])
        candidate.setdefault("cover_suggestion", f"封面突出“{topic}”和目标人群痛点，避免夸张承诺。")
        candidate.setdefault("strategy_tags", ["用户价值", "低风险表达"])
        candidate.setdefault("revision_reason", repaired.get("strategy_rationale", "根据用户目标生成完整内容版本。"))
        candidate.setdefault("risk_warning", "避免夸大承诺、绝对化表达和过强营销感。")
        candidate.setdefault("publishing_suggestion", "根据目标用户活跃时间发布，并在结尾设置低压力互动问题。")

        repaired["candidate"] = candidate
        repaired.setdefault("click_attractiveness_score", 75)
        repaired.setdefault("conversion_potential_score", 70)
        repaired.setdefault("spread_potential_score", 72)
        repaired.setdefault("strategy_rationale", "LLM 生成后由系统补齐缺失结构化字段。")
        return repaired

    def _should_use_llm(self) -> bool:
        mock_enabled = getenv("LLM_MOCK_ENABLED", "true").strip().lower()
        if mock_enabled not in {"false", "0", "no"}:
            return False
        provider = getenv("LLM_PROVIDER", "openai").strip().lower()
        if provider == "ollama":
            return True
        key_names = {
            "openai": "OPENAI_API_KEY",
            "openrouter": "OPENROUTER_API_KEY",
            "groq": "GROQ_API_KEY",
            "deepseek": "DEEPSEEK_API_KEY",
            "gemini": "GEMINI_API_KEY",
        }
        key_name = key_names.get(provider, "OPENAI_API_KEY")
        return bool(getenv(key_name, "").strip())

    def _system_prompt(self) -> str:
        prompt_path = Path(__file__).resolve().parents[1] / "prompts" / "creator_agent.md"
        return prompt_path.read_text(encoding="utf-8")

    def _user_prompt(
        self,
        task: ParsedTask,
        optimization: Optional[OptimizationDetectionResult],
    ) -> str:
        optimization_payload = optimization.model_dump(mode="json") if optimization is not None else {}
        return (
            "请基于以下任务生成 3 个差异化小红书候选内容版本。\n"
            "只返回 JSON，不要 Markdown，不要解释。\n"
            "JSON 必须是 CreatorAgentOutput 对象数组，数组长度为 3。\n"
            "version_id 必须分别为 version-a、version-b、version-c。\n"
            "每个对象必须包含 candidate、click_attractiveness_score、conversion_potential_score、"
            "spread_potential_score、strategy_rationale。\n"
            "candidate 必须包含 version_id、title、body、topic_tags、cover_suggestion、strategy_tags、"
            "revision_reason、risk_warning、publishing_suggestion。\n"
            "所有分数字段必须是 0 到 100 的整数。\n"
            "标题和正文必须针对用户输入变化，禁止复用固定模板句式，例如“适不适合你？用这份清单先自查”。\n\n"
            f"任务解析：{json.dumps(task.model_dump(mode='json'), ensure_ascii=False)}\n"
            f"优化对象：{json.dumps(optimization_payload, ensure_ascii=False)}"
        )

    def _practical_version(self, task: ParsedTask, version_id: str) -> Dict:
        context = self._content_context(task)
        requirement_line = self._requirement_line(task)
        candidate = XiaohongshuContentCandidate(
            version_id=version_id,
            title=self._title_for_practical(task, context),
            body=(
                f"{context['opening']}\n"
                f"第一，先做一个最小动作：{context['first_action']}。\n"
                f"第二，确认你能稳定记录的反馈指标：{context['metric']}。\n"
                f"第三，用一周时间试运行，再根据结果调整节奏：{context['adjustment']}。\n"
                f"{requirement_line}"
                "这类内容适合先建立判断框架，再逐步补充真实案例。"
            ),
            topic_tags=[context["topic"], *context["tags"]],
            cover_suggestion=context["cover_suggestion"],
            strategy_tags=["实用判断", "低风险表达", *context["strategy_tags"]],
            revision_reason=f"用具体判断框架替代强刺激表达，并优先遵守用户要求：{self._requirements_text(task)}",
            risk_warning=context["risk_warning"],
            publishing_suggestion=context["publishing_suggestion"],
        )
        return self._creator_output(candidate, 78, 68, 72, "信息型版本强调可信和可执行。")

    def _story_version(self, task: ParsedTask, version_id: str) -> Dict:
        context = self._content_context(task)
        requirement_line = self._requirement_line(task)
        candidate = XiaohongshuContentCandidate(
            version_id=version_id,
            title=self._title_for_story(task, context),
            body=(
                f"如果朋友问我能不能做{context['topic']}，我不会直接给结论。\n"
                f"我会先问三个问题：{context['story_question']}。\n"
                "很多人卡住不是因为方向不够热，而是没有把目标拆成可验证的小步骤。\n"
                f"{requirement_line}"
                f"先完成一次{context['small_win']}，比空想更可靠。"
            ),
            topic_tags=[context["topic"], "个人成长", "经验复盘"],
            cover_suggestion="封面用朋友对话式标题，突出真实建议感。",
            strategy_tags=["故事切入", "共鸣表达", "可信建议", *context["strategy_tags"]],
            revision_reason=f"用朋友视角降低说教感，同时保留用户指定的表达边界：{self._requirements_text(task)}",
            risk_warning=context["risk_warning"],
            publishing_suggestion=context["publishing_suggestion"],
        )
        return self._creator_output(candidate, 82, 62, 78, "故事型版本增强共鸣和转发讨论。")

    def _checklist_version(self, task: ParsedTask, version_id: str) -> Dict:
        context = self._content_context(task)
        requirement_line = self._requirement_line(task)
        candidate = XiaohongshuContentCandidate(
            version_id=version_id,
            title=self._title_for_checklist(task, context),
            body=(
                f"想把{context['topic']}内容写得更符合{task.target_audience}的需求，可以按这个结构拆：\n"
                f"1. 先写清一个具体场景：{context['scene']}。\n"
                f"2. 给出一个可执行动作：{context['first_action']}。\n"
                f"3. 补充判断标准：{context['metric']}。\n"
                f"4. 结尾留下低压力互动：{context['interaction']}。\n"
                f"{requirement_line}"
                "这样既保留实用性，也能减少夸张承诺带来的平台风险。"
            ),
            topic_tags=[context["topic"], "内容方法", "收藏笔记"],
            cover_suggestion="封面做四步路径视觉，突出可执行和可收藏。",
            strategy_tags=["清单结构", "用户价值", *context["strategy_tags"]],
            revision_reason=f"清单化结构提升收藏价值，并把用户要求转成可检查的内容边界：{self._requirements_text(task)}",
            risk_warning=context["risk_warning"],
            publishing_suggestion=context["publishing_suggestion"],
        )
        return self._creator_output(candidate, 80, 66, 84, "清单型版本提升收藏和互动潜力。")

    def _content_context(self, task: ParsedTask) -> Dict[str, object]:
        topic = self._safe_topic(task)
        text = f"{topic} {task.content_goal} {task.raw_input}"
        generic = self._generic_context(task, topic)
        if any(keyword in text for keyword in ["健身", "减脂", "运动", "体脂", "塑形"]):
            return {
                **generic,
                "topic": topic,
                "tags": ["上班族减脂", "健康生活"],
                "opening": f"如果你是{task.target_audience}，想做{topic}，先把目标放低一点：不是马上变瘦，而是先让身体进入稳定节奏。",
                "first_action": "把午餐结构、通勤步数和两次力量训练记录下来",
                "metric": "精神状态、围度变化和一周完成次数",
                "adjustment": "先稳住饮食和作息，再增加训练强度",
                "story_question": "你最难坚持的是吃饭、运动，还是下班后的精力分配",
                "small_win": "不伤身体的一周记录",
                "scene": "上班族下班晚、久坐多、很难连续运动",
                "interaction": "让用户留言自己最容易失控的时间段",
                "risk_warning": "避免制造身材焦虑，不承诺快速瘦身或固定体重变化。",
            }
        if any(keyword in text for keyword in ["AI", "副业", "赚钱", "变现"]):
            return {
                **generic,
                "topic": topic,
                "tags": ["小红书运营", "内容策略"],
                "opening": f"如果你是{task.target_audience}，想尝试{topic}，先别把它当成立刻见效的项目，而是当成一次小范围能力验证。",
                "first_action": "整理一个可复用模板或一个真实案例",
                "metric": "输出频率、评论问题和可交付的小成果",
                "adjustment": "先验证需求，再决定是否投入更多时间",
                "story_question": "你想解决什么问题，有什么可复用经验，能多久复盘一次",
                "small_win": "笔记发布、反馈收集和复盘",
                "scene": "新手想尝试 AI 工具但不知道从哪里开始",
                "interaction": "让用户留言自己最想用 AI 解决的问题",
                "risk_warning": "避免承诺固定收益，强调时间、能力和适用条件。",
            }
        return {
            **generic,
            "topic": topic,
            "tags": ["小红书运营", "内容策略"],
            "opening": f"如果你想把{topic}讲给{task.target_audience}，先不要急着堆观点，先把一个真实问题说清楚。",
            "first_action": "先完成一个最小版本并记录反馈",
            "metric": "阅读反馈、收藏意愿和可持续执行难度",
            "adjustment": "保留有效表达，删掉空泛或过度承诺的部分",
            "story_question": "目标用户是谁，真正的问题是什么，下一步能不能验证",
            "small_win": "小范围发布和复盘",
            "scene": "用户有兴趣但缺少清晰行动路径",
            "interaction": "让用户留言当前最需要解决的具体问题",
            "risk_warning": "避免绝对化承诺，保留适用条件和个人差异。",
        }

    def _generic_context(self, task: ParsedTask, topic: str) -> Dict[str, object]:
        constraints = "、".join(task.constraints)
        strategy_tags: List[str] = []
        if "口语化" in constraints:
            strategy_tags.append("口语化表达")
        if "降低营销感" in constraints or "不要营销感" in constraints:
            strategy_tags.append("弱营销表达")
        if "增强收藏价值" in constraints or "收藏" in f"{task.content_goal} {task.raw_input}":
            strategy_tags.append("收藏导向")
        if not strategy_tags:
            strategy_tags.append("需求贴合")

        return {
            "topic": topic,
            "strategy_tags": strategy_tags,
            "cover_suggestion": f"封面突出“{topic}”和目标人群痛点，避免夸张结果承诺。",
            "publishing_suggestion": f"适合在{task.target_audience}更容易刷内容的午休或晚间发布，结尾用一个具体问题引导评论。",
        }

    def _requirements_text(self, task: ParsedTask) -> str:
        if task.constraints:
            return "、".join(task.constraints[:8])
        return "围绕用户输入生成，不额外添加夸张承诺"

    def _requirement_line(self, task: ParsedTask) -> str:
        if not task.constraints:
            return ""
        return f"这版会特别遵守：{self._requirements_text(task)}。\n"

    def _title_for_practical(self, task: ParsedTask, context: Dict[str, object]) -> str:
        if "口语化表达" in task.constraints:
            return f"{task.target_audience}想做{context['topic']}，先别急着上强度"
        if "降低营销感" in task.constraints:
            return f"{context['topic']}怎么写得有用，又不像广告"
        return f"{task.target_audience}做{context['topic']}，先从这 3 个低门槛动作开始"

    def _title_for_story(self, task: ParsedTask, context: Dict[str, object]) -> str:
        if "避免制造焦虑" in task.constraints:
            return f"不制造焦虑地聊聊{task.target_audience}怎么做{context['topic']}"
        return f"我会怎样帮{task.target_audience}重新开始{context['topic']}"

    def _title_for_checklist(self, task: ParsedTask, context: Dict[str, object]) -> str:
        if "增强收藏价值" in task.constraints:
            return f"{context['topic']}内容想提高收藏，可以这样拆成 4 步"
        return f"{context['topic']}内容先这样写，用户更容易看懂和行动"

    def _safe_topic(self, task: ParsedTask) -> str:
        topic = task.topic.strip() or task.content_goal.strip()
        for marker in ["平台：", "平台:", "内容目标：", "内容目标:"]:
            if marker in topic:
                topic = topic.split(marker, 1)[-1].strip()
        for stop_marker in ["用户画像：", "用户画像:", "执行模式：", "执行模式:", "约束：", "约束:"]:
            if stop_marker in topic:
                topic = topic.split(stop_marker, 1)[0].strip()
        return topic[:24].strip(" ，。") or "这类内容"

    def _creator_output(
        self,
        candidate: XiaohongshuContentCandidate,
        click_score: int,
        conversion_score: int,
        spread_score: int,
        rationale: str,
    ) -> Dict:
        return {
            "candidate": candidate.model_dump(),
            "click_attractiveness_score": click_score,
            "conversion_potential_score": conversion_score,
            "spread_potential_score": spread_score,
            "strategy_rationale": rationale,
        }
