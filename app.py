from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "application": "Viikko 5 AI Chat"
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data or not data.get("message"):
        return jsonify({"error": "Viesti puuttuu"}), 400

    user_message = data["message"]

    return jsonify({
        "reply": f"Sain viestisi: {user_message}"
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8001)
