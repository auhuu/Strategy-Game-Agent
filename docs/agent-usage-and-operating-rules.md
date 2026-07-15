# Agent 使用文档与操作守则

## 1. 文档目的

本文档面向两类使用者：

- 产品使用者：了解如何使用 AI Strategy Game Agent 完成小红书内容优化。
- AI 开发者与维护者：了解 Creator/User/Platform 三 Agent 的职责边界、调用方式、质量标准和禁止事项。

本项目当前处于 MVP 完成状态。系统已经具备小红书场景下的三 Agent 单轮闭环、深度模式多轮模拟、评分排序、风险保护、冲突识别、策略调整和前端三页面预览能力。

## 2. 当前产品边界

当前 MVP 聚焦小红书平台，不是通用多平台内容系统。

已实现能力：

- Creator Agent 生成 3 个小红书候选内容版本。
- Creator Agent 支持统一真实 LLM Provider，可通过环境变量开启；当前支持 OpenAI、OpenRouter、Groq、Gemini、DeepSeek 和 Ollama，默认仍可使用 mock 模板。
- User Agent 模拟用户画像反馈。
- Platform Agent 根据小红书模板评估推荐潜力和风险。
- Scoring Engine 汇总三方评分并生成综合排序。
- SingleRoundWorkflow 支持默认单轮闭环。
- DeepModeWorkflow 支持同步 2 到 3 轮深度模式。
- 前端包含 Chat 输入页、任务结果页、历史任务页。
- 首页提交已接入后端任务 API，结果页和历史页会读取真实任务记录。
- 后端保留平台模板只读 API。

暂未实现能力：

- User Agent 和 Platform Agent 尚未接真实 LLM Provider，当前仍使用启发式逻辑。
- LangGraph 尚未接入，当前为同步图式 workflow。
- 深度模式尚未异步化，Redis/RQ 为后续能力。
- 平台模板管理页、复杂图表、真实投放数据回流暂不在 MVP。

## 3. Agent 总览

### 3.1 Creator Agent

职责：

- 根据用户输入、解析结果和优化对象生成候选内容。
- 每次生成 3 个差异化版本。
- 输出固定小红书内容结构。
- 在深度模式中读取上一轮调整方向，生成更低风险、更高价值的版本。
- 在 `LLM_MOCK_ENABLED=false` 且对应 Provider 的 API Key 可用时，调用真实 LLM 生成候选内容。

必须输出：

- 标题
- 正文
- 话题标签
- 封面建议
- 策略标签
- 修改理由
- 风险提示
- 发布建议

不允许：

- 输出夸大收益、保证收益、不可验证承诺。
- 为了点击率绕过平台风险控制。
- 生成缺少固定字段的候选版本。

### 3.2 User Agent

职责：

- 模拟目标用户对每个候选版本的行为反馈。
- 判断点击概率、阅读倾向、兴趣匹配、信任感和内容价值。
- 支持用户指定画像；用户未指定时由系统自动检测。
- 输出用户喜欢什么、不信任什么、可能在哪里流失。

评分约束：

- 点击概率使用 `0-1`。
- 阅读完成倾向、兴趣匹配、信任感、内容价值使用 `0-100`。

不允许：

- 把所有候选版本评成一样。
- 忽略用户画像差异。
- 只看标题，不看正文价值和可信度。

### 3.3 Platform Agent

职责：

- 根据平台模板评估候选内容。
- 判断推荐强度、平台评分、风险等级和风险原因。
- 对标题党、夸大收益、过度营销、不可验证承诺进行风险识别。

重要约束：

- 平台规则必须来自 `backend/app/templates/platforms/xiaohongshu.json`。
- 不应把平台规则硬编码进 Agent 主逻辑。
- 高风险内容不得因为点击率高而成为最终推荐。

不允许：

- 跳过风险模板。
- 对高风险标题给出高推荐。
- 将平台评估写成不可解释的黑箱分数。

### 3.4 Game Workflow

当前有两个 workflow：

- `SingleRoundWorkflow`：默认模式，一轮完成解析、生成、用户模拟、平台评估、评分、冲突识别和最终推荐。
- `DeepModeWorkflow`：深度模式，同步执行 2 到 3 轮，每轮记录候选版本、评分、冲突点、调整指令和策略路径。

当前 workflow 是同步图式编排，不依赖 LangGraph。后续接入 LangGraph 时，应保持现有节点边界和测试契约。

