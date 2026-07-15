# 仓库指南

## 项目结构与模块组织

本仓库是 AI Strategy Game Agent 的 MVP 实现仓库，包含产品文档、Next.js 前端、FastAPI 后端、Agent 流程、数据库模型和自动化测试。

- `src/`：Next.js 前端源码，包含 Chat 输入页、任务结果页和历史任务页。
- `backend/`：FastAPI 后端、Agent、workflow、Schema、服务、SQLAlchemy 模型、Alembic 迁移和小红书模板。
- `tests/`：自动化测试，分为 `backend/`、`frontend/`、`e2e/` 和 `docs/`。
- `docs/`：环境配置、本地运行、Agent 使用守则和最终一致性检查文档。
- `memory-bank/`：项目长期记忆，记录设计、技术栈、实施计划、架构和进度。
- `PRD.md`：产品需求文档。
- `AGENTS.md`：贡献者与 Agent 协作指南。

## 构建、测试与开发命令

- `.\.venv\Scripts\python.exe -m pytest .\tests`：运行完整测试。
- `.\.venv\Scripts\python.exe -m pytest .\tests\backend`：只运行后端测试。
- `.\.venv\Scripts\python.exe -m pytest .\tests\frontend`：只运行前端静态/交互契约测试。
- `.\.venv\Scripts\python.exe -m pytest .\tests\e2e`：运行端到端验收测试。
- `.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`：按默认端口启动后端；若本机旧进程占用 8000，可按 `.env` 改用 `8001`。
- `pnpm install`：安装前端依赖。
- `pnpm dev`：启动前端开发服务器。

更多本地启动说明见 `docs/local-development.md`。

## 写作风格与命名规范

文档使用 Markdown，中文文档统一使用 UTF-8。Markdown 文件优先使用小写 kebab-case，例如 `local-development.md`。

Python 代码按模块职责拆分，测试文件使用 `test_*_step*.py` 或清晰的行为命名。TypeScript 组件使用 kebab-case 文件名，例如 `chat-input-page.tsx`。

## 测试与校验规范

修改后应优先运行完整测试：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests
```

后端测试应覆盖 Schema、Agent、workflow、评分、数据库记录和风险保护。前端测试当前以源码契约方式覆盖 Chat、结果、历史、深度模式和评分展示。端到端测试必须覆盖默认单轮、深度模式、高风险保护和 MVP 三页面可用性。

## 提交与 PR 规范

建议使用简洁的 conventional commit 风格：

- `feat: add scoring engine`
- `test: add mvp acceptance coverage`
- `docs: update local development guide`
- `fix: clarify risk detection rule`

PR 应包含修改摘要、测试结果、影响范围和已知后续项。涉及前端 UI 时应附截图或说明验证路径。

## Agent 协作说明

编辑或新增代码前，必须先阅读：

- `memory-bank/architecture.md`
- `memory-bank/design-document.md`
- `memory-bank/progress.md`

修改需求范围时，优先更新 `PRD.md`，再同步 `memory-bank/design-document.md` 和 `memory-bank/implementation-plan.md`。修改技术实现或目录结构时，优先更新 `memory-bank/architecture.md`、`memory-bank/tech-stack.md` 和相关运行文档。

必须保持已确认方向：MVP 聚焦小红书，采用 Creator/User/Platform 三 Agent，用户可指定画像且系统可自动检测画像，系统自动判定优化对象，默认单轮，深度模式多轮，最终输出完整内容、策略标签、修改理由、风险提示和发布建议。

## 重要提示

- 写任何代码前，必须完整阅读 `memory-bank/architecture.md`。
- 写任何代码前，必须完整阅读 `memory-bank/design-document.md`。
- 每完成一个重大功能或里程碑后，必须更新 `memory-bank/architecture.md` 和 `memory-bank/progress.md`。
- 当前首页提交、结果页和历史页已接真实任务 API；deterministic mock 仅作为示例路径和后端不可用时的 fallback。
- 当前 Creator Agent 已支持统一真实 LLM Provider，包含 OpenAI、OpenRouter、Groq、Gemini、DeepSeek 和 Ollama；启用时需设置 `LLM_MOCK_ENABLED=false`、`LLM_PROVIDER` 和对应 Provider 的 Key/模型配置。
- 真实 LLM 输出必须经过标准化和 Schema 校验；当前已兼容 DeepSeek 常见字段偏差，并在自动化测试中默认强制 mock，避免本地真实 Key 触发网络调用。
- 当前 Agent 编排为同步图式 workflow；LangGraph 接入属于后续工作。
