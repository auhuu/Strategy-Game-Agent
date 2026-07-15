# AI Strategy Game Agent 技术栈推荐

## 1. 选型原则

本项目的 MVP 聚焦小红书平台，采用 Creator/User/Platform 三 Agent，默认单轮评估，深度模式支持 2 到 3 轮博弈。技术栈应优先满足以下目标：

- 简单：减少框架复杂度，便于快速验证产品闭环。
- 健壮：支持结构化输出、任务记录、错误重试和后续扩展。
- 可扩展：平台评估规则、Agent Prompt、评分权重可以独立调整。
- 可观测：每次 Agent 决策、评分和策略调整都能被记录和复盘。

## 2. 推荐技术栈总览

| 层级 | 推荐技术 | 说明 |
| --- | --- | --- |
| 前端 | Next.js + React + TypeScript | 同时支持 Chat UI、结果看板和后续可视化页面 |
| UI 组件 | Tailwind CSS + shadcn/ui | 简洁、稳定，适合快速搭建产品型后台界面 |
| 后端 API | FastAPI + Python | 适合 Agent 编排、评分计算和结构化数据处理 |
| Agent 编排 | LangGraph | 适合多 Agent、多轮状态流和可控的博弈流程 |
| LLM 接入 | 统一 LLM Provider 接口 | Creator Agent 当前支持 OpenAI、OpenRouter、Groq、Gemini、DeepSeek 和 Ollama；后续可扩展到 User/Platform |
| 数据库 | SQLite（开发期）+ PostgreSQL（部署目标） | 开发期快速跑通，本地/生产部署使用 PostgreSQL |
| 缓存/队列 | Redis + RQ（后置） | MVP 预留异步状态，后续支持深度模式异步执行 |
| ORM/迁移 | SQLAlchemy + Alembic | 稳定成熟，方便维护数据模型和迁移 |
| 数据校验 | Pydantic | 约束 Agent 输入输出，降低 LLM 输出不稳定风险 |
| 可视化 | Recharts | 展示三方评分、轮次变化和策略收敛过程 |
| 部署 | Docker Compose | MVP 阶段足够简单，方便本地和服务器部署 |

## 3. 前端推荐

### 3.1 Next.js + React + TypeScript

推荐使用 Next.js 作为前端框架。项目需要 Chat Agent 入口、内容版本对比、评分表格、策略路径和可视化结果，React 组件化能力适合拆分这些界面。

建议页面：

- `/`：Chat 输入与任务创建
- `/runs/[id]`：单次博弈结果详情
- `/history`：历史任务列表
- `/settings/platforms`：平台评估模板配置

### 3.2 Tailwind CSS + shadcn/ui

该组合适合快速搭建清晰、克制的工具型界面。MVP 不建议自研复杂设计系统。

适合组件：

- 输入框：内容目标、平台、用户画像、约束条件
- Tabs：版本对比、Agent 评分、策略路径、日志
- Table：候选内容版本和评分明细
- Badge：策略标签、风险等级、收敛状态
- Dialog：深度模式确认、评分规则说明

## 4. 后端推荐

### 4.1 FastAPI

推荐 FastAPI 作为后端服务。原因是它与 Python Agent 生态兼容好，天然支持 Pydantic 数据校验，也方便提供结构化 API。

核心 API 示例：

```text
POST /api/runs
GET /api/runs/{run_id}
POST /api/runs/{run_id}/deep-mode
GET /api/platform-templates
PUT /api/platform-templates/{platform}
```

### 4.2 Pydantic

所有 Agent 的输入输出都应使用 Pydantic Schema 约束，避免 LLM 输出字段缺失、类型错误或评分不可计算。真实 LLM 输出进入 Schema 前应经过标准化层，兼容字段别名、过滤多余字段，并为可安全补齐的必填字段提供保守默认值。

典型对象：

- `ContentBrief`
- `ContentCandidate`
- `UserSimulationResult`
- `PlatformEvaluationResult`
- `AgentRoundResult`
- `FinalRecommendation`

## 5. Agent 编排推荐

### 5.1 LangGraph

推荐使用 LangGraph 而不是手写复杂流程。原因是本产品天然是状态流：

```text
TaskParser
  -> CreatorAgent
  -> UserAgent
  -> PlatformAgent
  -> ScoringEngine
  -> StrategyOptimizer
  -> FinalReporter
```

默认单轮模式只执行一轮；深度模式基于 `max_rounds` 和收敛条件循环执行。

### 5.2 Agent 设计方式

建议不要把所有 Agent 写成一个大 Prompt，而是拆成独立节点：

