"""AIAgent — the central orchestrator (api/app.py was importing this but it didn't exist).

Wires together every class (connectors, managers, security, agents) into
a working end-to-end chat interface.
"""
import os
import sys

from intent_classifier import IntentClassifier
from agents.recovery_agent import RecoveryAgent
from agents.self_checker import SelfChecker
from agents.agent_network import AgentNetwork
from connectors.browser_connector import BrowserConnector
from connectors.database_connector import DatabaseConnector
from managers.permission_manager import PermissionManager
from managers.file_permission import FilePermission
from managers.tool_manager import ToolManager
from managers.mcp_client import MCPClient, MCPToolAdapter
from managers.skill_manager import SkillManager
from marketplace.plugin import Marketplace
from security.sandbox import Sandbox
from security.approval import Approval


class AIAgent:
    def __init__(self, sandbox_folder="workspace", skills_folder=None):
        self.classifier = IntentClassifier()
        self.recovery = RecoveryAgent()
        self.self_checker = SelfChecker()
        self.network = AgentNetwork()
        self.marketplace = Marketplace()
        self.approval = Approval()
        self.sandbox = Sandbox(sandbox_folder)

        self.permissions = PermissionManager()
        self.file_permissions = FilePermission()
        self.tools = ToolManager(permission_manager=self.permissions)

        self.browser = BrowserConnector()
        self.database = DatabaseConnector()
        self.tools.add(self.browser)
        self.tools.add(self.database)

        self.github = None
        if os.getenv("GITHUB_TOKEN"):
            from connectors.github_connector import GitHubConnector
            self.github = GitHubConnector()
            self.tools.add(self.github)

        skills_dir = skills_folder or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "skills"
        )
        self.skills = SkillManager(skills_dir=skills_dir)
        self._mcp_clients = []

    def connect_mcp(self, command, args=None, name=None, env=None):
        """Connect to a real MCP server and register its tools."""
        client = MCPClient(command, args=args, name=name, env=env)
        client.connect()
        self._mcp_clients.append(client)
        registered = []
        for tool in client.tools:
            adapter = MCPToolAdapter(client, tool["name"])
            self.tools.add(adapter)
            registered.append(adapter.name)
        return registered

    def connect_mcp_demo(self):
        """Connect to the bundled demo MCP server."""
        demo_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "mcp_servers", "demo_server.py"
        )
        return self.connect_mcp(sys.executable, args=[demo_path], name="demo")

    def close(self):
        """Terminate connected MCP servers."""
        for client in self._mcp_clients:
            client.close()
        self._mcp_clients = []

    def chat(self, message: str):
        intent = self.classifier.detect(message)
        try:
            result = self._handle(intent, message)
        except Exception as e:
            return {
                "intent": intent,
                "result": None,
                "recovery": self.recovery.analyze(str(e)),
                "checks": self.self_checker.check(None),
            }
        if intent != "skill" and isinstance(result, dict):
            hint = self.skills.find_relevant(message)
            if hint:
                result = {**result, "skill_hint": hint}
        return {
            "intent": intent,
            "result": result,
            "checks": self.self_checker.check(result),
        }

    def _handle(self, intent, message):
        if intent == "browser":
            return self.tools.use("browser", "run", {"query": message})
        if intent == "github":
            if not self.github:
                return {"error": "GitHub not configured. Set GITHUB_TOKEN."}
            return {"repositories": self.github.repositories()}
        if intent == "database":
            return {"note": "Free-text DB access disabled for safety."}
        if intent == "sandbox":
            return {"note": "Free-text command execution disabled for safety."}
        if intent == "skill":
            return self._handle_skill(message)
        if intent == "recovery":
            return self.recovery.analyze(message)
        return {"reply": f"I heard: {message}"}

    def _handle_skill(self, message):
        text = message.strip()
        lowered = text.lower()
        if lowered.startswith(("create skill:", "add skill:", "teach skill:", "new skill:")):
            payload = text.split(":", 1)[1]
            parts = [p.strip() for p in payload.split("|")]
            if len(parts) < 2:
                return {"error": "Format: 'create skill: <name> | <description> | <instructions>'"}
            name, description = parts[0], parts[1]
            instructions = parts[2] if len(parts) > 2 else description
            return self.skills.create_skill(name, description, instructions)
        if lowered.startswith("delete skill:"):
            name = text.split(":", 1)[1].strip()
            return self.skills.delete_skill(name)
        if lowered.startswith(("show skill:", "get skill:")):
            name = text.split(":", 1)[1].strip()
            return self.skills.get_skill(name)
        if "list" in lowered or "what skills" in lowered or lowered in ("skills", "show skills"):
            return {"skills": self.skills.list_skills()}
        matched = self.skills.find_relevant(message)
        if matched:
            full = self.skills.get_skill(matched["name"])
            return {"matched_skill": full}
        return {
            "skills": self.skills.list_skills(),
            "note": "No specific skill matched. Teach a new one."
        }
