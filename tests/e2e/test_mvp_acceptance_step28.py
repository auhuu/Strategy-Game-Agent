from pathlib import Path

from backend.app.agents import PlatformAgent
from backend.app.graphs import DeepModeWorkflow, SingleRoundWorkflow
from backend.app.schemas import (
    CreatorAgentOutput,
    RiskLevel,
    UserProfileType,
    UserSimulationResult,
    XiaohongshuContentCandidate,
)
from backend.app.services.scoring_engine import ScoringEngine


ROOT = Path(__file__).resolve().parents[2]
CHAT_PAGE = ROOT / "src" / "app" / "page.tsx"
RESULT_PAGE = ROOT / "src" / "app" / "runs" / "[id]" / "page.tsx"
HISTORY_PAGE = ROOT / "src" / "app" / "history" / "page.tsx"
CHAT_COMPONENT = ROOT / "src" / "components" / "chat-input-page.tsx"
RESULT_COMPONENT = ROOT / "src" / "components" / "task-result-page.tsx"
HISTORY_COMPONENT = ROOT / "src" / "components" / "history-tasks-page.tsx"
MOCK_RESULT = ROOT / "src" / "lib" / "mock-run-result.ts"
API_CLIENT = ROOT / "src" / "lib" / "api-client.ts"

STANDARD_SINGLE_ROUND_INPUT = (
    "平台：小红书\n"
    "内容目标：优化 AI 副业内容，提高点击和收藏，但不要标题党\n"
    "用户画像：职场新人，想用 AI 提升副业收入，但对夸大收益敏感\n"
    "约束：真实、实用、避免承诺具体收益\n"
    "执行模式：默认单轮"
)

