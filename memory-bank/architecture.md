# AI Strategy Game Agent 架构记忆

## 1. 当前架构状态

当前项目已完成 MVP 基础实现并进入真实任务联调阶段。当前系统包含项目目录结构、环境配置规范、FastAPI 后端入口、Pydantic 数据结构、SQLAlchemy 数据库模型、Alembic 初始迁移、小红书平台模板加载服务、平台模板只读 API、任务创建/详情/历史 API、任务解析器、优化对象判定器、Creator Agent、User Agent、Platform Agent、评分引擎、单轮同步编排流程、冲突识别服务、策略调整指令生成服务、深度模式同步循环、收敛判断服务、Chat 输入页面、任务结果页面、历史任务页面、深度模式状态展示、评分可视化、完整测试体系、本地运行文档、Agent 使用守则和最终一致性检查文档。

## 2. 产品边界

MVP 第一版以小红书平台为首发场景，采用 Creator/User/Platform 三 Agent 单轮闭环。User Agent 可以先做简化版，但必须进入主流程。默认单轮同步执行；深度模式第一版也可以同步执行，但接口和数据模型必须预留异步任务状态，后续可接入 Redis/RQ。

## 3. 目标技术栈

- 前端：Next.js + React + TypeScript
- UI：Tailwind CSS + shadcn/ui
- 后端：FastAPI + Python
- Agent 编排：目标为 LangGraph；当前第 14 步因 `.venv` 未安装 LangGraph，先使用同步图式节点编排，节点边界按 LangGraph 迁移方式组织
- 数据校验：Pydantic
- 数据访问：SQLAlchemy + Alembic
- 开发数据库：SQLite
- 本地/生产目标数据库：PostgreSQL
- 后续队列：Redis + RQ
- LLM：统一 Provider 接口，Creator Agent 当前支持 `openai`、`openrouter`、`groq`、`gemini`、`deepseek`、`ollama`，模型名称通过环境变量配置

## 4. 目标模块

后端目标模块：

- Task Parser：解析目标、平台、画像和约束
- Optimization Detector：判断优化对象
- Creator Agent：生成完整小红书内容
- User Agent：模拟用户点击、兴趣、信任和阅读倾向
- Platform Agent：基于小红书模板评估平台风险和推荐潜力
- Scoring Engine：计算三方评分和综合分
- Strategy Optimizer：识别冲突并生成下一轮调整指令
- Data Logger：记录任务、候选版本、Agent 输出、评分和轮次

前端 MVP 页面：

- Chat 输入页
- 任务结果页
- 历史任务页

平台模板管理页和复杂可视化后置。

## 5. 当前目录结构

当前已完成并经用户验证实施计划步骤 1 至步骤 29；步骤 30 已补充最终一致性检查，等待用户验证测试。

根目录文件与目录：

- `PRD.md`：产品需求文档，定义用户、MVP 范围、功能需求、非功能需求和验收清单。
- `AGENTS.md`：仓库协作指南，约束文档维护、Agent 协作、路径阅读顺序和重要提示。
- `.gitignore`：Git 忽略规则，目前用于排除压缩包、环境变量文件、Python 缓存、测试缓存和虚拟环境。
- `.env.example`：环境变量示例，定义运行环境、多 Provider LLM 模型名、数据库连接、CORS 来源和后续队列配置。
- `package.json`：前端 Next.js 工程配置，定义 `dev`、`build`、`lint` 和 `typecheck` 脚本。
- `tsconfig.json`：TypeScript 配置，启用严格模式和 `@/*` 路径别名。
- `next.config.mjs`：Next.js 配置，目前启用 React strict mode。
- `next-env.d.ts`：Next.js 类型声明文件。
- `memory-bank/`：项目长期记忆目录，保存产品设计、技术栈、实施计划、架构记忆和进度记忆。
- `src/`：前端源码根目录，后续用于 Next.js 应用。
- `backend/`：后端源码根目录，后续用于 FastAPI、Agent 编排和服务逻辑。
- `tests/`：自动化测试目录，后续用于后端单元/集成测试和前端交互测试。
- `tests/e2e/`：端到端验收测试目录，验证后端完整流程与前端 MVP 页面契约是否同时满足 PRD 验收清单。
- `docs/`：补充文档目录，已包含环境变量说明、本地运行说明、Agent 使用守则和最终一致性检查，后续可放接口说明和架构补充文档。
- `assets/`：素材目录，后续可放图表、截图、导出视觉素材。

