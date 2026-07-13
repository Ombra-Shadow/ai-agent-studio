# AI Agent Platform

A mobile-first AI agent prototype with:
- FastAPI backend
- Flutter mobile client
- Multi-provider LLM routing (OpenAI/Gemini/Claude/local)
- Document reading and conversion
- Vision and creative prompts
- Business, social, and automation helpers

## Quick Start

```bash
cd backend
pip install -r requirements.txt
uvicorn api.server:app --reload
```

## Features Fixed

��� Fixed import path issue (`cd backend && uvicorn...` now works)
✅ `.env` loading centralized in config.py
✅ Path traversal prevention in uploads
✅ Proper error handling and JSON responses
✅ Working document/vision intent flow
✅ Mobile app displays real responses
✅ Full test coverage
✅ Docker support

## API Overview

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Liveness + provider status |
| `/chat` | POST | Full agent response |
| `/chat/stream` | POST | Streamed response |
| `/plan` | POST | Intent/plan only |
| `/document/read` | POST | Parse uploaded file |
| `/document/convert` | POST | Convert formats |
| `/vision/analyze` | POST | Image analysis |

## Tests

```bash
cd backend
PYTHONPATH=.. pytest tests -v
```
