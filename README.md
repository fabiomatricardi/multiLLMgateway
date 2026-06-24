# freeGateway

**OpenAI-compatible LLM Gateway** — a standalone Windows application that proxies any OpenAI API client to multiple LLM providers (NVIDIA, Gemini, GLM) with model overrides.

Point any OpenAI-compatible tool (Open WebUI, Cursor, continue.dev, custom scripts) to `http://localhost:11434/v1` and switch between providers from a clean web UI.

---

## Architecture

```
┌──────────────────────────────────────────────────┐
│                   freeGateway                    │
│                                                  │
│  ┌──────────────┐         ┌──────────────────┐   │
│  │  UI Server   │         │  Proxy Server    │   │
│  │  :8001       │  reads  │  :11434          │   │
│  │  Vue SPA     │◄───────►│  /v1/chat/...   │   │
│  │  Config API  │ config  │  /v1/models      │   │
│  └──────────────┘  .json  └────────┬─────────┘   │
│                                     │             │
└─────────────────────────────────────┼─────────────┘
                                      │ model override
                                      ▼
               ┌─────────────────────────────┐
               │  Upstream Provider           │
               │  (NVIDIA / Gemini / GLM)     │
               └─────────────────────────────┘
```

| Port | Service | Purpose |
|------|---------|---------|
| `8001` | FastAPI + Vue UI | Configuration UI, connection management |
| `11434` | OpenAI-compatible proxy | Receives API calls, overrides model, forwards to provider |

---

## Features

- **3 pre-configured providers** — NVIDIA, Gemini (Google), GLM (Zhipu AI) — all OpenAI API compatible
- **Model override** — intercepts any incoming request and replaces the `model` field with your selected model
- **Streaming passthrough** — SSE streaming works end-to-end from upstream to client
- **Connection testing** — test each provider with a single click (calls `/v1/models`)
- **Persistent config** — all settings saved to `config.json`
- **Dark theme UI** — clean Vue 3 SPA with PrimeIcons
- **Standalone EXE** — build with PyInstaller for Windows (no Python required to run)

---

## Quick Start (Development)

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (Python package manager)
- Node.js 18+

### Setup & Run

```bash
# Install Python dependencies
uv sync

# Install frontend dependencies
cd frontend && npm install && cd ..

# Start the application
uv run python -m backend.main
```

The UI opens at [http://localhost:8001](http://localhost:8001).

For development with hot-reload on the frontend, run these in **two terminals**:

```bash
# Terminal 1: backend
uv run python -m backend.main

# Terminal 2: frontend (hot-reload on :5173)
cd frontend && npm run dev
```

---

## Build Standalone EXE

```bash
build.bat
```

This produces `dist/freeGateway.exe` — a single-file Windows executable with no Python dependency.

> **Note:** The first-time build may trigger Windows Defender SmartScreen. Click "More info" → "Run anyway". This is because the binary is unsigned.

---

## Usage

### 1. Configure Providers

Open the UI at [http://localhost:8001](http://localhost:8001):

1. Go to **Connections**
2. For each provider (NVIDIA, Gemini, GLM), enter your API key
3. Click **Test Connection** to verify
4. Click **Select** on the provider you want to use
5. Click **Save Config**

### 2. Start the Gateway

1. Go to **Gateway**
2. Click **Start Gateway**
3. The proxy is now live on `http://localhost:11434/v1`

### 3. Use with Any OpenAI Client

```bash
# curl
curl http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Hello!"}],
    "stream": true
  }'
```

The `model` field is automatically replaced with your configured model before forwarding to the provider.

#### Open WebUI

Set the OpenAI base URL to `http://localhost:11434/v1` with any API key (the gateway does not validate it).

#### Cursor / continue.dev

Set the API endpoint to `http://localhost:11434/v1` with any API key.

---

## Default Providers

| Provider | Base URL | Default Models |
|----------|----------|----------------|
| **NVIDIA** | `https://integrate.api.nvidia.com/v1` | `nvidia/llama-3.1-nemotron-70b-instruct`, `nvidia/llama-3.1-nemotron-ultra-253b-v1`, `nvidia/nemotron-4-340b-instruct` |
| **Gemini** | `https://generativelanguage.googleapis.com/v1beta/openai/` | `gemini-2.0-flash`, `gemini-2.0-pro`, `gemini-2.5-flash-preview-04-17` |
| **GLM** | `https://open.bigmodel.cn/api/paas/v4` | `glm-4-plus`, `glm-4-flash`, `glm-4-air`, `glm-4-long` |

All settings — base URLs, API keys, and model lists — are fully editable from the UI.

---

## FAQ

**Q: Can I add more providers?**  
A: Yes. Go to Connections → edit the base URL and models for any slot, or update `backend/services/config.py` to add new defaults.

**Q: Does the gateway authenticate incoming requests?**  
A: No — it passes any API key through to the upstream. This is intentional so any OpenAI client works without modification.

**Q: Can I run this on Linux/macOS?**  
A: The Python backend is cross-platform. Only the `build.bat` and PyInstaller config are Windows-specific.

---

## License

MIT License — see [LICENSE](LICENSE).

Copyright (c) 2026 fabio matricardi — fabio.matricardi@gmail.com
