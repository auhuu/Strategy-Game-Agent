from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHAT_COMPONENT = ROOT / "src" / "components" / "chat-input-page.tsx"
PAGE = ROOT / "src" / "app" / "page.tsx"
PACKAGE_JSON = ROOT / "package.json"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_nextjs_chat_page_is_wired_to_home_route() -> None:
    assert PACKAGE_JSON.exists()
    assert PAGE.exists()

    package_text = read(PACKAGE_JSON)
    page_text = read(PAGE)

    assert '"next"' in package_text
    assert "ChatInputPage" in page_text


def test_chat_input_supports_single_sentence_submission_and_required_validation() -> None:
    text = read(CHAT_COMPONENT)

    assert "contentGoal" in text
    assert "请输入内容目标" in text
    assert "至少写一句" in text
    assert "创建优化任务" in text


def test_chat_input_payload_includes_profile_constraints_and_deep_mode() -> None:
    text = read(CHAT_COMPONENT)

    assert 'platform: "xiaohongshu"' in text
    assert "userProfile" in text
    assert "constraints" in text
    assert 'mode: RunMode' in text
    assert 'value: "auto"' in text
    assert 'setMode("deep")' in text
    assert "window.localStorage.setItem" in text


def test_chat_input_defaults_to_xiaohongshu_and_has_no_platform_template_management_entry() -> None:
    text = read(CHAT_COMPONENT)

    assert "默认平台：小红书" in text
    assert "小红书内容策略优化" in text
    assert "平台模板管理" not in text
    assert "settings/platforms" not in text
