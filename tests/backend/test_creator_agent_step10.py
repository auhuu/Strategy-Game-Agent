from os import environ

from backend.app.agents import CreatorAgent
from backend.app.schemas import CreatorAgentOutput
from backend.app.services.optimization_detector import OptimizationDetector
from backend.app.services.platform_template_loader import PlatformTemplateLoader
from backend.app.services.task_parser import TaskParser


def build_outputs():
    previous_mock_enabled = environ.get("LLM_MOCK_ENABLED")
    environ["LLM_MOCK_ENABLED"] = "true"
    raw_input = "帮我优化一篇关于 AI 副业的小红书内容，提高点击率但不要太标题党"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)
    try:
        return CreatorAgent().generate(parsed, optimization)
    finally:
        if previous_mock_enabled is None:
            environ.pop("LLM_MOCK_ENABLED", None)
        else:
            environ["LLM_MOCK_ENABLED"] = previous_mock_enabled


def test_creator_agent_generates_at_least_three_distinct_versions() -> None:
    outputs = build_outputs()
    version_ids = {output.candidate.version_id for output in outputs}
    titles = {output.candidate.title for output in outputs}

    assert len(outputs) >= 3
    assert len(version_ids) == len(outputs)
    assert len(titles) == len(outputs)


def test_each_version_contains_complete_content_and_strategy_tags() -> None:
    for output in build_outputs():
        candidate = output.candidate

        assert candidate.title
        assert candidate.body
        assert candidate.strategy_tags
        assert candidate.revision_reason


def test_each_version_contains_xiaohongshu_required_fields() -> None:
    for output in build_outputs():
        candidate = output.candidate

        assert candidate.topic_tags
        assert candidate.cover_suggestion
        assert candidate.risk_warning
        assert candidate.publishing_suggestion


def test_generated_content_avoids_high_risk_promises() -> None:
    loader = PlatformTemplateLoader()

    for output in build_outputs():
        candidate = output.candidate
        text = " ".join([candidate.title, candidate.body, candidate.risk_warning])
        high_risk_matches = [match for match in loader.detect_risk("xiaohongshu", text) if match.level.value == "high"]

        assert high_risk_matches == []


def test_creator_outputs_pass_structured_schema_validation() -> None:
    for output in build_outputs():
        validated = CreatorAgentOutput.model_validate(output.model_dump())

        assert validated.candidate.version_id == output.candidate.version_id


def test_mock_and_future_llm_payloads_share_same_schema_validation() -> None:
    agent = CreatorAgent()
    payloads = [output.model_dump() for output in build_outputs()]
    validated = agent.validate_structured_outputs(payloads)

    assert len(validated) == 3
    assert all(isinstance(output, CreatorAgentOutput) for output in validated)


