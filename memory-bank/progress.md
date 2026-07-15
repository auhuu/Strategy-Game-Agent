# AI Strategy Game Agent 进度记忆

## 1. 当前状态

项目当前已完成 MVP 基础实现，并在此基础上完成前后端真实任务联调。实施计划步骤 1 至步骤 30 已完成；本次新增任务 API 和前端真实数据流，等待用户进行本地运行验证。

已完成文档：

- `PRD.md`
- `AGENTS.md`
- `memory-bank/design-document.md`
- `memory-bank/tech-stack.md`
- `memory-bank/implementation-plan.md`
- `memory-bank/architecture.md`
- `memory-bank/progress.md`

已完成实施步骤：

- 步骤 1：确认产品边界。已阅读核心文档并确认 MVP 范围：小红书首发、三 Agent 单轮闭环、User Agent 简化版、默认单轮同步执行、深度模式预留异步状态、固定完整内容输出格式。
- 步骤 2：创建前后端目录结构。已创建 `src/`、`backend/`、`tests/`、`docs/`、`assets/` 及后端子目录，验证通过。
- 步骤 3：建立环境配置规范。已创建 `.env.example`、更新 `.gitignore` 并补充 `docs/environment.md`，用于约束 LLM Provider/模型、数据库、CORS 和运行环境配置，验证通过。
- 步骤 4：初始化 FastAPI 后端。已创建 `backend/app/main.py`、`backend/app/core/config.py`、`backend/requirements.txt` 和 `tests/backend/test_app_step4.py`，覆盖健康检查、统一错误响应和本地前端 CORS。本地使用 `.venv` 运行 `python -m pytest .\tests\backend\test_app_step4.py`，结果为 `3 passed`，用户已确认验证通过。
- 步骤 5：定义 Pydantic 数据结构。已创建 `backend/app/schemas/` 下的通用枚举、评分约束、用户输入、小红书内容候选、Creator/User/Platform 输出、轮次结果和最终推荐结果 Schema，并新增 `tests/backend/test_schemas_step5.py`。本地运行 `python -m pytest .\tests\backend\test_app_step4.py .\tests\backend\test_schemas_step5.py`，结果为 `12 passed`，用户已确认验证通过。
- 步骤 6：设计数据库模型。已创建 SQLAlchemy 模型、数据库会话入口、Alembic 配置和初始迁移，覆盖运行任务、候选内容、Agent 评估、博弈轮次、平台模板和用户画像。新增 `tests/backend/test_models_step6.py`，本地运行 `python -m pytest .\tests\backend\test_app_step4.py .\tests\backend\test_schemas_step5.py .\tests\backend\test_models_step6.py`，结果为 `17 passed`，用户已确认验证通过。
- 步骤 7：建立平台模板加载服务。已创建 `backend/app/templates/platforms/xiaohongshu.json`、`backend/app/schemas/platform_template.py`、`backend/app/services/platform_template_loader.py` 和 `tests/backend/test_platform_template_step7.py`，覆盖模板读取、权重读取、高风险规则识别、完整评分维度和缺失模板错误。本地运行第 4 到第 7 步测试合集，结果为 `22 passed`，用户已确认验证通过。
- 步骤 8：实现任务解析器。已创建 `backend/app/schemas/parser.py`、`backend/app/services/task_parser.py` 和 `tests/backend/test_task_parser_step8.py`，支持解析内容目标、默认小红书平台、内容类型、用户画像、画像来源、目标人群和约束。本地运行第 4 到第 8 步测试合集，结果为 `26 passed`，用户已确认验证通过。
- 步骤 9：实现优化对象判定器。已创建 `backend/app/schemas/optimization.py`、`backend/app/services/optimization_detector.py` 和 `tests/backend/test_optimization_detector_step9.py`，支持选题、标题、开头、结构、正文和完整内容版本判定，并输出可读理由和证据。本地运行第 4 到第 9 步测试合集，结果为 `31 passed`，用户已确认验证通过。
- 步骤 10：实现 Creator Agent。已创建 `backend/app/agents/creator_agent.py`、`backend/app/prompts/creator_agent.md` 和 `tests/backend/test_creator_agent_step10.py`，mock 生成三个可区分的小红书候选内容版本，全部包含标题、正文、话题标签、封面建议、策略标签、修改理由、风险提示和发布建议，并通过 Creator 输出 Schema 校验。本地运行第 4 到第 10 步测试合集，结果为 `37 passed`，用户已确认验证通过。
- 步骤 11：实现 User Agent。已创建 `backend/app/agents/user_agent.py`、`backend/app/prompts/user_agent.md` 和 `tests/backend/test_user_agent_step11.py`，支持按画像评估每个候选版本，输出点击概率、阅读完成倾向、兴趣匹配度、信任感、内容价值、吸引点、流失点和反馈理由；支持多画像批量评估与差异摘要。本地运行第 4 到第 11 步测试合集，结果为 `44 passed`，用户已确认验证通过。
- 步骤 12：实现 Platform Agent。已创建 `backend/app/agents/platform_agent.py`、`backend/app/prompts/platform_agent.md` 和 `tests/backend/test_platform_agent_step12.py`，基于小红书模板评估候选内容，输出平台评分、推荐强度、风险等级、风险原因和质量改进建议；高风险内容会被明确标记，评分会随模板权重变化。本地运行第 4 到第 12 步测试合集，结果为 `49 passed`，用户已确认验证通过。
- 步骤 13：实现评分引擎。已创建 `backend/app/schemas/scoring.py`、`backend/app/services/scoring_engine.py` 和 `tests/backend/test_scoring_engine_step13.py`，汇总 Creator、User、Platform 三方评分，计算综合分与排序，并对高平台风险内容进行降权。本地运行完整后端测试，用户已确认验证通过。
- 步骤 14：实现单轮编排流程。已创建 `backend/app/schemas/workflow.py`、`backend/app/graphs/__init__.py`、`backend/app/graphs/single_round_workflow.py` 和 `tests/backend/test_single_round_workflow_step14.py`，串联任务解析、优化对象判定、Creator、User、Platform、评分和最终报告节点。当前实现为同步图式节点编排，节点边界按 LangGraph 迁移方式组织；由于当前 `.venv` 未安装 LangGraph，暂未引入外部 LangGraph 依赖。本地运行完整后端测试，用户已确认验证通过。
- 步骤 15：实现冲突识别。已创建 `backend/app/schemas/conflict.py`、`backend/app/services/conflict_detector.py` 和 `tests/backend/test_conflict_detector_step15.py`，支持识别点击吸引力与平台风险、平台评分与用户兴趣、内容价值与传播力三类冲突。单轮 workflow 已接入 `conflict_detector` 节点，并将冲突点保存到 `GameRound.conflict_points`。本地运行完整后端测试，用户已确认验证通过。
- 步骤 16：实现策略调整指令生成。已创建 `backend/app/schemas/adjustment.py`、`backend/app/services/strategy_adjustment_generator.py` 和 `tests/backend/test_strategy_adjustment_generator_step16.py`，可根据冲突点生成下一轮 Creator Agent 可读取的结构化调整指令。单轮 workflow 已接入 `strategy_adjustment_generator` 节点，并将调整指令保存到 `GameRound.adjustment_suggestions`。本地运行完整后端测试，用户已确认验证通过。
- 步骤 17：实现深度模式循环。已创建 `backend/app/graphs/deep_mode_workflow.py` 和 `tests/backend/test_deep_mode_workflow_step17.py`，支持手动启动同步深度模式，默认最多三轮，每轮保存候选版本、三方评分、冲突点和调整指令。深度模式任务记录为 `mode=deep`，执行中使用 `running` 状态，完成后置为 `completed`，保留未来异步状态兼容。本地运行完整后端测试，用户已确认验证通过。
- 步骤 18：实现收敛判断。已创建 `backend/app/schemas/convergence.py`、`backend/app/services/convergence_detector.py` 和 `tests/backend/test_convergence_detector_step18.py`，支持根据连续最高分策略稳定、综合分提升幅度、平台风险和最大轮次判断收敛状态。`DeepModeWorkflow` 已输出 `convergence`、`strategy_path` 和最终推荐，即使达到最大轮次未收敛也会返回当前最高分版本。本地运行完整测试，用户已确认验证通过。
- 步骤 19：实现 Chat 输入页面。已创建 `package.json`、`tsconfig.json`、`next.config.mjs`、`next-env.d.ts`、`src/app/layout.tsx`、`src/app/page.tsx`、`src/app/globals.css`、`src/components/chat-input-page.tsx` 和 `tests/frontend/test_chat_input_step19.py`。页面支持输入内容目标、已有文案、用户画像、约束条件和执行模式，默认平台为小红书；提交时会生成结构化 payload 并暂存到 `localStorage`。用户已确认验证通过。
- 步骤 20：实现任务结果页面。已创建 `src/app/runs/[id]/page.tsx`、`src/components/task-result-page.tsx`、`src/lib/mock-run-result.ts` 和 `tests/frontend/test_task_result_step20.py`，并更新 `src/components/chat-input-page.tsx` 与 `src/app/globals.css`。结果页支持通过任务 ID 打开，读取 `localStorage` 中的最新提交 payload，展示最终推荐版本、完整内容、三个候选版本对比、Creator/User/Platform 评分、综合分、排序、策略标签、风险等级和推荐原因。用户已确认验证通过。
- 步骤 21：实现历史任务页面。已创建 `src/app/history/page.tsx`、`src/components/history-tasks-page.tsx` 和 `tests/frontend/test_history_tasks_step21.py`，并更新 `src/lib/mock-run-result.ts`、`src/components/chat-input-page.tsx`、`src/components/task-result-page.tsx` 与 `src/app/globals.css`。历史页展示任务主题、平台、状态、创建时间、最终推荐分和详情入口；当前使用 mock 历史摘要，并将最新本地提交作为第一条历史任务。用户已确认验证通过。
- 步骤 22：实现深度模式状态展示。已更新 `src/lib/mock-run-result.ts`、`src/components/task-result-page.tsx` 和 `src/app/globals.css`，并新增 `tests/frontend/test_deep_mode_status_step22.py`。深度模式任务会在结果页展示执行状态、当前轮次、最大轮次、每轮完成摘要、最终收敛状态、收敛原因和策略路径；当前使用 mock 深度模式进度数据，后续接入后端深度模式任务状态 API 时替换数据来源。用户已确认验证通过。
- 步骤 23：保留平台模板管理扩展点。已创建 `backend/app/api/__init__.py`、`backend/app/api/platform_templates.py`、`tests/backend/test_platform_template_extension_step23.py` 和 `tests/frontend/test_frontend_platform_template_extension_step23.py`，并在 `backend/app/main.py` 接入平台模板只读路由。当前提供 `GET /platform-templates/{platform}`，可读取小红书模板；不存在平台返回统一 404 错误。MVP 前端仍不实现平台模板管理页，Chat、结果、历史三个页面不依赖模板管理入口。用户已确认验证通过。
- 步骤 24：实现评分可视化。已更新 `src/components/task-result-page.tsx` 和 `src/app/globals.css`，新增 `tests/frontend/test_score_visualization_step24.py`。结果页新增独立“评分可视化”区，展示 Creator/User/Platform 三方评分卡、候选版本评分矩阵；深度模式下展示每轮最高分版本和综合分表；当评分数据缺失时显示空状态。不引入复杂图表库。用户已确认验证通过。
- 步骤 25：补充后端单元测试。已新增 `tests/backend/test_quality_guards_step25.py`，覆盖固定高风险标题降权/不推荐、固定输出字段缺失 Schema 失败、评分与概率范围、用户未指定画像时的自动检测、优化对象判定理由与证据、以及高风险策略不提前收敛。同步更新 `backend/app/templates/platforms/xiaohongshu.json`，让高风险规则覆盖“一周赚10万”固定样例；更新 `backend/app/services/task_parser.py`，让“AI 做副业 + 新手也能看懂”固定样例识别为 `AI 副业新手`。用户已确认验证通过。
- 步骤 26：补充后端集成测试。已新增 `tests/backend/test_backend_integration_step26.py`，覆盖固定标准单轮样例从输入到推荐结果的完整链路、固定深度模式样例从启动到完成的完整链路、内存 SQLite 中任务/候选版本/Agent 评估/轮次数据完整性，以及 mock LLM 模式下不依赖真实 LLM API Key。用户已确认验证通过。
- 步骤 27：补充前端交互测试。已新增 `tests/frontend/test_frontend_interactions_step27.py`，覆盖首页提交 payload 与结果页跳转、结果页读取本地提交并使用模拟后端数据、候选版本评分/风险/推荐理由/固定输出字段展示、历史任务详情跳转、深度模式运行中与完成态渲染契约。用户已确认验证通过。
- 步骤 28：执行端到端验收。已新增 `tests/e2e/test_mvp_acceptance_step28.py`，使用固定小红书内容优化样例验收默认单轮输出、深度模式三轮策略路径和收敛状态、高风险标题不被直接推荐，以及 Chat 输入页、任务结果页、历史任务页三个 MVP 页面可用。用户已确认验证通过。
- 步骤 29：完善运行文档。已新增 `docs/local-development.md` 和 `tests/docs/test_local_development_docs_step29.py`，说明环境变量、SQLite/PostgreSQL 数据库策略、后端启动、前端启动、平台模板检查、完整/分组测试命令、历史任务查看路径和常见问题。用户已确认验证通过。

