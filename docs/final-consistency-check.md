# 最终一致性检查

本文档对应实施计划步骤 30，用于对照 `PRD.md`、`memory-bank/design-document.md`、`memory-bank/tech-stack.md` 和 `AGENTS.md` 记录 MVP 实现状态、已知偏离和剩余风险。

## 1. MVP 范围一致性

已实现并通过测试的 MVP 能力：

- 小红书首发平台与内置平台模板。
- Creator/User/Platform 三 Agent 评估闭环。
- 任务解析、用户画像自动检测和优化对象自动判定。
- Creator Agent 生成至少三个完整小红书候选版本。
- User Agent 输出点击概率、阅读倾向、兴趣匹配、信任和价值评分。
- Platform Agent 输出平台评分、推荐强度、风险等级和风险原因。
- Scoring Engine 输出三方独立分、综合分、排序和高风险降权。
- 默认单轮同步 workflow。
- 深度模式同步 2 到 3 轮、冲突识别、调整指令、收敛状态和策略路径。
- Next.js MVP 三个页面：Chat 输入页、任务结果页、历史任务页。
- FastAPI 任务 API：`POST /tasks`、`GET /tasks/{task_id}`、`GET /tasks`，支持前端真实提交、结果查询和历史任务读取。
- Creator Agent 支持统一真实 LLM Provider 接入，可通过 `LLM_MOCK_ENABLED=false`、`LLM_PROVIDER` 和对应 Provider 配置开启；当前支持 OpenAI、OpenRouter、Groq、Gemini、DeepSeek 和 Ollama。
- 平台模板只读 API：`GET /platform-templates/{platform}`。
- SQLAlchemy 模型、Alembic 初始迁移和 SQLite/PostgreSQL 迁移基础。
- 本地运行文档和自动化测试。

## 2. 已知偏离

以下为有意的 MVP 偏离或阶段性实现：

- `LangGraph` 尚未接入：当前使用同步图式 workflow，节点边界按后续 LangGraph 迁移方式组织。原因是当前本地环境未安装 LangGraph，MVP 优先保证流程和测试闭环。
- 深度模式尚未异步化：当前同步执行并保留 `pending`、`running`、`queued`、`completed`、`failed` 等状态字段。Redis/RQ 仍为后置能力。
- User Agent 和 Platform Agent 尚未接入真实 LLM Provider：当前仍使用启发式实现，以保持评分、画像模拟和平台风险判断稳定。Provider 和模型名已通过环境变量配置。
- 复杂图表、Recharts、shadcn/ui 和平台模板管理页未接入：当前用轻量 CSS、表格和卡片完成 MVP 展示，复杂可视化与模板编辑后置。
- 前端仍保留 `src/lib/mock-run-result.ts` 作为示例任务和后端不可用时的 fallback，但首页真实提交已通过 `src/lib/api-client.ts` 调用后端任务 API。
- 本地调试中若 `8000` 被旧进程占用，可将 `.env` 的 `NEXT_PUBLIC_API_BASE_URL` 和 `BACKEND_PORT` 临时切到 `127.0.0.1:8001`；生产或干净本地环境仍可使用默认 `8000`。

## 3. 测试与验收状态

当前测试覆盖：

- 后端基础 API、Schema、数据库模型、平台模板、任务解析、优化判定。
- Creator/User/Platform Agent。
- 评分引擎、冲突识别、策略调整、深度模式和收敛判断。
- 后端集成测试、质量守护测试和端到端验收测试。
- 前端 Chat 输入页、任务结果页、历史任务页、深度模式状态、评分可视化和交互契约。
- 任务 API 创建、详情查询、历史任务查询和前后端真实数据联调契约。
- 运行文档完整性。
- DeepSeek Provider、`.env` 自动加载、真实 LLM 字段兼容与测试默认 mock 隔离。

推荐验证命令：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests
```

## 4. 剩余风险

- User Agent 和 Platform Agent 当前为启发式模拟，真实市场拟合度仍需要真实投放数据校准。
- 前端尚未通过浏览器自动化测试验证真实点击、接口失败状态和视觉布局。
- LangGraph、Redis/RQ、User/Platform 真实 LLM 调用接入后，需要新增重试、错误恢复和成本控制测试。
- 真实 Creator LLM 已接入多 Provider，但仍需要继续加强供应商返回结构漂移、超时、重试和费用控制策略。
- PostgreSQL 目标部署仍需真实环境迁移验证。

## 5. 结论

当前实现符合 MVP 小红书三 Agent 内容策略模拟与优化方向。已完成核心流程、评分闭环、深度模式、风险保护、MVP 前端页面、数据模型、平台模板、测试体系和运行文档。

后续重点应从同步 mock/启发式 Agent 走向更完整产品服务：User/Platform 真实 LLM 接入、LangGraph 编排、异步深度模式、浏览器自动化验收和 PostgreSQL 部署验证。
