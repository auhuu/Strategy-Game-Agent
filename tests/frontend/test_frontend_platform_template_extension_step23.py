from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHAT_COMPONENT = ROOT / "src" / "components" / "chat-input-page.tsx"
RESULT_ROUTE = ROOT / "src" / "app" / "runs" / "[id]" / "page.tsx"
HISTORY_ROUTE = ROOT / "src" / "app" / "history" / "page.tsx"
SRC = ROOT / "src"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_mvp_pages_exist_without_platform_template_management_page() -> None:
    assert CHAT_COMPONENT.exists()
    assert RESULT_ROUTE.exists()
    assert HISTORY_ROUTE.exists()

    route_paths = {path.as_posix() for path in SRC.rglob("*.tsx")}

    assert not any("platform-template" in path for path in route_paths)
    assert not any("platforms" in path and "templates" in path for path in route_paths)


def test_chat_result_and_history_do_not_depend_on_template_management_entry() -> None:
    checked_files = [
        CHAT_COMPONENT,
        ROOT / "src" / "components" / "task-result-page.tsx",
        ROOT / "src" / "components" / "history-tasks-page.tsx",
    ]
    combined_text = "\n".join(read(path) for path in checked_files)

    assert "平台模板管理" not in combined_text
    assert "settings/platforms" not in combined_text
    assert "template-management" not in combined_text
    assert "Chat 输入" in combined_text
    assert "任务结果" in combined_text
    assert "历史任务" in combined_text