近期新增工作：

- 步骤 30：最终一致性检查。已新增 `docs/final-consistency-check.md` 和 `tests/docs/test_final_consistency_step30.py`，并更新 `AGENTS.md`、`docs/local-development.md`、`memory-bank/architecture.md` 和 `memory-bank/progress.md`。最终检查确认 MVP 核心方向与 PRD 一致，并明确记录 LangGraph、真实任务 API、真实 LLM Provider、异步深度模式、复杂图表和平台模板管理页等后续项。本地运行 `.\.venv\Scripts\python.exe -m pytest .\tests`，当时结果为 `134 passed`；当前最新完整基线为 `152 passed`。
- 补充最终 Agent 使用文档与操作守则：已新增 `docs/agent-usage-and-operating-rules.md`，详细说明产品使用流程、Creator/User/Platform 三 Agent 职责、输入样例、输出字段解释、后端 workflow 调用方式、AI 开发者工作流程、评分/风险/平台模板/LLM/前端/数据库/测试守则、常见维护任务、禁止事项和交付前检查清单。
- 前后端真实任务联调：已新增 `backend/app/api/tasks.py`、`backend/app/db/init_db.py` 和 `src/lib/api-client.ts`，并更新 `backend/app/main.py`、Chat 输入页、任务结果页、历史任务页、相关测试和文档。首页提交现在会调用 `POST /tasks` 同步运行单轮或深度模式 workflow，结果页通过 `GET /tasks/{task_id}` 读取真实结果，历史页通过 `GET /tasks` 读取真实任务摘要；mock 数据仅保留为示例路径和后端不可用 fallback。
- Creator Agent 统一 LLM Provider 接入：已新增并扩展 `backend/app/services/llm_client.py`，并更新 `backend/app/agents/creator_agent.py` 和 `.env.example`。当 `LLM_MOCK_ENABLED=false` 且当前 `LLM_PROVIDER` 配置可用时，Creator Agent 会读取 Prompt 并通过 Python 标准库调用 OpenAI、OpenRouter、Groq、Gemini、DeepSeek 或 Ollama 生成三个结构化候选版本；默认 mock 模式仍保留，User Agent 与 Platform Agent 暂不接真实 LLM。为避免本地 pip 代理问题，当前实现不依赖 OpenAI SDK。
- 修复健身减脂任务的固定后缀问题：已更新 `backend/app/services/task_parser.py`，支持从单行结构化输入中抽取干净的 `内容目标` 并用它推断主题，避免把 `平台：小红书 内容目标：...` 拼进标题；已更新 `backend/app/agents/creator_agent.py`，移除 mock Creator 中固定的“适不适合你？用这份清单先自查”标题后缀，并为健身减脂场景生成更贴合上班族健康生活的三个差异化候选版本。新增解析器、Creator 和任务 API 回归测试，本地运行 `.\.venv\Scripts\python.exe -m pytest .\tests`，结果为 `145 passed`。
- 增强自由输入和具体要求遵循：已更新 `backend/app/services/task_parser.py`，支持从自然语言中抽取主题、目标用户、优化目标和约束，不再要求用户必须按固定格式填写；已更新 `backend/app/agents/creator_agent.py`，让 mock Creator 在标题、正文、策略标签、修改理由中显式遵守“口语化”“不要营销感”“提高收藏/互动”“必须提到”等用户要求，并移除会触发平台高风险的“稳赚”表达。新增自由输入回归测试，本地运行 `.\.venv\Scripts\python.exe -m pytest .\tests`，结果为 `147 passed`。
- 接入 DeepSeek Provider 与 `.env` 自动加载：已新增 `backend/app/core/env_loader.py`，后端启动时会自动读取仓库根目录 `.env`，但不覆盖 PowerShell 中已有同名变量；已更新 `backend/app/services/llm_client.py` 和 `backend/app/agents/creator_agent.py`，支持 `LLM_PROVIDER=deepseek`、`DEEPSEEK_API_KEY`、`DEEPSEEK_MODEL=deepseek-chat`、`DEEPSEEK_BASE_URL=https://api.deepseek.com`。已同步更新 `.env.example`、`.env` 的 provider 方向和运行文档，并修正 Alembic 迁移配置优先级，避免 `.env` 中的 `DATABASE_URL` 覆盖测试传入的临时数据库。新增 DeepSeek Provider 和 `.env` 加载测试，本地运行 `.\.venv\Scripts\python.exe -m pytest .\tests`，结果为 `150 passed`。
- 修复 DeepSeek 真实返回字段不稳定问题：已更新 `backend/app/services/llm_client.py` 和 `backend/app/agents/creator_agent.py`，在 LLM 输出标准化层兼容 `revision_revision_reason`、`risk_tips`、`publish_suggestion` 等常见字段别名，过滤 `strategy_suggestion` 等候选内容额外字段，并在真实 LLM 漏掉 `topic_tags`、封面建议、风险提示等必填字段时补齐保守默认值。新增 `tests/conftest.py`，让自动化测试默认使用 mock LLM，避免本地 `.env` 中真实 DeepSeek Key 让集成测试误触发网络请求。本地运行 `.\.venv\Scripts\python.exe -m pytest .\tests`，结果为 `152 passed`。当前后端已重启到 `http://127.0.0.1:8001`。