def test_creator_agent_uses_mock_when_llm_is_not_enabled(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    outputs = build_outputs()

    assert len(outputs) == 3
    assert {output.candidate.version_id for output in outputs} == {"version-a", "version-b", "version-c"}


def test_creator_agent_can_use_llm_client_with_schema_validation(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")
    raw_input = "帮我优化健身减脂小红书内容，目标用户是上班族，希望提高收藏"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)
    mock_payloads = [output.model_dump() for output in CreatorAgent().generate(parsed, optimization)]

    for index, payload in enumerate(mock_payloads):
        payload["candidate"]["title"] = f"上班族减脂内容测试标题 {index + 1}"
        payload["candidate"]["body"] = f"这是第 {index + 1} 个由测试 LLM 返回的减脂内容版本。"

    class FakeLLMClient:
        def complete_json(self, system_prompt: str, user_prompt: str):
            assert "Creator Agent Prompt" in system_prompt
            assert "健身减脂" in user_prompt
            return mock_payloads

    monkeypatch.setenv("LLM_MOCK_ENABLED", "false")
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    outputs = CreatorAgent(llm_client=FakeLLMClient()).generate(parsed, optimization)

    assert len(outputs) == 3
    assert outputs[0].candidate.title == "上班族减脂内容测试标题 1"
    assert all(isinstance(output, CreatorAgentOutput) for output in outputs)


def test_creator_agent_repairs_incomplete_llm_candidate_payload(monkeypatch) -> None:
    raw_input = "帮我优化健身减脂小红书内容，目标用户是上班族，希望提高收藏"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)

    class IncompleteLLMClient:
        def complete_json(self, system_prompt: str, user_prompt: str):
            return [
                {
                    "candidate": {
                        "version_id": "version-a",
                        "title": "上班族减脂先别急着上强度",
                        "body": "先记录饮食、步数和训练完成度。",
                    }
                },
                {
                    "candidate": {
                        "version_id": "version-b",
                        "title": "我会怎么劝朋友健康减脂",
                        "body": "先降低难度，再持续复盘。",
                    }
                },
                {
                    "candidate": {
                        "version_id": "version-c",
                        "title": "减脂内容想提高收藏，先拆四步",
                        "body": "场景、动作、标准、互动。",
                    }
                },
            ]

    monkeypatch.setenv("LLM_MOCK_ENABLED", "false")
    monkeypatch.setenv("LLM_PROVIDER", "deepseek")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "deepseek-key")

    outputs = CreatorAgent(llm_client=IncompleteLLMClient()).generate(parsed, optimization)

    assert len(outputs) == 3
    assert all(output.candidate.topic_tags for output in outputs)
    assert all(output.candidate.revision_reason for output in outputs)
    assert all(output.click_attractiveness_score <= 100 for output in outputs)


def test_creator_agent_llm_switch_uses_provider_specific_keys(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MOCK_ENABLED", "false")
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    assert CreatorAgent()._should_use_llm() is False

    monkeypatch.setenv("OPENROUTER_API_KEY", "openrouter-key")
    assert CreatorAgent()._should_use_llm() is True

    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    assert CreatorAgent()._should_use_llm() is False

    monkeypatch.setenv("GROQ_API_KEY", "groq-key")
    assert CreatorAgent()._should_use_llm() is True

    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    assert CreatorAgent()._should_use_llm() is True

    monkeypatch.setenv("LLM_PROVIDER", "deepseek")
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    assert CreatorAgent()._should_use_llm() is False

    monkeypatch.setenv("DEEPSEEK_API_KEY", "deepseek-key")
    assert CreatorAgent()._should_use_llm() is True


def test_mock_creator_avoids_fixed_suffix_and_raw_structured_labels(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")
    raw_input = "平台：小红书 内容目标：帮我优化一篇健身减脂小红书内容，目标用户是上班族，希望提高收藏 用户画像：auto 执行模式：默认单轮"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)

    outputs = CreatorAgent().generate(parsed, optimization)
    titles = [output.candidate.title for output in outputs]
    combined_text = "\n".join([output.candidate.title + "\n" + output.candidate.body for output in outputs])

    assert all("适不适合你？用这份清单先自查" not in title for title in titles)
    assert all("平台：" not in title and "内容目标：" not in title for title in titles)
    assert len(set(titles)) == 3
    assert "健身减脂" in combined_text
    assert "上班族" in combined_text


def test_mock_creator_respects_free_form_requirements(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MOCK_ENABLED", "true")
    raw_input = "写一篇小红书推广儿童护眼灯，目标用户是宝妈，要求口语化，不要营销感，必须提到护眼认证，提高评论互动"
    parsed = TaskParser().parse(raw_input)
    optimization = OptimizationDetector().detect(raw_input, parsed_task=parsed)

    outputs = CreatorAgent().generate(parsed, optimization)
    combined_text = "\n".join(
        [
            output.candidate.title
            + "\n"
            + output.candidate.body
            + "\n"
            + output.candidate.revision_reason
            + "\n"
            + "、".join(output.candidate.strategy_tags)
            for output in outputs
        ]
    )

    assert "儿童护眼灯" in combined_text
    assert "宝妈" in combined_text
    assert "口语化" in combined_text
    assert "降低营销感" in combined_text or "弱营销表达" in combined_text
    assert "护眼认证" in combined_text
