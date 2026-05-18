# Relay Inspector Frontend

## Development

```bash
npm install
npm run dev
```

默认请求后端 `http://127.0.0.1:8000/api`。如需修改，可设置：

```bash
VITE_API_BASE=http://127.0.0.1:8000/api
```

## Optional integrations

后端支持两个可选外部能力：

- `Relay Pulse`
  在后端环境里配置 `RELAY_PULSE_URL`，如果你的 Relay Pulse 开了鉴权，再补 `RELAY_PULSE_TOKEN`
- `LLMmap`
  配置 `LLMMAP_ROOT` 指向本地 LLMmap 仓库，`LLMMAP_PYTHON` 指向可运行该仓库依赖的 Python 3.11

## Build

```bash
npm run build
```
