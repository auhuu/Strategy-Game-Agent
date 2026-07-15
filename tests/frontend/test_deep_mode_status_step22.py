from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RESULT_COMPONENT = ROOT / "src" / "components" / "task-result-page.tsx"
MOCK_RESULT = ROOT / "src" / "lib" / "mock-run-result.ts"
STYLES = ROOT / "src" / "app" / "globals.css"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_deep_mode_mock_result_contains_progress_contract() -> None:
    text = read(MOCK_RESULT)

    assert "DeepModeProgress" in text
    assert "DeepRoundProgress" in text
    assert "executionStatus" in text
    assert "currentRound" in text
    assert "maxRounds" in text
    assert "convergenceStatus" in text
    assert "strategyPath" in text
    assert "rounds:" in text


def test_deep_mode_progress_includes_running_and_completed_status_labels() -> None:
    text = read(MOCK_RESULT)

    assert '"进行中"' in text
    assert '"已完成"' in text
    assert '"等待中"' in text
    assert "statusLabel" in text
    assert "executionStatusLabel" in text


def test_result_page_renders_deep_mode_status_current_round_and_final_convergence() -> None:
    text = read(RESULT_COMPONENT)

    assert "DeepModeStatus" in text
    assert "深度模式状态" in text
    assert "当前轮次" in text
    assert "最终收敛状态" in text
    assert "progress.currentRound" in text
    assert "progress.maxRounds" in text
    assert "progress.convergenceReason" in text


def test_result_page_renders_each_round_progress_and_strategy_path() -> None:
    text = read(RESULT_COMPONENT)

    assert "轮次进度" in text
    assert "progress.rounds.map" in text
    assert "round.topCandidateId" in text
    assert "round.summary" in text
    assert "round.overallScore" in text
    assert "策略路径" in text
    assert "progress.strategyPath.map" in text


def test_deep_mode_status_has_stable_styles() -> None:
    text = read(STYLES)

    assert ".deep-status-panel" in text
    assert ".deep-status-overview" in text
    assert ".deep-progress-track" in text
    assert ".round-grid" in text
    assert ".round-item" in text
    assert ".strategy-path" in text
    assert ".status-pending" in text