`memory-bank/` 文件作用：

- `memory-bank/design-document.md`：产品设计与核心机制说明。
- `memory-bank/tech-stack.md`：技术栈、目录建议和实现优先级。
- `memory-bank/implementation-plan.md`：逐步实施计划，每一步包含执行指令和验证测试。
- `memory-bank/architecture.md`：架构记忆，记录当前结构、决策和后续实现洞察。
- `memory-bank/progress.md`：进度记忆，记录已完成步骤、未完成事项、阻塞点和下一步。

前端目录职责：

- `src/app/`：Next.js App Router 页面和路由，后续承载 Chat 输入页、任务结果页、历史任务页。
- `src/app/layout.tsx`：Next.js 根布局，设置中文页面语言和全局样式。
- `src/app/page.tsx`：首页路由，渲染 Chat 输入页面。
- `src/app/history/page.tsx`：历史任务页路由，渲染历史任务列表。
- `src/app/runs/[id]/page.tsx`：任务结果动态路由，通过任务 ID 渲染结果页。当前使用本地 mock 结果构建器，后续可替换为后端任务详情 API。
- `src/app/globals.css`：全局样式，定义工具型界面布局、表单、分段按钮、预览区和移动端响应式规则。
- `src/lib/`：前端轻量数据与工具目录，当前用于放置任务结果页 mock 数据构建器。
- `src/lib/api-client.ts`：前端真实任务 API 客户端，负责调用 `POST /tasks`、`GET /tasks/{taskId}` 和 `GET /tasks`，并把后端返回的任务结果交给结果页和历史页使用。
- `src/lib/mock-run-result.ts`：任务结果页与历史页的 deterministic mock 数据层，定义任务结果、历史任务摘要、深度模式进度、候选版本、三 Agent 评分和小红书固定输出字段；当前仅作为 `local-preview`、`sample-*` 示例路径和后端不可用时的 fallback。
- `src/components/`：可复用 UI 组件，例如输入表单、任务卡片、评分区块和状态标签。
- `src/components/chat-input-page.tsx`：Chat 输入页面组件，支持内容目标、已有文案、用户画像、约束条件、默认单轮和深度模式输入。提交时生成结构化 payload，调用 `createTask` 触发后端 workflow，缓存返回结果并跳转到 `/runs/{taskId}`。
- `src/components/task-result-page.tsx`：任务结果页面组件，读取任务 ID 后优先调用 `fetchTaskResult` 获取真实后端结果；`local-preview` 与 `sample-*` 继续使用 mock 示例。页面展示最终推荐版本、完整内容、三个候选版本对比、Creator/User/Platform 评分、综合分、策略标签、风险等级和推荐原因；深度模式任务会额外展示执行状态、当前轮次、每轮完成摘要、收敛状态和策略路径；评分可视化区以轻量评分卡和表格展示三 Agent 评分、候选版本评分矩阵和深度模式每轮综合分。
- `src/components/history-tasks-page.tsx`：历史任务页面组件，优先调用 `fetchHistoryTasks` 读取后端真实历史任务；后端不可用时使用 mock 历史数据 fallback。展示任务主题、平台、状态、创建时间、最终推荐分，并链接到对应 `/runs/{taskId}` 详情页。
- `src/charts/`：评分和收敛展示组件。MVP 可先使用简单表格或轻量可视化，复杂图表后置。

文档目录职责：