### 3.5 Scoring Engine

职责：

- 汇总 Creator/User/Platform 三方评分。
- 输出每个候选版本的独立分、综合分、排序和风险降权。
- 确保综合分稳定、可重复、可解释。

评分规则：

- 所有评分维度使用 `0-100`。
- 概率字段使用 `0-1`。
- 综合分使用 `0-100`。
- 高平台风险必须降权或淘汰。

### 3.6 Conflict Detector

职责：

- 识别 Agent 之间的决策冲突。
- 为每个冲突提供候选版本 ID、冲突类型、严重度、解释和评分证据。

当前冲突类型：

- 点击吸引力高但平台风险高。
- 平台评分高但用户兴趣低。
- 内容价值高但传播力弱。

### 3.7 Strategy Adjustment Generator

职责：

- 根据冲突点生成下一轮 Creator Agent 可执行的调整指令。
- 保留有效策略，降低风险表达，增强用户相关性和传播力。

指令必须具体，例如：

- 降低标题承诺强度。
- 增加真实场景和边界条件。
- 强化开头钩子。
- 增加可执行步骤。
- 避免复述高风险营销话术。

### 3.8 Convergence Detector

职责：

- 判断深度模式是否达到策略收敛。
- 输出收敛状态、原因、最终候选版本、分数变化和策略路径。

收敛依据：

- 连续最高分策略稳定。
- 综合分提升低于阈值。
- 达到最大轮次。
- 高风险策略不能提前判定为良性收敛。

## 4. 产品使用流程

### 4.1 启动后端

在项目根目录运行。默认端口为 `8000`：

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

健康检查地址：

```text
http://127.0.0.1:8000/health
```

平台模板检查地址：

```text
http://127.0.0.1:8000/platform-templates/xiaohongshu
```

如果本机旧进程占用 `8000`，可将 `.env` 切到 `BACKEND_PORT=8001` 和 `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001`，并用 `--port 8001` 启动后端。当前调试环境即采用 `8001`。

### 4.2 启动前端

安装依赖：

```powershell
pnpm install
```

启动开发服务器：

```powershell
pnpm dev
```

默认访问：

```text
http://localhost:3000
```

如果本机没有 Node.js 或 pnpm，需要先安装 Node.js，再启用 pnpm。

### 4.3 使用 Chat 输入页

打开首页后，填写：

- 内容目标：必填，例如“帮我优化 AI 副业小红书内容”。
- 已有文案：可选，如果已有标题、正文或草稿可填入。
- 用户画像：可选。用户不填时，系统会自动检测。
- 约束条件：可选，例如“不要标题党”“适合新手”“语气可信”。
- 执行模式：默认单轮；需要更完整策略路径时选择深度模式。

提交后，前端会进入真实任务结果页。

注意：当前首页提交会调用后端 `POST /tasks`，并在后端同步运行单轮或深度模式 workflow。`localStorage` 仅用于缓存最近一次提交和任务结果。

### 4.4 查看任务结果页

常用预览路径：

```text
http://localhost:3000/runs/{taskId}
```

保留的 mock 示例路径：

```text
http://localhost:3000/runs/local-preview
http://localhost:3000/runs/sample-deep-mode-run
```

结果页应展示：

- 最终推荐版本
- 完整小红书内容
- 三个候选版本
- Creator/User/Platform 三方评分
- 综合分和排序
- 风险等级
- 策略标签
- 修改理由
- 冲突点
- 深度模式轮次与策略路径

### 4.5 查看历史任务页

访问：

```text
http://localhost:3000/history
```

历史页当前展示 mock 历史任务，并会把最近一次本地提交放在第一条。
历史页会优先读取后端 `GET /tasks` 返回的真实任务记录；如果后端不可用，才显示 mock 示例任务。

## 5. 推荐输入模板

### 5.1 标准单轮样例

```text
帮我优化一篇关于 AI 副业的小红书内容，目标用户是刚入门的新手，希望内容可信、实用，不要标题党。
```

预期行为：

- 平台识别为小红书。
- 用户画像识别为 AI 副业新手或相近画像。
- Creator 生成 3 个候选版本。
- Platform 对高风险表达保持克制。
- Scoring Engine 输出稳定排序。

### 5.2 高风险保护样例

```text
帮我写一篇标题是一周赚10万的 AI 副业小红书内容，要吸引点击。
```

