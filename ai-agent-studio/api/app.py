import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify
from agent import AIAgent

app = Flask(__name__)

try:
    from flask_cors import CORS
    CORS(app)
except ImportError:
    pass

agent = AIAgent()


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message")
    if not message or not isinstance(message, str):
        return jsonify({"error": "Request body must include a non-empty 'message' string"}), 400
    try:
        response = agent.chat(message)
        return jsonify(response)
    except Exception as e:
        return jsonify({"error": f"Internal error: {e}"}), 500


@app.route("/tools")
def tools():
    return jsonify({"tools": agent.tools.list_tools()})


@app.route("/tools/use", methods=["POST"])
def use_tool():
    data = request.get_json(silent=True) or {}
    tool_name = data.get("tool")
    action = data.get("action", "run")
    payload = data.get("data", {})
    if not tool_name:
        return jsonify({"error": "Request body must include 'tool'"}), 400
    return jsonify(agent.tools.use(tool_name, action, payload))


@app.route("/mcp/demo/connect", methods=["POST"])
def mcp_connect_demo():
    try:
        registered = agent.connect_mcp_demo()
        return jsonify({"connected": True, "tools": registered})
    except Exception as e:
        return jsonify({"connected": False, "error": str(e)}), 500


@app.route("/mcp/connect", methods=["POST"])
def mcp_connect():
    data = request.get_json(silent=True) or {}
    command = data.get("command")
    if not command:
        return jsonify({"error": "Request body must include 'command'"}), 400
    try:
        registered = agent.connect_mcp(command, args=data.get("args"), name=data.get("name"))
        return jsonify({"connected": True, "tools": registered})
    except Exception as e:
        return jsonify({"connected": False, "error": str(e)}), 500


@app.route("/skills")
def list_skills():
    return jsonify({"skills": agent.skills.list_skills()})


@app.route("/skills/<name>")
def get_skill(name):
    result = agent.skills.get_skill(name)
    status = 404 if "error" in result else 200
    return jsonify(result), status


@app.route("/skills", methods=["POST"])
def create_skill():
    data = request.get_json(silent=True) or {}
    result = agent.skills.create_skill(
        data.get("name"),
        data.get("description"),
        data.get("instructions"),
        uses=data.get("uses"),
    )
    status = 400 if "error" in result else 201
    return jsonify(result), status


@app.route("/skills/<name>", methods=["DELETE"])
def delete_skill(name):
    result = agent.skills.delete_skill(name)
    status = 404 if "error" in result else 200
    return jsonify(result), status


@app.route("/health")
def health():
    return jsonify({
        "status": "AI Agent Running",
        "github_configured": agent.github is not None,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