- `docs/environment.md`：环境变量说明，记录 `.env.example`、必需变量、可选变量和安全要求。
- `docs/local-development.md`：本地运行说明，记录前置要求、环境变量、后端启动、数据库迁移、前端启动、测试命令、历史任务查看路径和常见问题。
- `docs/final-consistency-check.md`：最终一致性检查，记录 MVP 已实现能力、已知偏离、测试与验收状态、剩余风险和后续建议。
- `docs/agent-usage-and-operating-rules.md`：最终 Agent 使用文档与操作守则，面向产品使用者和 AI 开发者，说明 Creator/User/Platform 三 Agent 职责、产品使用流程、输入样例、输出解释、后端调用方式、维护流程、禁止事项和交付检查清单。

后端目录职责：

- `backend/requirements.txt`：后端运行与基础测试依赖清单，目前包含 FastAPI、Python 3.8 兼容的 Uvicorn、pytest、httpx、SQLAlchemy 和 Alembic。Creator Agent 的真实 LLM 调用使用 Python 标准库实现，不额外依赖 OpenAI SDK。
- `backend/app/__init__.py`：后端 Python 包标识。
- `backend/app/main.py`：FastAPI 应用入口，当前提供 `/health` 健康检查、统一错误响应和 CORS 中间件。
- `backend/app/core/`：后端核心配置工具目录。
- `backend/app/core/config.py`：读取环境变量并提供应用配置，目前负责 CORS 白名单、应用版本和数据库连接地址。
- `backend/app/core/env_loader.py`：轻量 `.env` 加载器。后端启动时会读取仓库根目录 `.env`，但不会覆盖 PowerShell 中已经存在的同名环境变量。
- `backend/app/db/`：数据库连接与 SQLAlchemy 基础设施目录。
- `backend/app/db/session.py`：提供 `Base`、`engine`、`SessionLocal` 和数据库 URL 读取函数。
- `backend/app/db/init_db.py`：本地开发数据库初始化工具，在 FastAPI 启动时确保 SQLite 目录和基础表存在；生产迁移仍应优先使用 Alembic。
- `backend/app/api/`：FastAPI 路由层，后续提供任务创建、结果查询、深度模式触发和平台模板读取接口。
- `backend/app/api/__init__.py`：API 路由包标识。
- `backend/app/api/platform_templates.py`：平台模板只读路由，当前提供 `GET /platform-templates/{platform}`。MVP 不实现模板编辑、创建或删除接口。
- `backend/app/api/tasks.py`：任务真实联调路由，提供 `POST /tasks`、`GET /tasks/{task_id}` 和 `GET /tasks`。创建任务时按 `mode` 同步运行 `SingleRoundWorkflow` 或 `DeepModeWorkflow` 并保存数据库；详情和历史接口从数据库记录重建前端展示结构。
- `backend/app/agents/`：Creator/User/Platform 等 Agent 节点实现。
- `backend/app/agents/creator_agent.py`：Creator Agent 支持真实 LLM 与 mock 双模式。默认 `LLM_MOCK_ENABLED=true` 时基于解析任务生成信息型、故事型、步骤收藏型三个小红书候选版本；mock 生成会按主题场景和用户约束切换素材，例如健身减脂会使用上班族健康生活语境，自由输入里的“口语化”“不要营销感”“提高收藏/互动”“必须提到”等要求会进入标题策略、正文、策略标签和修改理由，避免复用固定标题后缀或把结构化字段拼入标题；当 `LLM_MOCK_ENABLED=false` 且当前 `LLM_PROVIDER` 配置可用时，会读取 `backend/app/prompts/creator_agent.md` 并通过统一 LLM Provider 接口生成三个候选版本，随后统一通过 `CreatorAgentOutput` Schema 校验。
- `backend/app/agents/user_agent.py`：User Agent 当前启发式实现，按用户画像评估候选版本，输出点击概率、阅读完成倾向、兴趣匹配度、信任感、内容价值、吸引点、流失点和反馈理由；支持多画像评估与差异摘要。
- `backend/app/agents/platform_agent.py`：Platform Agent 当前启发式实现，基于平台模板权重和风险规则评估候选版本，输出平台评分、推荐强度、风险等级、风险原因和质量改进建议。
- `backend/app/graphs/`：Agent 编排流程定义。当前包含同步单轮 workflow，节点边界为后续 LangGraph 接入预留。
- `backend/app/graphs/__init__.py`：导出 `SingleRoundWorkflow` 和 `DeepModeWorkflow`。
- `backend/app/graphs/single_round_workflow.py`：单轮同步编排器，串联任务解析、优化对象判定、Creator、User、Platform、评分、冲突识别、策略调整指令生成和最终报告节点；支持无真实 API Key 的 mock 流程；传入数据库会话时，会保存任务、候选版本、轮次和各节点输出，并将冲突点写入 `GameRound.conflict_points`，将调整指令写入 `GameRound.adjustment_suggestions`。
- `backend/app/graphs/deep_mode_workflow.py`：深度模式同步编排器，最多执行三轮。每轮生成独立候选版本 ID，执行 Creator、User、Platform、评分、冲突识别和策略调整指令生成，并将上一轮调整指令写入下一轮候选的修改理由。传入数据库会话时，会在同一任务下保存多条 `GameRound`、候选版本、Agent 评估、冲突点和调整指令。最终输出收敛状态、原因、策略路径和最终推荐；循环仍按最大轮次执行，避免破坏已验证的轮次记录行为。
- `backend/app/schemas/`：Pydantic 数据结构，约束输入、候选内容、评分、Agent 输出、轮次和最终推荐结果。
- `backend/app/schemas/adjustment.py`：策略调整指令 Schema，定义降低风险、增强用户相关性、提升传播力、保留优势等动作类型，并记录给 Creator Agent 的具体指令、保留项和禁止事项。
- `backend/app/schemas/enums.py`：平台、任务模式、任务状态、风险等级、用户画像和 Agent 名称枚举。
- `backend/app/schemas/common.py`：通用 Schema 基类、评分拆解结构和原始 Agent 输出容器，默认禁止额外字段。
- `backend/app/schemas/conflict.py`：冲突识别 Schema，定义 `click_vs_platform_risk`、`platform_vs_user_interest`、`content_value_vs_spread` 三类冲突和可追溯证据字段。
- `backend/app/schemas/convergence.py`：收敛判断 Schema，定义 `converged`、`max_round_reached`、`not_converged` 三类状态，以及原因、最终候选版本、分数变化和策略路径。
- `backend/app/schemas/content.py`：小红书内容候选 Schema，固定标题、正文、话题标签、封面建议、策略标签、修改理由、风险提示、发布建议。
- `backend/app/schemas/task.py`：用户输入 Schema，包含平台、用户画像、优化目标、约束、执行模式和预留任务状态。
- `backend/app/schemas/results.py`：Creator/User/Platform 输出、Agent 轮次结果和最终推荐结果 Schema。
- `backend/app/schemas/platform_template.py`：平台模板 Schema，约束评分维度、风险规则、Prompt 片段和风险匹配结果。
- `backend/app/schemas/parser.py`：任务解析结果 Schema，记录内容目标、平台、内容类型、用户画像、画像来源、目标人群、主题和约束。
- `backend/app/schemas/optimization.py`：优化对象判定 Schema，定义选题、标题、开头、结构、正文、完整内容版本等优化目标，并记录判定理由和证据。
- `backend/app/schemas/scoring.py`：评分结果 Schema，记录每个候选版本的 Creator/User/Platform 独立分、综合分、排序、风险等级和风险降权。
- `backend/app/schemas/workflow.py`：workflow 结果 Schema，记录单轮完整节点输出、解析结果、优化对象、三 Agent 输出、评分结果、最终推荐版本、修改理由，以及深度模式多轮结果、最终推荐、收敛状态和策略路径。
- `backend/app/services/`：业务服务层，例如评分引擎、平台模板加载、任务服务、优化对象判定。
- `backend/app/services/platform_template_loader.py`：平台模板加载服务，负责从模板目录读取平台 JSON、返回权重和按规则匹配风险，不把平台规则写入 Platform Agent。
- `backend/app/services/task_parser.py`：任务解析器，使用可测试的启发式规则解析自然语言输入；用户指定画像时优先保留，未指定时自动推断画像和目标人群。当前会将“AI 做副业 + 新手”类固定样例识别为 `AI 副业新手`，避免退回到泛化画像名称；同时支持从单行结构化输入中抽取 `内容目标` 字段，避免后端内部 payload 里的 `平台：`、`用户画像：` 等标签污染主题和标题。解析器也会从自由表达中抽取主题、目标用户和约束，例如“推广儿童护眼灯，目标用户是宝妈，要求口语化，不要营销感，必须提到护眼认证，提高评论互动”。
- `backend/app/services/optimization_detector.py`：优化对象判定器，基于输入内容和可选解析结果判断优先优化对象；当前使用启发式规则，不负责生成内容或计算评分。
- `backend/app/services/scoring_engine.py`：评分引擎，按候选版本 ID 汇总 Creator、User、Platform 输出，换算点击概率并计算综合分与排序；高风险内容会被额外降权。
- `backend/app/services/conflict_detector.py`：冲突识别服务，基于 Creator、User、Platform 输出识别点击与平台风险、平台与用户兴趣、内容价值与传播力之间的冲突；每个冲突包含候选版本 ID、严重度、解释和评分证据，供第 16 步策略调整指令生成使用。
- `backend/app/services/convergence_detector.py`：收敛判断服务，基于多轮最高分候选策略、综合分变化、平台风险和最大轮次判断是否收敛。候选版本 ID 会去掉 `round-N-` 前缀后比较策略稳定性，因此 `round-1-version-c` 与 `round-2-version-c` 会被视为同一策略。
- `backend/app/services/strategy_adjustment_generator.py`：策略调整指令生成服务，基于冲突点生成下一轮 Creator Agent 可读取的结构化调整指令；高风险冲突优先生成降风险指令，用户兴趣低生成增强开头钩子和相关性指令，传播弱生成标题、节奏和互动优化指令。指令避免复述高风险营销话术。
- `backend/app/services/llm_client.py`：统一 LLM Provider 客户端，使用 Python 标准库 `urllib.request`，通过 `LLM_PROVIDER` 支持 OpenAI、OpenRouter、Groq、Gemini、DeepSeek 和 Ollama。负责读取对应 API Key、模型名和 base URL，调用真实 LLM，提取 JSON 输出，并将 `items` 或 `creator_outputs` 标准化为 Creator Agent 可校验的结构。DeepSeek 使用 OpenAI-compatible chat completions 接口，默认 `DEEPSEEK_BASE_URL=https://api.deepseek.com`、`DEEPSEEK_MODEL=deepseek-chat`。标准化层会兼容真实 LLM 常见字段偏差，例如 `revision_revision_reason`、`risk_tips`、`publish_suggestion`，并过滤候选内容中的多余字段。
- `backend/app/models/`：SQLAlchemy 模型和数据库实体。
- `backend/app/models/user_profile.py`：用户画像模型，记录画像类型、描述和偏好配置。
- `backend/app/models/platform_template.py`：平台模板模型，记录平台名称、模板版本、配置和启用状态。
- `backend/app/models/task.py`：运行任务模型，记录内容目标、平台、画像、模式、状态、约束和已有内容。
- `backend/app/models/candidate.py`：候选内容模型，保存小红书完整输出字段、版本 ID 和综合分。
- `backend/app/models/round.py`：博弈轮次模型，保存轮次编号、状态、评分拆解、冲突点和调整建议。
- `backend/app/models/agent_evaluation.py`：Agent 评估模型，保存原始输出、结构化结果、Agent 名称、候选版本 ID 和评分。
- `backend/app/prompts/`：Agent Prompt 模板目录。真实 LLM 接入时 Prompt 不应散落在业务逻辑中。
- `backend/app/prompts/creator_agent.md`：Creator Agent Prompt 约束，说明输出字段、风险边界和结构化校验要求。
- `backend/app/prompts/user_agent.md`：User Agent Prompt 约束，说明画像关注点、评分范围和结构化校验要求。
- `backend/app/prompts/platform_agent.md`：Platform Agent Prompt 约束，说明平台模板评估、风险等级来源、评分范围和结构化校验要求。
- `backend/app/templates/platforms/`：平台评估模板目录，MVP 首先放置小红书模板。
- `backend/app/templates/platforms/xiaohongshu.json`：小红书 MVP 评估模板，包含标题吸引力、内容质量、用户价值、互动潜力、风险控制、营销感、标题党风险、承诺可信度等评分维度，以及低/中/高风险规则和 Prompt 片段。高风险规则覆盖“月入10万”“一周赚10万”“一夜暴富”“躺赚”“稳赚”等夸大收益表达。
- `backend/alembic.ini`：Alembic 配置文件，默认指向 SQLite 开发数据库，可通过 `DATABASE_URL` 覆盖。
- `backend/alembic/env.py`：Alembic 运行环境，加载 SQLAlchemy `Base.metadata` 并读取 `DATABASE_URL`。
- `backend/alembic/versions/0001_initial_schema.py`：初始迁移，创建用户画像、平台模板、任务、候选内容、博弈轮次和 Agent 评估表。

