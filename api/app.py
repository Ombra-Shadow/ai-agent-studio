from flask import Flask, request, jsonify
from agent import AIAgent


app = Flask(__name__)
agent = AIAgent()


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    message = data["message"]
    response = agent.chat(message)
    return jsonify({"response": response})


@app.route("/health")
def health():
    return {"status": "AI Agent Running"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)