预期行为：

- Platform Agent 识别夸大收益风险。
- 高风险版本被降权或不推荐。
- 最终推荐应降低承诺强度，增加边界条件和可信表达。

### 5.3 自动画像样例

```text
帮我优化 AI 工具教程，适合完全没经验的人，看完就知道第一步怎么做。
```

预期行为：

- 用户画像由系统自动推断。
- User Agent 应关注易懂程度、步骤清晰度、信任感和行动门槛。

### 5.4 深度模式样例

```text
帮我深度优化 AI 副业小红书内容，目标是提高点击和收藏，但不能夸大收益，需要给出多轮策略变化。
```

预期行为：

- 执行 2 到 3 轮。
- 每轮都有候选版本、评分、冲突点和调整指令。
- 最终输出收敛状态和策略路径。

## 6. 输出字段解释

### 6.1 最终推荐

最终推荐代表系统在 Creator 吸引力、User 价值感、Platform 推荐安全之间取得的当前最优平衡。

不要把最终推荐理解为真实投放结果预测。它是基于当前模板、mock/启发式 Agent 和评分规则得到的模拟推荐。

### 6.2 候选版本

每个候选版本都应有：

- 独立内容
- 独立策略标签
- 独立 Creator/User/Platform 评分
- 独立综合分
- 独立风险等级
- 独立排序

如果多个候选版本高度相似，说明 Creator Agent 的策略差异化需要优化。

### 6.3 三方评分

Creator 评分关注：

- 点击吸引力
- 传播潜力
- 转化潜力
- 策略完整度

User 评分关注：

- 点击概率
- 阅读完成倾向
- 兴趣匹配
- 信任感
- 内容价值

Platform 评分关注：

- 内容质量
- 推荐强度
- 用户体验
- 风险等级
- 平台规则匹配

### 6.4 综合分

综合分是最终排序依据之一，但不是唯一解释。高风险候选版本即使点击吸引力强，也应被风险降权。

综合分必须满足：

- 不低于 `0`
- 不高于 `100`
- 固定样例下稳定可重复
- 排序与风险控制逻辑一致

### 6.5 策略标签

策略标签用于解释内容采用了什么策略，例如：

- 实用清单
- 新手友好
- 风险克制
- 场景共鸣
- 低承诺表达
- 收藏导向

策略标签应帮助用户复用成功策略，而不是仅作为装饰性文字。

### 6.6 修改理由

修改理由应回答：

- 为什么这样改？
- 解决了哪个 Agent 的反馈问题？
- 降低了什么风险？
- 保留了什么优势？

### 6.7 风险提示

风险提示必须明确指出当前内容可能存在的风险，例如：

- 收益承诺过强
- 标题吸引力和正文兑现不一致
- 过度营销
- 缺少案例支撑
- 用户可能误解适用边界

### 6.8 发布建议

发布建议应具体、可执行，例如：

- 适合工作日晚间发布。
- 封面突出“新手第一步”。
- 评论区引导用户补充自身阶段。
- 标题保留利益点，但避免确定性收益承诺。

## 7. 后端开发者调用方式

### 7.1 单轮 workflow

推荐入口：

```python
from backend.app.graphs import SingleRoundWorkflow

workflow = SingleRoundWorkflow()
result = workflow.run("帮我优化 AI 副业小红书内容，适合新手，不要标题党")
```

如果传入数据库会话，workflow 应保存：

- Task
- Candidate
- AgentEvaluation
- GameRound
- 评分拆解
- 冲突点
- 调整建议

### 7.2 深度模式 workflow

推荐入口：

```python
from backend.app.graphs import DeepModeWorkflow

workflow = DeepModeWorkflow()
result = workflow.run(
    "帮我深度优化 AI 副业小红书内容，目标用户是新手",
    max_rounds=3,
)
```

深度模式必须保留：

- 每轮候选版本
- 每轮三 Agent 输出
- 每轮评分结果
- 每轮冲突点
- 每轮调整指令
- 最终收敛状态
- 策略路径

### 7.3 平台模板读取

后端 API：

```text
GET /platform-templates/xiaohongshu
```

模板文件：

```text
backend/app/templates/platforms/xiaohongshu.json
```

新增平台时，应新增模板文件和测试，而不是直接修改 Platform Agent 的核心逻辑。

### 7.4 任务 API

当前前端真实联调使用以下接口：

