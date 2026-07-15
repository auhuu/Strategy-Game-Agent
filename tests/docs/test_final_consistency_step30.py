from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
FINAL_CHECK_DOC = ROOT / "docs" / "final-consistency-check.md"
AGENTS_DOC = ROOT / "AGENTS.md"
LOCAL_DEVELOPMENT_DOC = ROOT / "docs" / "local-development.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_final_consistency_doc_records_mvp_completion_and_known_deviations() -> None:
    assert FINAL_CHECK_DOC.exists()
    text = read(FINAL_CHECK_DOC)

    assert "小红书首发平台" in text
    assert "Creator/User/Platform 三 Agent" in text
    assert "默认单轮同步 workflow" in text
    assert "深度模式同步 2 到 3 轮" in text
    assert "FastAPI 任务 API" in text
    assert "`LangGraph` 尚未接入" in text
    assert "首页真实提交已通过 `src/lib/api-client.ts` 调用后端任务 API" in text
    assert "Creator Agent 支持统一真实 LLM Provider 接入" in text
    assert "DeepSeek" in text
    assert "User Agent 和 Platform Agent 尚未接入真实 LLM Provider" in text
    assert "深度模式尚未异步化" in text


def test_final_consistency_doc_records_remaining_risks_and_next_work() -> None:
    text = read(FINAL_CHECK_DOC)

    assert "User Agent 和 Platform Agent 当前为启发式模拟" in text
    assert "前端尚未通过浏览器自动化测试" in text
    assert "PostgreSQL 目标部署" in text
    assert "User/Platform 真实 LLM 接入" in text
    assert "LangGraph 编排" in text
    assert "异步深度模式" in text


def test_agents_doc_matches_current_code_repository_state() -> None:
    text = read(AGENTS_DOC)

    assert "MVP 实现仓库" in text
    assert "`src/`" in text
    assert "`backend/`" in text
    assert "`tests/`" in text
    assert ".\\.venv\\Scripts\\python.exe -m pytest .\\tests" in text
    assert "当前首页提交、结果页和历史页已接真实任务 API" in text
    assert "当前 Agent 编排为同步图式 workflow" in text


def test_local_development_doc_has_final_test_baseline() -> None:
    text = read(LOCAL_DEVELOPMENT_DOC)

    assert "当前任务 API 联调后的基准结果" in text
    assert "152 passed" in text