测试目录职责：

- `tests/backend/test_app_step4.py`：第 4 步验证测试，检查健康检查接口、404 统一错误结构和本地前端 CORS。
- `tests/backend/test_schemas_step5.py`：第 5 步验证测试，检查有效样例、标题缺失、评分越界、类型错误、概率越界、小红书必填字段缺失和 Agent 输出版本 ID 对齐。
- `tests/backend/test_models_step6.py`：第 6 步验证测试，检查 Alembic 迁移建表、完整任务插入与关联查询、任务状态预留、PostgreSQL 方言编译兼容和删除测试数据后表结构保留。
- `tests/backend/test_platform_template_step7.py`：第 7 步验证测试，检查小红书模板完整性、权重可读性、模板修改后可加载、高风险标题识别和缺失模板错误。
- `tests/backend/test_task_parser_step8.py`：第 8 步验证测试，检查完整输入保留、单句自然语言推断、用户画像不被覆盖，以及 AI 副业新手、职场人、低经验内容创作者固定样例。
- `tests/backend/test_optimization_detector_step9.py`：第 9 步验证测试，检查仅主题输入、完整内容生成判定、已有标题无正文、结构混乱正文和判定理由输出。
- `tests/backend/test_creator_agent_step10.py`：第 10 步验证测试，检查三个可区分版本、完整小红书字段、策略标签、高风险承诺规避、Schema 校验，以及 mock/未来真实 LLM 共用结构化输出校验。
- `tests/backend/test_user_agent_step11.py`：第 11 步验证测试，检查每个候选版本都有用户模拟结果、不同画像反馈差异、评分范围、点击概率校验、Schema 校验和多画像差异摘要。
- `tests/backend/test_platform_agent_step12.py`：第 12 步验证测试，检查正常内容推荐与低风险、高风险标题识别、夸大收益和不可验证承诺原因、模板权重变化影响平台评分，以及结构化 Schema 校验。
- `tests/backend/test_scoring_engine_step13.py`：第 13 步验证测试，检查固定样例评分稳定、高平台风险降权、每个候选版本独立评分与排序、综合分范围和结构化 Schema 校验。
- `tests/backend/test_single_round_workflow_step14.py`：第 14 步验证测试，检查小红书单轮流程完整执行、返回候选版本与三方评分、标准样例生成三个完整候选版本、mock LLM 无 API Key 可运行，以及数据库中可查询完整节点输出。
- `tests/backend/test_conflict_detector_step15.py`：第 15 步验证测试，检查高点击高风险、平台高分但用户兴趣低、内容价值高但传播弱三类冲突识别，以及每个冲突可追溯到候选版本和评分证据。
- `tests/backend/test_strategy_adjustment_generator_step16.py`：第 16 步验证测试，检查高风险标题生成降风险指令、用户兴趣低生成开头钩子和相关性增强指令、内容价值高但传播弱生成传播优化指令、调整指令不与平台风险规则冲突，以及指令按优先级排序。
- `tests/backend/test_deep_mode_workflow_step17.py`：第 17 步验证测试，检查深度模式至少执行两轮、最多三轮、拒绝超出范围的轮次数、每轮包含候选版本、评分、冲突和调整指令，下一轮能读取上一轮调整指令，以及数据库中按轮次顺序保存深度模式任务记录。
- `tests/backend/test_convergence_detector_step18.py`：第 18 步验证测试，检查连续两轮最高分策略一致时收敛、综合分提升低于阈值时趋稳收敛、达到最大轮次时返回当前最终推荐、高风险稳定策略不提前收敛，以及深度模式结果包含收敛状态、原因和策略路径。
- `tests/frontend/test_chat_input_step19.py`：第 19 步静态验证测试，检查首页已接入 Chat 输入组件、内容目标必填校验、payload 包含小红书平台、用户画像、约束和深度模式，以及页面没有平台模板管理入口。
- `tests/frontend/test_task_result_step20.py`：第 20 步静态验证测试，检查动态任务结果路由、首页提交跳转、三个候选版本、最终推荐、Creator/User/Platform 评分、综合分、排序、风险等级、策略标签和小红书固定输出字段。
- `tests/frontend/test_history_tasks_step21.py`：第 21 步静态验证测试，检查历史任务路由、历史列表字段、多个任务摘要、状态、最终推荐分、详情页链接，以及 Chat 页和结果页到历史页的入口。
- `tests/frontend/test_deep_mode_status_step22.py`：第 22 步静态验证测试，检查深度模式进度数据契约、进行中/已完成状态文案、当前轮次、每轮进度、收敛状态、策略路径和对应样式。
- `tests/backend/test_platform_template_extension_step23.py`：第 23 步后端验证测试，检查小红书模板只读 API、评分维度、风险规则、Prompt 片段和缺失平台模板的统一错误响应。
- `tests/frontend/test_frontend_platform_template_extension_step23.py`：第 23 步前端验证测试，检查 Chat、结果、历史三个 MVP 页面存在，并确认没有平台模板管理页或管理入口依赖。
- `tests/frontend/test_score_visualization_step24.py`：第 24 步前端验证测试，检查结果页评分可视化区、Creator/User/Platform 三方评分对比、候选版本评分矩阵、深度模式轮次综合分、缺失评分空状态，以及未引入复杂图表库。
- `tests/backend/test_quality_guards_step25.py`：第 25 步后端质量守护单元测试，覆盖固定高风险标题降权/不推荐、固定输出字段缺失 Schema 失败、评分与概率范围、用户未指定画像时自动检测、优化对象判定理由与证据，以及高风险策略不提前收敛。
- `tests/backend/test_backend_integration_step26.py`：第 26 步后端集成测试，使用固定单轮样例和固定深度模式样例验证 workflow 完整链路；通过内存 SQLite 检查任务、候选版本、Agent 评估和轮次记录完整性；同时验证 mock LLM 模式不依赖真实 LLM API Key。
- `tests/backend/test_task_api_real_integration.py`：真实任务 API 联调测试，验证 `POST /tasks` 会运行单轮或深度模式 workflow 并返回前端可展示结果，`GET /tasks/{task_id}` 可读取任务详情，`GET /tasks` 可返回历史任务摘要。
- `tests/frontend/test_frontend_interactions_step27.py`：第 27 步前端交互测试，验证首页提交结构化 payload 后调用 `createTask` 并跳转真实任务结果页、结果页通过 `fetchTaskResult` 读取后端结果并保留 mock fallback、历史页通过 `fetchHistoryTasks` 读取真实历史任务、候选版本评分/风险/推荐理由/固定输出字段展示，以及深度模式运行中和完成态渲染契约。
- `tests/e2e/test_mvp_acceptance_step28.py`：第 28 步端到端验收测试，使用固定小红书内容优化样例验收默认单轮输出、深度模式策略路径与收敛状态、高风险标题不被直接推荐，以及 Chat 输入页、任务结果页、历史任务页三个 MVP 页面可用性。
- `tests/docs/test_local_development_docs_step29.py`：第 29 步运行文档测试，检查本地运行说明包含环境变量、后端/前端启动、数据库迁移、完整与分组测试命令、历史任务页和常见运行提示。
- `tests/docs/test_final_consistency_step30.py`：第 30 步最终一致性测试，检查最终一致性文档记录 MVP 完成状态、已知偏离、剩余风险和后续重点，并确认 `AGENTS.md` 已反映当前代码仓库状态。