## 2. 已确认关键决策

- MVP 第一版采用 Creator/User/Platform 三 Agent 单轮闭环。
- User Agent 可以简化，但必须进入 MVP 主流程。
- 首发平台聚焦小红书。
- 第一版前端必须使用 Next.js，但只做 Chat 输入页、任务结果页、历史任务页。
- 平台模板管理页和复杂可视化后置。
- 评分维度使用 `0-100`，概率字段使用 `0-1`，综合分使用 `0-100`。
- 开发期允许 SQLite，部署目标为 PostgreSQL。
- 数据访问层使用 SQLAlchemy + Alembic。
- MVP 单轮同步执行；深度模式第一版可同步执行，但预留异步任务状态。
- 开发阶段默认允许 mock LLM；Creator Agent 已支持统一真实 LLM Provider，User Agent 和 Platform Agent 暂不接真实 LLM。
- LLM Provider 和模型通过环境变量配置，不写死。

## 3. 下一步建议

请先验证步骤 30。验证通过后，本轮 30 步实施计划即完成：

1. 运行完整测试确认当前基线 `152 passed`。
2. 阅读 `docs/final-consistency-check.md` 确认已知偏离和后续项。
3. 后续可进入提交、User/Platform 真实 LLM 接入、浏览器自动化验收或异步深度模式。

