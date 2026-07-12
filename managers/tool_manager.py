from mcp_registry import MCPRegistry


class ToolManager:

    def __init__(self):
        self.registry = MCPRegistry()

    def add(self, tool):
        self.registry.register(tool.name, tool)

    def list_tools(self):
        return self.registry.available()

    def use(self, name, action, data):
        tool = self.registry.get(name)
        if not tool:
            return "Tool unavailable"
        return getattr(tool, action)(data)