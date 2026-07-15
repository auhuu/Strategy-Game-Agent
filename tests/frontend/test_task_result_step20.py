from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RESULT_ROUTE = ROOT / "src" / "app" / "runs" / "[id]" / "page.tsx"
RESULT_COMPONENT = ROOT / "src" / "components" / "task-result-page.tsx"
MOCK_RESULT = ROOT / "src" / "lib" / "mock-run-result.ts"
CHAT_COMPONENT = ROOT / "src" / "components" / "chat-input-page.tsx"
API_CLIENT = ROOT / "src" / "lib" / "api-client.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_task_result_route_uses_task_id_for_refreshable_results() -> None:
    assert RESULT_ROUTE.exists()
    assert RESULT_COMPONENT.exists()

    route_text = read(RESULT_ROUTE)
    component_text = read(RESULT_COMPONENT)

    assert "params: { id: string }" in route_text
    assert "taskId={params.id}" in route_text
    assert "fetchTaskResult(taskId)" in component_text
    assert "buildMockRunResult(taskId" in component_text
    assert "latest_chat_submission" in component_text


def test_chat_submission_navigates_to_result_page() -> None:
    text = read(CHAT_COMPONENT)

    assert "createTask(payload)" in text
    assert "router.push(`/runs/${result.taskId}`)" in text
    assert "window.localStorage.setItem" in text
    assert "POST" in read(API_CLIENT)
    assert "`${API_BASE_URL}/tasks`" in read(API_CLIENT)


def test_result_page_contains_three_candidates_and_final_recommendation() -> None:
    mock_text = read(MOCK_RESULT)
    component_text = read(RESULT_COMPONENT)

    assert "finalRecommendation" in mock_text
    assert 'versionId: "version-a"' in mock_text
    assert 'versionId: "version-b"' in mock_text
    assert 'versionId: "version-c"' in mock_text
    assert "最终推荐版本" in component_text
    assert "备选版本对比" in component_text


def test_result_page_shows_creator_user_platform_scores_and_ranking() -> None:
    mock_text = read(MOCK_RESULT)
    component_text = read(RESULT_COMPONENT)

    assert "creator:" in mock_text
    assert "user:" in mock_text
    assert "platform:" in mock_text
    assert "overall:" in mock_text
    assert "rank:" in mock_text
    assert "Creator" in component_text
    assert "User" in component_text
    assert "Platform" in component_text
    assert "综合分" in component_text


def test_result_page_includes_all_xiaohongshu_output_fields() -> None:
    component_text = read(RESULT_COMPONENT)
    mock_text = read(MOCK_RESULT)

    required_labels = ["标题", "正文", "话题标签", "封面建议", "策略标签", "修改理由", "风险提示", "发布建议"]
    required_fields = [
        "title",
        "body",
        "topicTags",
        "coverSuggestion",
        "strategyTags",
        "revisionReason",
        "riskWarning",
        "publishingSuggestion",
    ]

    for label in required_labels:
        assert label in component_text

    for field in required_fields:
        assert field in mock_text


def test_result_page_marks_strategy_tags_risk_level_and_recommendation_reason() -> None:
    component_text = read(RESULT_COMPONENT)
    mock_text = read(MOCK_RESULT)

    assert "riskLevel" in mock_text
    assert "recommendationReason" in mock_text
    assert "低风险" in mock_text
    assert "中风险" in mock_text
    assert "strategyTags" in mock_text
    assert "risk-badge" in component_text
    assert "strategy-tag" in component_text
