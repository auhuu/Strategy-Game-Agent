# 本地运行说明

本文档说明如何在本地启动 AI Strategy Game Agent MVP，并复现当前测试结果。

## 1. 前置要求

- Python 3.8 或更高版本。
- Node.js 18 或更高版本。
- pnpm。当前仓库已包含 `pnpm-lock.yaml`，建议优先使用 pnpm。
- Windows PowerShell。本文命令以 PowerShell 为主。

MVP 默认使用 mock LLM，不需要真实 LLM API Key。Creator Agent 已支持 OpenAI、OpenRouter、Groq、Gemini、DeepSeek 和 Ollama，可通过环境变量开启，且不需要额外安装 OpenAI SDK。

## 2. 环境变量

1. 复制示例配置：

```powershell
Copy-Item .\.env.example .\.env
```

后端启动时会自动读取仓库根目录的 `.env`。如果你在 PowerShell 中手动设置了同名环境变量，PowerShell 中的值优先。

2. 开发期保持以下默认值即可：

```text
LLM_MOCK_ENABLED=true
LLM_PROVIDER=openai
DATABASE_URL=sqlite:///./data/app.db
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

如果本机 `8000` 被旧后端进程占用且无法释放，可以临时使用当前调试约定：

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
BACKEND_PORT=8001
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

3. 启用真实 Creator Agent 时填写：

```text
LLM_MOCK_ENABLED=false
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4.1
```

当前真实 LLM 只接入 Creator Agent。User Agent 和 Platform Agent 仍使用启发式实现，以保持评分和风险控制稳定。

真实 LLM 返回会先经过标准化层：兼容常见字段别名，过滤多余字段，并为可安全补齐的必填字段提供保守默认值。自动化测试默认强制 mock LLM，避免本地 `.env` 中真实 Key 误触发网络调用。

不要提交 `.env` 或真实密钥。

可选 Provider 配置：

```text
# OpenAI
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4.1

# OpenRouter
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=google/gemini-2.0-flash-exp:free

# Groq
LLM_PROVIDER=groq
GROQ_API_KEY=...
GROQ_MODEL=llama-3.1-8b-instant

# Gemini
LLM_PROVIDER=gemini
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-1.5-flash

# DeepSeek
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=...
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com

# Ollama 本地模型
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b
```

## 3. 后端启动

1. 创建并激活虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. 安装依赖：

```powershell
python -m pip install -r .\backend\requirements.txt
```

如果你已经安装过现有依赖，启用真实 Creator Agent 不需要因为 OpenAI SDK 额外运行 pip 安装。

3. 启动 FastAPI：

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

如果 `.env` 已切到 `BACKEND_PORT=8001`，使用：

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001
```

4. 验证健康检查：

```powershell
Invoke-RestMethod http://localhost:8000/health
```

当前本机 8001 调试端口可用时：

```powershell
Invoke-RestMethod http://127.0.0.1:8001/health
```

平台模板读取接口：

```powershell
Invoke-RestMethod http://localhost:8000/platform-templates/xiaohongshu
```

任务创建接口示例：

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/tasks -ContentType "application/json" -Body '{"content_goal":"帮我优化 AI 副业小红书内容，适合新手，不要标题党","platform":"xiaohongshu","user_profile":"auto","constraints":["真实","实用","避免承诺具体收益"],"mode":"single_round"}'
```

## 4. 数据库

开发期默认 SQLite，连接串为：

```text
sqlite:///./data/app.db
```

当前测试主要使用内存 SQLite。若需要创建本地迁移表，可运行：

```powershell
.\.venv\Scripts\python.exe -m alembic -c .\backend\alembic.ini upgrade head
```

本地/生产目标数据库为 PostgreSQL，后续部署时使用 `POSTGRES_DATABASE_URL`。

Redis/RQ 已预留配置，但 MVP 当前不需要启动 Redis。

## 5. 前端启动

1. 安装依赖：

```powershell
pnpm install
```

2. 启动 Next.js：

```powershell
pnpm dev
```

3. 打开页面：

```text
http://localhost:3000
```

MVP 页面：

- Chat 输入页：`http://localhost:3000`
- 任务结果页：提交首页表单后自动进入 `/runs/{taskId}`
- Mock 预览页：`http://localhost:3000/runs/local-preview`
- 深度模式 Mock 示例：`http://localhost:3000/runs/sample-deep-mode-run`
- 历史任务页：`http://localhost:3000/history`

当前首页提交会调用后端 `POST /tasks`，结果页会调用 `GET /tasks/{taskId}`，历史页会调用 `GET /tasks`。`localStorage` 仅用于缓存最近一次提交和任务结果，`src/lib/mock-run-result.ts` 仅作为示例任务与后端不可用时的 fallback。

## 6. 测试

运行完整测试：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests
```

当前任务 API 联调后的基准结果应以本地完整测试输出为准。最近一次完整基线为：

```text
152 passed
```

只跑后端测试：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests\backend
```

只跑前端静态/交互契约测试：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests\frontend
```

只跑端到端验收测试：

```powershell
.\.venv\Scripts\python.exe -m pytest .\tests\e2e
```

## 7. 查看历史任务

启动前端后访问：

```text
http://localhost:3000/history
```

历史页会优先展示后端 `GET /tasks` 返回的真实任务记录。若后端不可用，则展示 mock 示例任务。点击“查看详情”进入对应 `/runs/{taskId}` 结果页。

## 8. 常见问题

- `npm` 或 `node` 无法识别：请安装 Node.js 18+，或在当前终端加入 Node.js 路径后重试。
- 后端依赖安装失败：确认虚拟环境已激活，并能访问 Python 包索引。
- 前端无法访问后端：确认后端运行在 `.env` 中 `NEXT_PUBLIC_API_BASE_URL` 指向的地址，例如 `http://localhost:8000` 或 `http://127.0.0.1:8001`，且 `CORS_ALLOWED_ORIGINS` 同时包含实际打开前端页面的 Origin。
- 没有真实 LLM API Key：保持 `LLM_MOCK_ENABLED=true`，当前 MVP 流程和测试仍可运行。
- 开启真实 Creator Agent 后仍像模板输出：确认 `.env` 中 `LLM_MOCK_ENABLED=false`、`LLM_PROVIDER` 与对应 Provider 的 API Key 不为空，并重启后端服务。例如 DeepSeek 需要 `LLM_PROVIDER=deepseek` 和 `DEEPSEEK_API_KEY`。
- 提交时报 `Failed to fetch`，且后端日志出现 `OPTIONS /tasks 400`：这是 CORS 预检失败。确保 `CORS_ALLOWED_ORIGINS` 包含你实际访问的前端地址，例如 `http://127.0.0.1:3000`。
- DeepSeek 返回字段校验错误：当前已在标准化层兼容 `revision_revision_reason`、`risk_tips`、`publish_suggestion` 等常见字段别名，并过滤多余字段；修改后需重启后端。