- `Task Parser`：解析目标、平台、内容类型、用户画像和约束。
- `Optimization Detector`：判断优先优化选题、标题、开头、结构还是完整正文。
- `Creator Agent`：生成完整内容、策略标签和修改理由。
- `User Agent`：按指定或自动检测画像模拟点击、停留、信任和兴趣。
- `Platform Agent`：按平台模板进行专属评估。
- `Scoring Engine`：计算 Creator/User/Platform 与综合分。
- `Strategy Optimizer`：决定是否进入下一轮，并生成调整指令。

## 6. 数据库与存储

### 6.1 SQLite + PostgreSQL

开发期允许使用 SQLite 快速跑通流程，降低本地启动成本。本地/生产部署目标使用 PostgreSQL，以支撑结构化记录、后续分析和多人协作。

代码层必须使用 SQLAlchemy + Alembic，避免绑定单一数据库实现，降低 SQLite 到 PostgreSQL 的迁移成本。

建议核心表：

| 表名 | 用途 |
| --- | --- |
| `runs` | 一次用户任务或博弈运行 |
| `content_candidates` | 每轮生成的内容版本 |
| `agent_evaluations` | User/Platform/Creator 的评分和理由 |
| `game_rounds` | 每轮收益、冲突和收敛状态 |
| `platform_templates` | 小红书及后续平台的评估规则 |
| `user_personas` | 用户画像配置 |

### 6.2 Redis + RQ

默认单轮必须同步返回。深度模式第一版也可以同步执行，但接口和数据模型需要预留异步任务状态。Redis + RQ 作为后续能力接入，用于降低深度模式等待时间。

适用场景：

- 深度模式多轮 Agent 调用异步化
- LLM 调用重试、超时控制和供应商返回结构漂移兜底
- 任务状态缓存
- 防止重复提交

## 7. 平台评估模板设计

用户要求不同平台进行专属评估，并方便后续修改。因此平台规则不应写死在代码里。

推荐把平台规则保存为数据库配置或 YAML 文件，MVP 先内置小红书模板。

示例结构：

```yaml
platform: xiaohongshu
dimensions:
  content_quality: 0.25
  title_attraction: 0.20
  user_value: 0.25
  interaction_potential: 0.15
  risk_control: 0.15
risk_rules:
  - exaggerated_income_claim
  - clickbait_title
  - excessive_marketing
  - unverifiable_result
```

后续新增抖音、公众号、B2B 内容时，只需增加平台模板和对应 Prompt 片段。

## 8. 项目目录建议

```text
src/
  app/                  # Next.js 前端
  components/           # UI 组件
  charts/               # 评分和收敛可视化
backend/
  app/
    api/                # FastAPI 路由
    agents/             # 各 Agent 节点
    graphs/             # LangGraph 流程定义
    schemas/            # Pydantic 数据结构
    services/           # 评分、平台模板、任务服务
    models/             # SQLAlchemy 模型
    prompts/            # Agent Prompt 模板
    templates/platforms/ # 平台评估模板
tests/
docs/
```

## 9. MVP 实现优先级

### 第一阶段：可用闭环

- Chat 输入
- 用户画像选择与自动检测
- 小红书平台模板
- Creator/User/Platform 三 Agent 单轮执行
- 自动判断优化对象
- 输出完整内容、策略标签、评分和修改理由
- 保存运行记录

### 第二阶段：深度模式

- 多轮博弈
- 收敛判断
- 预留异步任务状态
- 每轮策略路径展示
- 历史最高分版本保留

### 第三阶段：平台扩展

- 平台模板管理页面
- 新增平台规则配置
- 评分权重可视化调整
- 真实投放数据回流接口

## 10. 不推荐的复杂方案

MVP 阶段不建议引入以下方案：

- 微服务架构：当前模块边界还在探索期，单体更快。
- Kubernetes：部署复杂度过高，Docker Compose 足够。
- 自研 Agent 框架：LangGraph 已能覆盖状态流和多轮编排。
- 复杂向量数据库：初期没有强 RAG 需求，PostgreSQL 先足够。
- 复杂多模型路由系统：先通过统一 Provider 接口接入少量模型，提高稳定性后再考虑成本优化。

## 11. 最终推荐

建议采用：

```text
Next.js + TypeScript + Tailwind CSS + shadcn/ui
FastAPI + Python + Pydantic
LangGraph + 统一 LLM Provider（OpenAI / OpenRouter / Groq / Gemini / DeepSeek / Ollama）
SQLite（开发期）+ PostgreSQL（部署目标）
Redis/RQ（后续异步队列）
Docker Compose
```

这套技术栈足够简单，能快速完成小红书 MVP；同时又保留了平台模板、Agent 节点、多轮博弈、任务记录、异步队列和后续数据回流的扩展空间。
