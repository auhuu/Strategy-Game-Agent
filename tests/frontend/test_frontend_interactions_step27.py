from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHAT_COMPONENT = ROOT / "src" / "components" / "chat-input-page.tsx"
RESULT_COMPONENT = ROOT / "src" / "components" / "task-result-page.tsx"
HISTORY_COMPONENT = ROOT / "src" / "components" / "history-tasks-page.tsx"
MOCK_RESULT = ROOT / "src" / "lib" / "mock-run-result.ts"
API_CLIENT = ROOT / "src" / "lib" / "api-client.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_user_can_submit_from_home_and_enter_result_page_with_structured_payload() -> None:
    text = read(CHAT_COMPONENT)

    assert "function handleSubmit" in text
    assert "event.preventDefault()" in text
    assert "contentGoal.trim()" in text
    assert 'platform: "xiaohongshu"' in text
    assert "existingContent: existingContent.trim()" in text
    assert "userProfile" in text
    assert "constraints" in text
    assert "mode" in text
    assert 'window.localStorage.setItem("latest_chat_submission", JSON.stringify(payload))' in text
    assert "createTask(payload)" in text
    assert "router.push(`/runs/${result.taskId}`)" in text


def test_result_page_uses_simulated_backend_data_and_local_submission_state() -> None:
    result_text = read(RESULT_COMPONENT)
    mock_text = read(MOCK_RESULT)
    api_text = read(API_CLIENT)

    assert 'window.localStorage.getItem("latest_chat_submission")' in result_text
    assert "JSON.parse(rawSubmission)" in result_text
    assert "fetchTaskResult(taskId)" in result_text
    assert "buildMockRunResult(taskId, storedSubmission)" in result_text
    assert "GET" in api_text
    assert "`${API_BASE_URL}/tasks/${taskId}`" in api_text
    assert "StoredSubmission" in mock_text
    assert "buildMockRunResult" in mock_text
    assert "contentGoal =" in mock_text
    assert "userProfileLabel" in mock_text
    assert "constraints" in mock_text


def test_result_page_displays_candidates_scores_risk_reason_and_all_fixed_output_fields() -> None:
    result_text = read(RESULT_COMPONENT)
    mock_text = read(MOCK_RESULT)

    for label in ["最终推荐版本", "备选版本对比", "Agent 评分", "综合分", "风险提示", "发布建议"]:
        assert label in result_text

    for field in [
        "versionId",
        "recommendationReason",
        "riskLevel",
        "scores",
        "title",
        "body",
        "topicTags",
        "coverSuggestion",
        "strategyTags",
        "revisionReason",
        "riskWarning",
        "publishingSuggestion",
    ]:
        assert field in mock_text

    assert "result.candidates.map" in result_text
    assert "candidate.strategyTags.map" in result_text
    assert "risk-badge" in result_text


def test_history_page_reads_latest_submission_and_links_each_task_to_detail_page() -> None:
    history_text = read(HISTORY_COMPONENT)
    mock_text = read(MOCK_RESULT)
    api_text = read(API_CLIENT)

    assert 'window.localStorage.getItem("latest_chat_submission")' in history_text
    assert "fetchHistoryTasks()" in history_text
    assert "getMockHistoryTasks(storedSubmission)" in history_text
    assert "tasks.map" in history_text
    assert "href={task.href}" in history_text
    assert "查看详情" in history_text
    assert "fetchHistoryTasks" in api_text
    assert 'href: "/runs/local-preview"' in mock_text
    assert 'href: "/runs/sample-ai-side-business"' in mock_text
    assert 'href: "/runs/sample-title-risk-check"' in mock_text
    assert 'href: "/runs/sample-deep-mode-run"' in mock_text


def test_deep_mode_running_and_completed_states_are_rendered_from_mock_contract() -> None:
    result_text = read(RESULT_COMPONENT)
    mock_text = read(MOCK_RESULT)

    assert 'mode?: "single_round" | "deep"' in mock_text
    assert 'executionStatus: "completed"' in mock_text
    assert 'executionStatus: "completed" | "running"' in mock_text
    assert 'executionStatusLabel: "已完成" | "进行中"' in mock_text
    assert 'status: "completed" | "running" | "pending"' in mock_text
    assert 'statusLabel: "已完成" | "进行中" | "等待中"' in mock_text
    assert "DeepModeStatus" in result_text
    assert "progress.executionStatus" in result_text
    assert "progress.executionStatusLabel" in result_text
    assert "progress.rounds.map" in result_text
    assert "progress.strategyPath.map" in result_text
