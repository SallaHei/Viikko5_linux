import os
import secrets

import pymysql
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"


def get_db_connection():
    return pymysql.connect(
        unix_socket="/run/mysqld/mysqld.sock",
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def get_ai_reply(user_message, session_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT role, message
                FROM chat_history
                WHERE session_id = %s
                ORDER BY id DESC
                LIMIT 10
                """,
                (session_id,),
            )
            previous_messages = cursor.fetchall()
    finally:
        connection.close()

    messages = [
        {
            "role": "system",
            "content": (
                "You are a knowledgeable, helpful, and precise AI assistant. "
                "Always answer in clear, natural English unless the user requests another language. "
                "Give technically accurate and well-structured answers. "
                "Explain difficult concepts in simple terms. "
                "Use concrete examples relevant to the user's question. "
                "If the user requests three examples, provide exactly three. "
                "Never invent facts. If you do not know something, say so. "
                "Avoid repetition and answer the user's latest question directly."
            ),
        }
    ]

    for item in reversed(previous_messages):
        messages.append({
            "role": item["role"],
            "content": item["message"],
        })

    messages.append({
        "role": "user",
        "content": user_message,
    })

    response = requests.post(
        "http://127.0.0.1:11434/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "options": {"num_predict": 180},
        },
        timeout=120,
    )

    response.raise_for_status()
    return response.json()["message"]["content"].strip()

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "application": "Viikko 5 AI Chat",
        "commit": os.getenv("GIT_COMMIT_SHA", "unknown")
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data or not data.get("message"):
        return jsonify({"error": "Viesti puuttuu"}), 400

    user_message = data["message"].strip()

    if not user_message:
        return jsonify({"error": "Viesti puuttuu"}), 400

    if "chat_session_id" not in session:
        session["chat_session_id"] = secrets.token_hex(32)

    session_id = session["chat_session_id"]

    try:
        assistant_reply = get_ai_reply(user_message, session_id)

        connection = get_db_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO chat_history
                    (session_id, role, message)
                    VALUES (%s, %s, %s), (%s, %s, %s)
                    """,
                    (
                        session_id, "user", user_message,
                        session_id, "assistant", assistant_reply,
                    ),
                )
            connection.commit()
        finally:
            connection.close()

        return jsonify({"reply": assistant_reply})

    except requests.RequestException:
        app.logger.exception("Ollama-yhteys epäonnistui")
        return jsonify({
            "error": "Tekoälypalveluun ei saatu yhteyttä."
        }), 503

    except Exception:
        app.logger.exception("Chat-viestin käsittely epäonnistui")
        return jsonify({
            "error": "Viestin käsittely epäonnistui."
        }), 500


@app.route("/history")
def history():
    if "chat_session_id" not in session:
        return jsonify({"messages": []})

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT role, message, created_at
                FROM chat_history
                WHERE session_id = %s
                ORDER BY id ASC
                """,
                (session["chat_session_id"],),
            )
            messages = cursor.fetchall()
    finally:
        connection.close()

    return jsonify({"messages": messages})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8001)      