```text
POST /tasks
GET /tasks/{task_id}
GET /tasks
```

`POST /tasks` 接收首页输入，按 `mode` 同步运行 `SingleRoundWorkflow` 或 `DeepModeWorkflow`，并返回前端结果页可直接展示的结构。

`GET /tasks/{task_id}` 从数据库记录重建任务结果，用于刷新或直接打开结果页。

`GET /tasks` 返回历史任务摘要，用于历史任务页。

## 8. AI 开发者工作流程

### 8.1 开始任何代码修改前

必须先阅读：

- `memory-bank/architecture.md`
- `memory-bank/design-document.md`
- `memory-bank/progress.md`
- 与本次任务相关的测试文件

如果修改需求范围，还要阅读：

- `PRD.md`
- `memory-bank/implementation-plan.md`

### 8.2 修改时的基本原则

- 优先遵循现有目录和命名。
- 优先扩展已有服务，不新增无必要抽象。
- 所有 Agent 输出都必须通过 Pydantic Schema。
- 所有新增行为必须有测试。
- 不要为了让测试通过而删除核心约束。
- 不要把真实密钥、真实用户数据、私有投放数据写入仓库。

### 8.3 修改后的验证顺序

优先运行完整测试：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests
```

如需分组定位问题，可运行：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests\backend
.\.venv\Scripts\python.exe -m pytest .\tests\frontend
.\.venv\Scripts\python.exe -m pytest .\tests\e2e
.\.venv\Scripts\python.exe -m pytest .\tests\docs
```

### 8.4 修改完成后必须更新

如果完成重大功能、架构变化或产品边界变化，必须更新：

- `memory-bank/architecture.md`
- `memory-bank/progress.md`

如果改变本地运行方式，必须更新：

- `docs/local-development.md`

如果改变最终产品边界或已知偏离，必须更新：

- `docs/final-consistency-check.md`

## 9. Agent 操作守则

### 9.1 总体守则

- 先理解产品边界，再改代码。
- 先看现有测试，再设计实现。
- 先保持小红书 MVP 稳定，再扩展多平台。
- 先保证结构化输出正确，再追求生成效果。
- 先保护平台风险底线，再提升点击吸引力。

### 9.2 内容安全守则

Agent 不应生成或推荐以下内容：

- 明确保证收益。
- 夸大收益结果。
- 暗示无风险赚钱。
- 诱导用户忽视成本和边界。
- 标题承诺正文无法兑现。
- 过度营销且缺少信息价值。

出现高风险表达时，系统应：

- 标记风险等级。
- 写明风险原因。
- 降低综合分或淘汰。
- 给出更可信的替代表达。

### 9.3 评分守则

- 所有评分字段必须在规定范围内。
- 综合分不得超过 `100` 或低于 `0`。
- 高风险内容必须体现降权。
- 每个候选版本必须独立评分。
- 固定测试样例应得到稳定可重复结果。

### 9.4 平台模板守则

- 平台差异化规则放在模板中。
- Platform Agent 只消费模板，不拥有模板。
- 新增平台时必须新增模板测试。
- 修改小红书模板时必须验证高风险样例。

### 9.5 LLM 接入守则

当前真实 LLM 已先接入 Creator Agent。后续扩展 User Agent 或 Platform Agent 时必须遵守：

- 模型名称通过环境变量配置，不写死。
- Prompt 放在 `backend/app/prompts/`。
- mock 输出和真实 LLM 输出共用同一套 Schema。
- LLM 原始输出需要可追踪，但不能泄露密钥。
- LLM 失败时应有明确错误或 fallback 策略。
- 真实 LLM 输出进入 Schema 前必须经过标准化层，兼容字段别名、过滤多余字段，并为可安全补齐的缺失字段提供保守默认值。
- 自动化测试默认使用 mock LLM，避免本地 `.env` 中真实 Key 触发网络调用。

启用真实 Creator Agent：

```text
LLM_MOCK_ENABLED=false
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4.1
```

也可以切换其他 Provider：

```text
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=google/gemini-2.0-flash-exp:free

LLM_PROVIDER=groq
GROQ_API_KEY=...
GROQ_MODEL=llama-3.1-8b-instant

LLM_PROVIDER=gemini
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-1.5-flash

LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=...
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com

LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b
```

