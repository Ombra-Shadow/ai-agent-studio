# AI Agent Studio

A complete AI agent system with:
- Real MCP (Model Context Protocol) client
- File-backed teachable skills system
- Pluggable connectors (GitHub, Web Search, Database)
- Permissioned tool access
- Sandboxed command execution
- Flask API + demo UI

## What's Fixed

✅ `agent.py` added (was causing immediate ImportError)
✅ Real MCP client implementation with stdio JSON-RPC
✅ File-backed skills you can teach at runtime
✅ Path traversal protection
✅ Proper error handling everywhere
✅ Permission enforcement on tools
✅ Regex-based dangerous command blocking
✅ Real subprocess MCP demo server
✅ Full test coverage
✅ Docker support

## Quick Start

```bash
pip install -r requirements.txt
python api/app.py
```

Open `index.html` in a browser to use the demo UI.

## Real MCP

Connect to any MCP server:
```bash
curl -X POST http://localhost:5000/mcp/demo/connect
curl -X POST http://localhost:5000/mcp/connect \
  -H "Content-Type: application/json" \
  -d '{"command": "python", "args": ["path/to/server.py"]}'
```

## Teachable Skills

Via chat or REST:
```bash
curl -X POST http://localhost:5000/skills \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Weather Lookup",
    "description": "Look up weather",
    "instructions": "Use browser search...",
    "uses": ["browser"]
  }'
```

## Tests

```bash
pytest tests -v
```

All tests are real — no mocks for MCP, skills, or file I/O.