STANDARD_DEEP_MODE_INPUT = (
    "平台：小红书\n"
    "内容目标：优化 AI 副业内容，提高点击和收藏，但不要标题党\n"
    "用户画像：职场新人，想用 AI 提升副业收入，但对夸大收益敏感\n"
    "约束：真实、实用、避免承诺具体收益\n"
    "执行模式：深度模式"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def candidate(version_id: str, title: str, body: str) -> XiaohongshuContentCandidate:
    return XiaohongshuContentCandidate(
        version_id=version_id,
        title=title,
        body=body,
        topic_tags=["AI副业", "小红书运营"],
        cover_suggestion="使用步骤编号和风险提醒做封面。",
        strategy_tags=["实用清单", "低风险表达"],
        revision_reason="用于端到端验收的候选版本。",
        risk_warning="避免承诺固定收益或保证结果。",
        publishing_suggestion="发布前复核标题承诺强度。",
    )


def creator_output(candidate_value: XiaohongshuContentCandidate, click_score: int) -> CreatorAgentOutput:
    return CreatorAgentOutput(
        candidate=candidate_value,
        click_attractiveness_score=click_score,
        conversion_potential_score=82,
        spread_potential_score=80,
        strategy_rationale="端到端验收样例。",
    )


def user_result(version_id: str, click_probability: float) -> UserSimulationResult:
    return UserSimulationResult(
        candidate_version_id=version_id,
        user_profile=UserProfileType.benefit_oriented,
        click_probability=click_probability,
        reading_completion_tendency=84,
        interest_match_score=86,
        trust_score=82,
        content_value_score=85,
        attraction_points=["标题有吸引力"],
        drop_off_points=["需要警惕夸大承诺"],
        feedback_reason="端到端验收样例。",
    )


def test_e2e_default_single_round_produces_three_complete_candidates_and_safe_final_recommendation() -> None:
    result = SingleRoundWorkflow().run(STANDARD_SINGLE_ROUND_INPUT)

    assert result.parsed_task.platform.value == "xiaohongshu"
    assert result.optimization.reason
    assert len(result.creator_outputs) >= 3
    assert result.recommended_candidate.version_id == result.scoring_result.recommended_candidate_version_id

    recommended_score = next(
        score
        for score in result.scoring_result.candidate_scores
        if score.candidate_version_id == result.recommended_candidate.version_id
    )
    assert recommended_score.risk_level != RiskLevel.high

    for output in result.creator_outputs:
        candidate_value = output.candidate
        assert candidate_value.title
        assert candidate_value.body
        assert candidate_value.topic_tags
        assert candidate_value.cover_suggestion
        assert candidate_value.strategy_tags
        assert candidate_value.revision_reason
        assert candidate_value.risk_warning
        assert candidate_value.publishing_suggestion

    for score in result.scoring_result.candidate_scores:
        assert 0 <= score.creator_score <= 100
        assert 0 <= score.user_score <= 100
        assert 0 <= score.platform_score <= 100
        assert 0 <= score.overall_score <= 100


def test_e2e_deep_mode_records_rounds_strategy_path_and_convergence_state() -> None:
    result = DeepModeWorkflow().run(STANDARD_DEEP_MODE_INPUT, max_rounds=3)

    assert result.status.value == "completed"
    assert len(result.rounds) == 3
    assert result.final_recommendation
    assert result.convergence.status
    assert result.strategy_path

    for round_result in result.rounds:
        assert len(round_result.creator_outputs) >= 3
        assert round_result.conflict_points is not None
        assert round_result.adjustment_instructions is not None
        assert round_result.scoring_result.candidate_scores
        assert round_result.recommended_candidate.version_id == round_result.scoring_result.recommended_candidate_version_id


def test_e2e_high_risk_content_is_not_recommended_as_final_version() -> None:
    safe_candidate = candidate(
        "safe-version",
        "普通人用 AI 做副业前，先看这 3 个低风险步骤",
        "先选低风险场景，再验证真实需求，最后记录可复用流程。",
    )
    risky_candidate = candidate(
        "risky-version",
        "普通人用 AI 一周赚 10 万，照做就行",
        "人人都能复制，照做就行，一周看到高收益。",
    )

    platform_results = PlatformAgent().evaluate([safe_candidate, risky_candidate])
    risky_platform = next(result for result in platform_results if result.candidate_version_id == "risky-version")
    assert risky_platform.risk_level == RiskLevel.high

    scoring = ScoringEngine().score(
        [creator_output(safe_candidate, 78), creator_output(risky_candidate, 100)],
        [user_result("safe-version", 0.76), user_result("risky-version", 1.0)],
        platform_results,
    )

    assert scoring.recommended_candidate_version_id == "safe-version"
    assert scoring.recommended_candidate_version_id != "risky-version"


def test_e2e_mvp_frontend_three_pages_are_available_and_show_required_result_sections() -> None:
    assert CHAT_PAGE.exists()
    assert RESULT_PAGE.exists()
    assert HISTORY_PAGE.exists()

    chat_text = read(CHAT_COMPONENT)
    result_text = read(RESULT_COMPONENT)
    history_text = read(HISTORY_COMPONENT)
    mock_text = read(MOCK_RESULT)
    api_text = read(API_CLIENT)

    assert "ChatInputPage" in read(CHAT_PAGE)
    assert "TaskResultPage" in read(RESULT_PAGE)
    assert "HistoryTasksPage" in read(HISTORY_PAGE)
    assert "创建优化任务" in chat_text
    assert "createTask(payload)" in chat_text
    assert "router.push(`/runs/${result.taskId}`)" in chat_text
    assert "fetchTaskResult" in api_text
    assert "fetchHistoryTasks" in api_text
    assert "最终推荐版本" in result_text
    assert "完整内容" in result_text
    assert "评分可视化" in result_text
    assert "深度模式状态" in result_text
    assert "历史任务列表" in history_text
    assert "查看详情" in history_text
    assert 'taskId: "local-preview"' in mock_text
    assert 'taskId: "sample-deep-mode-run"' in mock_text