## 4. 当前未完成事项

- 已初始化最小 Next.js 前端工程，并完成 Chat 输入页、任务结果页和历史任务页。
- FastAPI 后端初始化已实现，并已通过用户验证。
- 数据库模型和初始迁移已实现，并已通过用户验证。
- 已实现 Creator Agent、User Agent 和 Platform Agent，并已接入单轮编排流程。
- 评分引擎已实现，并已接入完整单轮编排。
- 冲突识别已实现，并已接入单轮 workflow 与轮次记录。
- 策略调整指令生成已实现，并已接入单轮 workflow 与轮次记录。
- 深度模式同步循环已实现，支持最多三轮并记录每轮候选、评分、冲突和调整指令。
- 收敛判断已实现，深度模式结果会输出收敛状态、原因、策略路径和最终推荐版本。
- Chat 输入页已实现，支持小红书默认平台、画像选择、约束输入、单轮/深度模式和本地 payload 暂存，并在提交后进入本地任务结果页。
- 任务结果页已实现，支持最终推荐、三个候选版本、三 Agent 评分、综合分、风险等级、策略标签、推荐理由和固定完整内容字段展示；当前真实任务通过 `GET /tasks/{task_id}` 读取后端结果，mock 仅用于示例路径和 fallback。
- 历史任务页已实现，支持展示任务主题、平台、状态、创建时间、最终推荐分，并可进入对应任务详情；当前优先通过 `GET /tasks` 读取真实后端历史任务，mock 仅用于后端不可用时 fallback。
- 深度模式状态展示已实现，支持在结果页展示当前轮次、执行状态、每轮完成摘要、收敛状态和策略路径；当前数据源为 deterministic mock，后续接入后端深度模式任务状态 API 时替换数据来源。
- 平台模板管理扩展点已保留，后端提供只读模板 API，前端 MVP 不实现模板管理页，也不让 Chat、结果、历史三个页面依赖模板管理入口。
- 评分可视化已实现，结果页以轻量评分卡和表格展示三 Agent 评分、候选版本评分矩阵和深度模式每轮综合分；缺失评分时有空状态。
- 后端质量守护单元测试已补充，覆盖高风险标题、自动画像、Schema 固定字段、评分边界、优化对象判定和收敛保护。
- 后端集成测试已补充，覆盖单轮完整链路、深度模式完整链路、数据库记录完整性和 mock LLM 无真实 API Key 运行。
- 前端交互测试已补充，覆盖首页提交、结果页展示、历史详情跳转和深度模式运行/完成状态契约。
- 端到端验收测试已补充，覆盖默认单轮、深度模式、高风险保护和 MVP 三个前端页面可用性。
- 运行文档已补充，覆盖本地环境变量、后端/前端启动、数据库迁移、测试命令和历史任务查看方式。
- 最终一致性检查已补充，记录 MVP 已实现能力、已知偏离、剩余风险和后续建议。
- 已实现 Creator Agent mock 输出，并已支持统一真实 LLM Provider 开关；User Agent 和 Platform Agent 仍为启发式实现。
- 已添加第 4 步后端基础测试、第 5 步 Schema 测试、第 6 步数据库模型测试、第 7 步平台模板测试、第 8 步任务解析测试、第 9 步优化对象判定测试、第 10 步 Creator Agent 测试、第 11 步 User Agent 测试、第 12 步 Platform Agent 测试、第 13 步评分引擎测试、第 14 步单轮编排测试、第 15 步冲突识别测试、第 16 步策略调整指令测试、第 17 步深度模式循环测试、第 18 步收敛判断测试、第 19 步 Chat 输入页静态测试、第 20 步任务结果页静态测试、第 21 步历史任务页静态测试、第 22 步深度模式状态展示静态测试、第 23 步平台模板扩展点测试、第 24 步评分可视化测试、第 25 步后端质量守护单元测试、第 26 步后端集成测试、第 27 步前端交互测试、第 28 步端到端验收测试、第 29 步运行文档测试和第 30 步最终一致性测试。

## 5. 当前阻塞点

暂无产品决策阻塞。当前 `.venv` 未安装 LangGraph，步骤 14 使用同步图式节点编排实现并保留 LangGraph 迁移边界；后续如要严格切换到 LangGraph，需要先解决依赖安装与 Python 版本兼容问题。Creator Agent 已支持统一真实 LLM Provider，但当前主流程默认仍使用 mock 模式；启用真实 Creator Agent 只需配置 `LLM_MOCK_ENABLED=false`、`LLM_PROVIDER` 和对应 Provider 的 Key/模型，不需要安装 OpenAI SDK。前端已完成真实任务 API 联调，但尚未通过浏览器自动化测试验证真实点击、接口失败状态和视觉布局。

## 6. 更新规则

每完成一个重大功能或里程碑后，必须更新本文档，记录：

- 已完成内容
- 当前状态
- 新增问题
- 阻塞点
- 下一步计划
