from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RESULT_COMPONENT = ROOT / "src" / "components" / "task-result-page.tsx"
STYLES = ROOT / "src" / "app" / "globals.css"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_result_page_has_dedicated_score_visualization_section() -> None:
    text = read(RESULT_COMPONENT)

    assert "ScoreVisualization" in text
    assert "评分可视化" in text
    assert "轻量三 Agent 对比" in text
    assert "三 Agent 评分对比" in text


def test_score_visualization_compares_creator_user_platform_scores() -> None:
    text = read(RESULT_COMPONENT)

    assert '"Creator"' in text
    assert '"User"' in text
    assert '"Platform"' in text
    assert "内容吸引力" in text
    assert "用户匹配" in text
    assert "平台推荐" in text
    assert "recommendedCandidate.scores.creator" in text
    assert "recommendedCandidate.scores.user" in text
    assert "recommendedCandidate.scores.platform" in text


def test_score_visualization_has_candidate_matrix_and_deep_round_scores() -> None:
    text = read(RESULT_COMPONENT)

    assert "候选版本评分矩阵" in text
    assert "candidate.scores.creator" in text
    assert "candidate.scores.user" in text
    assert "candidate.scores.platform" in text
    assert "candidate.scores.overall" in text
    assert "深度模式轮次综合分" in text
    assert "deepModeProgress.rounds.map" in text
    assert "round.overallScore" in text


def test_score_visualization_has_empty_state_for_missing_scores() -> None:
    text = read(RESULT_COMPONENT)

    assert "暂无评分数据" in text
    assert "完成 Agent 评估后" in text
    assert "empty-state" in text


def test_score_visualization_styles_are_defined_without_chart_library_dependency() -> None:
    component_text = read(RESULT_COMPONENT)
    styles_text = read(STYLES)

    assert ".score-visual-grid" in styles_text
    assert ".agent-compare" in styles_text
    assert ".agent-score-card" in styles_text
    assert ".score-table" in styles_text
    assert ".round-score-table" in styles_text
    assert "recharts" not in component_text.lower()
    assert "chart.js" not in component_text.lower()