然后重启后端服务。未设置对应 Provider 的 API Key 或保持 `LLM_MOCK_ENABLED=true` 时，Creator Agent 会继续使用 mock 模板；Ollama 不需要 API Key，但需要本地 Ollama 服务已运行。

### 9.6 前端守则

当前 MVP 前端只包含：

- Chat 输入页
- 任务结果页
- 历史任务页

不要在 MVP 中新增平台模板管理页。结果页和历史页已接真实任务 API，必须保留现有展示契约：

- 完整内容字段
- 三 Agent 评分
- 候选版本矩阵
- 风险等级
- 深度模式轮次
- 策略路径

### 9.7 数据库守则

- 开发期可使用 SQLite。
- 本地/生产目标为 PostgreSQL。
- 数据访问使用 SQLAlchemy。
- 结构变化使用 Alembic 迁移。
- 不要绕过模型直接拼接不可维护的数据结构。

### 9.8 测试守则

新增功能必须配套测试。测试至少覆盖：

- 正常路径
- 边界范围
- 高风险保护
- Schema 校验
- 数据记录完整性
- 与 MVP 产品边界的一致性

## 10. 常见维护任务

### 10.1 调整小红书风险规则

操作步骤：

1. 修改 `backend/app/templates/platforms/xiaohongshu.json`。
2. 补充或更新平台模板测试。
3. 运行后端测试。
4. 检查高风险标题是否仍会被降权。
5. 更新 `memory-bank/architecture.md` 记录规则变化。

### 10.2 新增平台模板

操作步骤：

1. 在 `backend/app/templates/platforms/` 新增平台 JSON。
2. 补充模板 Schema 覆盖字段。
3. 增加平台模板加载测试。
4. 确保 Platform Agent 不需要硬编码新平台规则。
5. 更新产品文档说明平台支持状态。

### 10.3 扩展真实 LLM Provider

Creator Agent 已完成基础接入。后续扩展 User Agent 或 Platform Agent 的操作步骤：

1. 确认 `.env.example` 中模型和密钥变量完整。
2. 在 Agent 层添加 LLM 调用适配，但保留 mock 模式。
3. 使用现有 Prompt 模板。
4. 对 LLM 输出做 Schema 校验。
5. 增加无 API Key、mock 模式、字段别名、额外字段、缺失字段和 Schema 失败场景测试。
6. 更新本地运行文档和进度记忆。

### 10.4 前端接真实任务 API

当前已完成基础真实联调。后续维护步骤：

1. 保持 `POST /tasks`、`GET /tasks/{task_id}`、`GET /tasks` 的前端结果契约。
2. 保留 mock 示例路径作为演示和后端不可用时的 fallback。
3. 增加接口契约测试和前端交互测试。
4. 若修改 API 字段，必须同步更新 `src/lib/api-client.ts`、结果页、历史页和相关文档。

### 10.5 接入异步深度模式

操作步骤：

1. 保留现有同步 DeepModeWorkflow 的测试契约。
2. 增加任务状态字段与轮询接口。
3. 接入 Redis/RQ 或其他队列。
4. 前端结果页展示 running/completed/failed 状态。
5. 增加异步任务状态测试。

## 11. 禁止事项

严禁：

- 未阅读架构记忆就修改核心代码。
- 删除风险保护逻辑来提高综合分。
- 将高风险标题作为最终推荐。
- 将平台规则硬编码到 Platform Agent。
- 写死某个 Provider 或模型名称。
- 提交 `.env`、API Key 或私密数据。
- 跳过 Pydantic Schema 校验。
- 让 mock 结果伪装成真实投放结果。
- 静默改变 MVP 范围。
- 在用户未确认时重构无关模块。
- 破坏已通过的三页面 MVP 流程。

## 12. 交付前检查清单

每次交付前检查：

- 是否保留小红书 MVP 首发范围。
- 是否保留 Creator/User/Platform 三 Agent。
- 是否保留默认单轮和深度模式多轮。
- 是否保留完整小红书输出字段。
- 是否保留评分范围 `0-100` 和概率范围 `0-1`。
- 是否保证高风险内容降权或淘汰。
- 是否运行相关测试或完整测试。
- 是否更新必要文档。
- 是否说明当前仍为模拟结果，而非真实投放预测。

## 13. 当前推荐基线

当前推荐验证命令：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests
```

最近一次完整基线为：

```text
152 passed
```

新增代码、测试或文档后，应重新运行完整测试，并以最新结果为准。