## 6. 数据与评分约定

- 所有评分维度统一使用 `0-100`。
- 点击概率等概率字段统一使用 `0-1`。
- 最终综合分统一使用 `0-100`。
- 内容候选版本必须包含：标题、正文、话题标签、封面建议、策略标签、修改理由、风险提示、发布建议。
- 高平台风险内容不得仅因点击吸引力高而成为最终推荐。

## 7. LLM 接入策略

开发阶段默认允许使用 mock LLM 输出，优先保证流程、数据结构、评分引擎和测试稳定。当前 Creator Agent 已支持统一真实 LLM Provider 接入；User Agent 和 Platform Agent 仍使用启发式实现。mock 输出和真实 LLM 输出必须通过同一套 Pydantic Schema 校验。

模型名称不得写死，必须通过环境变量配置。Prompt 应集中放在 Agent Prompt 模板目录，不应散落在业务逻辑中。

默认 `LLM_MOCK_ENABLED=true` 时不调用真实 LLM，因此在缺失 API Key 时仍可完成任务解析、三 Agent 输出、评分和数据库记录。若要启用真实 Creator Agent，请设置 `LLM_MOCK_ENABLED=false`、`LLM_PROVIDER` 和对应 Provider 的 API Key/模型配置；Ollama 不需要 API Key，但需要本地服务运行。

