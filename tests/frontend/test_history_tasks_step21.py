from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HISTORY_ROUTE = ROOT / "src" / "app" / "history" / "page.tsx"
HISTORY_COMPONENT = ROOT / "src" / "components" / "history-tasks-page.tsx"
MOCK_RESULT = ROOT / "src" / "lib" / "mock-run-result.ts"
CHAT_COMPONENT = ROOT / "src" / "components" / "chat-input-page.tsx"
RESULT_COMPONENT = ROOT / "src" / "components" / "task-result-page.tsx"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_history_route_is_wired_to_history_page_component() -> None:
    assert HISTORY_ROUTE.exists()
    assert HISTORY_COMPONENT.exists()

    route_text = read(HISTORY_ROUTE)

    assert "HistoryTasksPage" in route_text
    assert "<HistoryTasksPage />" in route_text


def test_history_page_lists_required_task_summary_columns() -> None:
    component_text = read(HISTORY_COMPONENT)

    required_labels = ["任务主题", "平台", "状态", "创建时间", "最终推荐分", "详情"]

    for label in required_labels:
        assert label in component_text

    assert "历史任务列表" in component_text
    assert "tasks.map" in component_text


def test_history_mock_contains_multiple_tasks_with_status_and_scores() -> None:
    mock_text = read(MOCK_RESULT)

    assert "HistoryTaskSummary" in mock_text
    assert "getMockHistoryTasks" in mock_text
    assert 'taskId: "local-preview"' in mock_text
    assert 'taskId: "sample-ai-side-business"' in mock_text
    assert 'taskId: "sample-title-risk-check"' in mock_text
    assert "statusLabel" in mock_text
    assert "createdAt" in mock_text
    assert "finalScore" in mock_text
    assert '"小红书"' in mock_text


def test_history_tasks_link_to_correct_detail_pages() -> None:
    component_text = read(HISTORY_COMPONENT)
    mock_text = read(MOCK_RESULT)

    assert "href={task.href}" in component_text
    assert "查看详情" in component_text
    assert 'href: "/runs/local-preview"' in mock_text
    assert 'href: "/runs/sample-ai-side-business"' in mock_text
    assert 'href: "/runs/sample-title-risk-check"' in mock_text


def test_existing_mvp_pages_link_to_history_page() -> None:
    chat_text = read(CHAT_COMPONENT)
    result_text = read(RESULT_COMPONENT)

    assert 'href="/history"' in chat_text
    assert 'href="/history"' in result_text
