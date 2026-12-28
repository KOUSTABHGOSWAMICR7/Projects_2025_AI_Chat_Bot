"""The website. Start it with: python app.py"""

import os

from flask import Flask, jsonify, render_template, request

from actions import ACTIONS
from chatbot import Chatbot

MAX_LENGTH = 300

app = Flask(__name__)
bot = Chatbot.load(actions=ACTIONS)


@app.get("/")
def home():
    return render_template("index.html", max_length=MAX_LENGTH)


@app.post("/get_response")
def get_response():
    data = request.get_json(silent=True)
    message = data.get("message") if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip():
        return jsonify(error="Please type a message."), 400
    if len(message) > MAX_LENGTH:
        return jsonify(error=f"Please keep it under {MAX_LENGTH} characters."), 400
    return jsonify(response=bot.reply(message))


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", 5000)))
