# 环境配置说明

## 当前阶段

本文档对应实施计划步骤 3：建立环境配置规范。当前只定义环境变量和示例配置，不初始化前端、后端或数据库代码。

## 配置文件

- `.env.example`：安全示例配置，可以提交到 Git。
- `.env`：本地真实配置，必须由开发者自行创建，不能提交到 Git。
- `.env.local`、`.env.development`、`.env.production`：如后续使用，也必须保持忽略状态。

后端启动时会自动读取仓库根目录的 `.env`。如果同名环境变量已经在 PowerShell 中设置，则优先使用 PowerShell 中的值，不会被 `.env` 覆盖。

## 必需变量

| 变量 | 说明 | MVP 默认 |
| --- | --- | --- |
| `APP_ENV` | 应用运行环境 | `development` |
| `APP_NAME` | 应用名称 | `ai-strategy-game-agent` |
| `NEXT_PUBLIC_API_BASE_URL` | 前端访问后端 API 的地址 | `http://localhost:8000` |
| `BACKEND_HOST` | 后端监听地址 | `127.0.0.1` |
| `BACKEND_PORT` | 后端监听端口 | `8000` |
| `CORS_ALLOWED_ORIGINS` | 允许访问后端的前端来源 | `http://localhost:3000` |
| `DATABASE_URL` | 开发期数据库地址 | `sqlite:///./data/app.db` |
| `LLM_PROVIDER` | 真实 Creator Agent 使用的模型平台 | `openai` |
| `OPENAI_MODEL` | OpenAI 模型名称 | `gpt-4.1` |
| `LLM_MOCK_ENABLED` | 是否启用 mock LLM | `true` |
| `DEFAULT_PLATFORM` | 默认平台 | `xiaohongshu` |
| `DEFAULT_MAX_ROUNDS` | 默认单轮模式轮数 | `1` |
| `DEEP_MODE_MAX_ROUNDS` | 深度模式最大轮数 | `3` |

## 可选或后置变量

| 变量 | 说明 |
| --- | --- |
| `OPENAI_API_KEY` | OpenAI API Key。mock 模式或非 OpenAI Provider 下可留空。 |
| `OPENROUTER_API_KEY` | OpenRouter API Key。 |
| `OPENROUTER_MODEL` | OpenRouter 模型名称。 |
| `GROQ_API_KEY` | Groq API Key。 |
| `GROQ_MODEL` | Groq 模型名称。 |
| `GEMINI_API_KEY` | Gemini API Key。 |
| `GEMINI_MODEL` | Gemini 模型名称。 |
| `DEEPSEEK_API_KEY` | DeepSeek API Key。 |
| `DEEPSEEK_MODEL` | DeepSeek 模型名称，默认可用 `deepseek-chat`。 |
| `DEEPSEEK_BASE_URL` | DeepSeek OpenAI-compatible 接口地址，默认 `https://api.deepseek.com`。 |
| `OLLAMA_BASE_URL` | Ollama 本地服务地址。 |
| `OLLAMA_MODEL` | Ollama 本地模型名称。 |
| `POSTGRES_DATABASE_URL` | PostgreSQL 目标部署连接串。 |
| `REDIS_URL` | 后续 Redis/RQ 异步队列连接地址。 |
| `RQ_DEFAULT_QUEUE` | 后续 RQ 默认队列名。 |

## 本地端口说明

默认后端端口是 `8000`。如果 Windows 本机存在无法结束的旧后端进程占用 `8000`，可以临时将本地 `.env` 改为：

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
BACKEND_PORT=8001
```

并使用 `--port 8001` 启动后端。前端和 CORS 应同时使用 `127.0.0.1` 或同时使用 `localhost`，避免浏览器 Origin 不一致导致 `OPTIONS /tasks` 返回 400。

## LLM Provider 说明

当前 Creator Agent 支持 `openai`、`openrouter`、`groq`、`gemini`、`deepseek` 和 `ollama`。DeepSeek 配置示例：

```text
LLM_MOCK_ENABLED=false
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=...
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

真实 LLM 输出会经过标准化层，以兼容字段别名、过滤多余字段并补齐可安全默认的必填字段。自动化测试默认强制使用 mock LLM，避免本地 `.env` 中真实 Key 触发网络调用。

## 安全要求

- 不要把真实 API Key 写入任何 Markdown 文档。
- 不要提交 `.env`、`.env.local`、`.env.development`、`.env.production`。
- `.env.example` 只能包含占位值或本地默认值。
- 开发阶段优先使用 `LLM_MOCK_ENABLED=true` 跑通流程、数据结构、评分引擎和测试。

## 验证清单

- `.env.example` 包含前端、后端、数据库、LLM、mock 开关和后续 Redis/RQ 预留变量。
- `.gitignore` 忽略真实环境文件，但保留 `.env.example`。
- 示例配置中不包含真实密钥。
- LLM Provider 和模型通过环境变量配置，不在代码或文档中写死为唯一不可变值。
