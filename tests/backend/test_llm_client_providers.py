from backend.app.agents.creator_agent import CreatorAgent
from backend.app.core.env_loader import load_env_file
from backend.app.services.llm_client import LLMClient, normalize_llm_items


def test_openai_compatible_provider_uses_chat_completions_shape() -> None:
    client = LLMClient(provider="openrouter", api_key="key", model="free-model")
    captured = {}

    def fake_post_json(url, payload, headers):
        captured["url"] = url
        captured["payload"] = payload
        captured["headers"] = headers
        return {
            "choices": [
                {
                    "message": {
                        "content": '{"items": [{"candidate": {"version_id": "version-a"}}]}'
                    }
                }
            ]
        }

    client._post_json = fake_post_json

    result = client.complete_json("system", "user")

    assert captured["url"] == "https://openrouter.ai/api/v1/chat/completions"
    assert captured["payload"]["model"] == "free-model"
    assert captured["headers"]["Authorization"] == "Bearer key"
    assert normalize_llm_items(result)[0]["candidate"]["version_id"] == "version-a"


def test_deepseek_provider_uses_openai_compatible_shape(monkeypatch) -> None:
    monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    client = LLMClient(provider="deepseek", api_key="deepseek-key", model="deepseek-chat")
    captured = {}

    def fake_post_json(url, payload, headers):
        captured["url"] = url
        captured["payload"] = payload
        captured["headers"] = headers
        return {
            "choices": [
                {
                    "message": {
                        "content": '[{"candidate": {"version_id": "version-a"}}]'
                    }
                }
            ]
        }

    client._post_json = fake_post_json

    result = client.complete_json("system", "user")

    assert captured["url"] == "https://api.deepseek.com/chat/completions"
    assert captured["payload"]["model"] == "deepseek-chat"
    assert captured["headers"]["Authorization"] == "Bearer deepseek-key"
    assert normalize_llm_items(result)[0]["candidate"]["version_id"] == "version-a"


def test_creator_agent_can_enable_deepseek_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("LLM_MOCK_ENABLED", "false")
    monkeypatch.setenv("LLM_PROVIDER", "deepseek")
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    assert CreatorAgent()._should_use_llm() is False

    monkeypatch.setenv("DEEPSEEK_API_KEY", "deepseek-key")

    assert CreatorAgent()._should_use_llm() is True


def test_env_loader_reads_dotenv_without_overriding_existing_values(tmp_path, monkeypatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "LLM_PROVIDER=deepseek\nDEEPSEEK_API_KEY=from-file\nDEEPSEEK_MODEL=deepseek-chat\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "from-shell")

    load_env_file(env_file)

    assert LLMClient().provider == "deepseek"
    assert LLMClient().model == "deepseek-chat"
    assert LLMClient(provider="deepseek").api_key == "from-shell"


def test_normalize_llm_items_accepts_common_candidate_field_aliases() -> None:
    payload = [
        {
            "candidate": {
                "version_id": "version-b",
                "revision_revision_reason": "用清单式干货降低营销感",
                "risk_tips": "避免夸大承诺",
                "publish_suggestion": "晚间发布",
            }
        }
    ]

    item = normalize_llm_items(payload)[0]

    assert item["candidate"]["revision_reason"] == "用清单式干货降低营销感"
    assert item["candidate"]["risk_warning"] == "避免夸大承诺"
    assert item["candidate"]["publishing_suggestion"] == "晚间发布"
    assert "revision_revision_reason" not in item["candidate"]
    assert "strategy_suggestion" not in normalize_llm_items(
        [
            {
                "candidate": {
                    "version_id": "version-c",
                    "title": "标题",
                    "body": "正文",
                    "strategy_suggestion": "模型额外返回的字段",
                }
            }
        ]
    )[0]["candidate"]


def test_gemini_provider_uses_generate_content_shape() -> None:
    client = LLMClient(provider="gemini", api_key="key", model="gemini-test")
    captured = {}

    def fake_post_json(url, payload, headers):
        captured["url"] = url
        captured["payload"] = payload
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"text": '{"creator_outputs": [{"candidate": {"version_id": "version-b"}}]}'}
                        ]
                    }
                }
            ]
        }

    client._post_json = fake_post_json

    result = client.complete_json("system", "user")

    assert "generativelanguage.googleapis.com" in captured["url"]
    assert "gemini-test:generateContent" in captured["url"]
    assert "system" in captured["payload"]["contents"][0]["parts"][0]["text"]
    assert normalize_llm_items(result)[0]["candidate"]["version_id"] == "version-b"


def test_ollama_provider_uses_local_generate_shape() -> None:
    client = LLMClient(provider="ollama", model="qwen-test")
    captured = {}

    def fake_post_json(url, payload, headers):
        captured["url"] = url
        captured["payload"] = payload
        return {
            "response": '[{"candidate": {"version_id": "version-c"}}]'
        }

    client._post_json = fake_post_json

    result = client.complete_json("system", "user")

    assert captured["url"] == "http://localhost:11434/api/generate"
    assert captured["payload"]["model"] == "qwen-test"
    assert captured["payload"]["format"] == "json"
    assert normalize_llm_items(result)[0]["candidate"]["version_id"] == "version-c"
