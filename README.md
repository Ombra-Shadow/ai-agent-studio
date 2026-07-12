# AI Agent Studio

A comprehensive AI Agent System with multiple connectors, managers, and security features.

## Features

### Connectors
- **GitHubConnector** - GitHub API integration for repository management
- **BrowserConnector** - Web search via DuckDuckGo API
- **DatabaseConnector** - SQLite database operations

### Managers
- **ToolManager** - MCP Registry-based tool management
- **PermissionManager** - Tool permission control
- **FilePermission** - File-level access control

### Security
- **Sandbox** - Isolated command execution with path validation
- **Approval** - Interactive user approval system

### Agents
- **RecoveryAgent** - Error analysis and recovery steps
- **SelfChecker** - Result validation checks
- **AgentNetwork** - Inter-agent communication

### Models
- **User** - User account management
- **Project** - Project management with file tracking

### Marketplace
- **Plugin** - Extensible plugin system
- **Marketplace** - Plugin installation and management

## Installation

```bash
pip install -r requirements.txt
```

## API Usage

### Start the Flask API
```bash
python api/app.py
```

### Chat Endpoint
```bash
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Your message here"}'
```

### Health Check
```bash
curl http://localhost:5000/health
```

## Project Structure

```
ai-agent-studio/
├── connectors/          # External service connectors
├── managers/            # Tool and permission management
├── security/            # Sandbox and approval systems
├── agents/              # Core agent classes
├── models/              # Data models
├── marketplace/         # Plugin system
├── utils/               # Utility functions
├── api/                 # Flask API endpoints
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## License

MIT