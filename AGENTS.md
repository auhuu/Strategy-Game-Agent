# 仓库指南

## 项目结构与模块组织

本仓库当前是 AI Strategy Game Agent 项目的文档型仓库，主要用于沉淀产品需求、产品设计、技术选型和后续实现约定。

- `PRD.md`：产品需求文档，记录目标用户、MVP 范围、功能需求、验收标准和版本规划。
- `memory-bank/design-document.md`：产品设计文档，记录产品定位、核心机制、Agent 设计、流程、收益函数和系统架构。
- `memory-bank/tech-stack.md`：技术栈推荐文档，记录前端、后端、Agent 编排、数据库、队列和部署方案。
- `memory-bank/implementation-plan.md`：实施计划，记录 AI 开发者的分步执行指令和验证测试。
- `memory-bank/architecture.md`：架构记忆文档，记录实现后的系统结构、关键决策和模块关系。
- `memory-bank/progress.md`：进度记忆文档，记录阶段进展、已完成事项、阻塞点和下一步计划。
- `AGENTS.md`：贡献者与 Agent 协作指南，说明本仓库的编辑规范和工作约束。
- `.agents/`：本地 Agent 元数据或工作区配置。除非明确知道用途，否则不要修改。

后续如果加入代码，建议使用以下结构：

- `src/`：前端应用源码
- `backend/`：后端 API、Agent 编排和服务逻辑
- `tests/`：自动化测试
- `docs/`：补充产品、架构、接口文档
- `assets/`：图表、图片、导出视觉素材

## 构建、测试与开发命令

当前仓库没有构建系统，因为项目仍处于文档优先阶段。

常用本地检查命令：

- `Get-Content -LiteralPath .\PRD.md -Encoding utf8`：按 UTF-8 正确读取 PRD。
- `Get-Content -LiteralPath .\memory-bank\design-document.md -Encoding utf8`：按 UTF-8 正确读取产品设计文档。
- `Get-Content -LiteralPath .\memory-bank\tech-stack.md -Encoding utf8`：按 UTF-8 正确读取技术选型文档。
- `Get-Content -LiteralPath .\memory-bank\implementation-plan.md -Encoding utf8`：按 UTF-8 正确读取实施计划。
- `Get-ChildItem -Force`：查看仓库文件和隐藏目录。

后续加入代码后，应在此补充标准命令，例如 `npm test`、`npm run lint` 或 `python -m pytest`。

## 写作风格与命名规范

文档使用 Markdown。优先使用清晰标题、短段落和表格表达结构化信息。

文件命名规范：

- Markdown 文件默认使用小写 kebab-case，例如 `memory-bank/design-document.md` 和 `memory-bank/tech-stack.md`。
- `PRD.md` 和 `AGENTS.md` 使用大写命名，保持文档类型醒目。
- 文件名应能直接反映文档用途。

中文产品文档统一保存为 UTF-8。除非目标读者有明确要求，否则保持简体中文表达，不混用简繁术语。

## 测试与校验规范

当前没有自动化测试。修改文档后需要人工检查：

- Markdown 是否能正常渲染。
- 中文是否按 UTF-8 正确显示。
- 标题层级是否清晰。
- `PRD.md`、`memory-bank/design-document.md`、`memory-bank/tech-stack.md`、`memory-bank/implementation-plan.md` 对 MVP、V1、V2、V3 的产品边界是否一致。
- 小红书首发、三 Agent、默认单轮、深度模式多轮等已确认方向是否被保留。

后续开始实现代码后，测试文件应放在 `tests/`，并按被测行为命名，例如 `test_strategy_scoring.py` 或 `creator-agent.spec.ts`。

## 提交与 PR 规范

当前环境无法使用 `git` 命令，因此未能检查已有提交历史。建议使用简洁的 conventional commit 风格：

- `docs: update product requirements`
- `docs: refine agent design`
- `feat: add platform evaluation template`
- `fix: clarify MVP agent flow`

PR 应包含：

- 修改内容摘要
- 修改原因
- 影响的文档范围
- 涉及格式变化时提供渲染预览或截图
- 如有相关需求、问题或决策记录，应一并链接

## Agent 协作说明

编辑核心文档前，应先阅读相关上下游文档：

- 修改需求范围时，优先更新 `PRD.md`，再同步 `memory-bank/design-document.md` 和 `memory-bank/implementation-plan.md`。
- 修改产品机制、Agent 流程或评分逻辑时，优先更新 `memory-bank/design-document.md`，再检查 `PRD.md` 的验收标准是否需要调整。
- 修改技术实现、目录结构或基础设施时，优先更新 `memory-bank/tech-stack.md`，再检查 `memory-bank/implementation-plan.md` 是否需要同步。

必须保持已确认的产品方向：MVP 聚焦小红书平台，采用 Creator/User/Platform 三 Agent，用户可指定画像且系统可自动检测画像，系统自动判定优化对象，默认单轮评估，深度模式支持多轮博弈，最终输出完整内容、策略标签和修改理由。

## 重要提示

- 写任何代码前，必须完整阅读 `memory-bank/architecture.md`。
- 写任何代码前，必须完整阅读 `memory-bank/design-document.md`。
- 每完成一个重大功能或里程碑后，必须更新 `memory-bank/architecture.md` 和 `memory-bank/progress.md`。
