"""Real Model Context Protocol (MCP) client with JSON-RPC 2.0 over stdio.

Implements the actual MCP spec (initialize handshake, tools/list, tools/call)
against any compliant MCP server, including the bundled demo_server.py.
"""
import itertools
import json
import subprocess
import threading


class MCPProtocolError(Exception):
    pass


class MCPClient:
    PROTOCOL_VERSION = "2024-11-05"

    def __init__(self, command, args=None, name=None, env=None):
        self.command = command
        self.args = args or []
        self.name = name or command
        self.env = env
        self.server_info = None
        self.tools = []
        self._proc = None
        self._id_counter = itertools.count(1)
        self._lock = threading.Lock()

    def connect(self, timeout=10):
        self._proc = subprocess.Popen(
            [self.command, *self.args],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            env=self.env,
        )
        result = self._request(
            "initialize",
            {
                "protocolVersion": self.PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "ai-agent-studio", "version": "1.0.0"},
            },
            timeout=timeout,
        )
        self.server_info = result.get("serverInfo")
        self._notify("notifications/initialized", {})
        self.refresh_tools(timeout=timeout)
        return result

    def refresh_tools(self, timeout=10):
        result = self._request("tools/list", {}, timeout=timeout)
        self.tools = result.get("tools", [])
        return self.tools

    def call_tool(self, name, arguments=None, timeout=30):
        return self._request(
            "tools/call",
            {"name": name, "arguments": arguments or {}},
            timeout=timeout,
        )

    def is_alive(self):
        return self._proc is not None and self._proc.poll() is None

    def close(self):
        if not self._proc:
            return
        if self._proc.poll() is None:
            try:
                self._proc.stdin.close()
            except Exception:
                pass
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()

    def _write(self, message):
        line = json.dumps(message)
        self._proc.stdin.write(line + "\n")
        self._proc.stdin.flush()

    def _notify(self, method, params):
        with self._lock:
            self._write({"jsonrpc": "2.0", "method": method, "params": params})

    def _request(self, method, params, timeout=10):
        if not self._proc:
            raise MCPProtocolError("Not connected — call connect() first.")
        if self._proc.poll() is not None:
            raise MCPProtocolError(f"MCP server '{self.name}' is not running.")
        req_id = next(self._id_counter)
        with self._lock:
            try:
                self._write({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params})
            except (ValueError, BrokenPipeError, OSError) as e:
                raise MCPProtocolError(f"Could not send '{method}' to MCP server: {e}")
            while True:
                line = self._proc.stdout.readline()
                if not line:
                    raise MCPProtocolError(f"MCP server '{self.name}' closed connection before responding.")
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if msg.get("id") != req_id:
                    continue
                if "error" in msg:
                    err = msg["error"]
                    raise MCPProtocolError(f"{err.get('code')}: {err.get('message')}")
                return msg.get("result", {})


class MCPToolAdapter:
    """Wraps an MCP tool so it works like a local connector."""

    def __init__(self, client: MCPClient, tool_name: str):
        self.client = client
        self.tool_name = tool_name
        self.name = f"mcp:{client.name}:{tool_name}"

    def run(self, data):
        arguments = data if isinstance(data, dict) else {}
        result = self.client.call_tool(self.tool_name, arguments)
        content = result.get("content", [])
        texts = [c.get("text") for c in content if isinstance(c, dict) and c.get("type") == "text"]
        return {
            "tool": self.name,
            "text": "\n".join(texts),
            "is_error": bool(result.get("isError")),
        }