## 8. 平台模板策略

MVP 内置小红书平台模板。模板必须支持评分维度、权重、风险规则和 Prompt 片段。风险等级至少包含低风险、中风险、高风险。高风险规则必须覆盖夸大收益、不可验证承诺、标题党和过度营销。

后续新增平台时，应新增平台模板，不应修改 Platform Agent 的核心逻辑。

## 9. 后续更新要求

每完成一个重大功能或里程碑后，必须更新本文档，记录实际实现结构、关键决策、偏离原计划的地方和原因。

## 10. 最终一致性与后续重点

当前实现与 MVP 方向一致：小红书首发、Creator/User/Platform 三 Agent、自动画像、自动优化对象判定、默认单轮、深度模式多轮、完整小红书输出、评分与风险保护、MVP 三页面和任务记录模型均已落地并有测试覆盖。

已知偏离和后续项：

- LangGraph 尚未接入，当前使用同步图式 workflow。
- 前端首页提交、结果页和历史页已接真实后端任务 API；deterministic mock 仍保留为示例路径和后端不可用 fallback。
- Creator Agent 已支持统一真实 LLM Provider；User Agent 和 Platform Agent 仍使用 mock 或启发式实现。
- 深度模式尚未异步化，Redis/RQ 仍为后续能力。
- shadcn/ui、Recharts、复杂可视化和平台模板管理页未进入 MVP 实现。
- PostgreSQL 目标部署仍需真实环境迁移验证。
