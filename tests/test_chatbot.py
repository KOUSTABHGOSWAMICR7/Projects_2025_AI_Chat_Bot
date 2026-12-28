import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from app import MAX_LENGTH, app, bot
from chatbot import FALLBACK, load_intents
from train import evaluate


@pytest.fixture
def client():
    return app.test_client()


def test_most_new_phrases_are_understood():
    (right, total), _ = evaluate(bot)
    assert right / total >= 0.9


def test_unknown_topics_are_turned_down():
    _, (right, total) = evaluate(bot)
    assert right / total >= 0.9


@pytest.mark.parametrize("message", ["asdfgh", "???", "नमस्ते", "What is the weather in Delhi?"])
def test_the_bot_says_when_it_does_not_know(message):
    assert bot.reply(message) == FALLBACK


def test_every_topic_has_answers_and_is_in_the_trained_model():
    intents = load_intents()
    assert all(intent["responses"] for intent in intents)
    assert [intent["tag"] for intent in intents] == bot.tags


def test_the_time_is_part_of_the_answer():
    assert "It is" in bot.reply("What time is it?")


def test_the_page_opens(client):
    assert client.get("/").status_code == 200


def test_a_message_gets_an_answer(client):
    response = client.post("/get_response", json={"message": "What is Git?"})
    assert response.status_code == 200
    assert "history" in response.json["response"]


@pytest.mark.parametrize("body", [{}, {"message": ""}, {"message": 5}, ["hi"], {"message": "a" * (MAX_LENGTH + 1)}])
def test_bad_requests_are_refused(client, body):
    response = client.post("/get_response", json=body)
    assert response.status_code == 400
    assert response.json["error"]


def test_a_body_that_is_not_json_is_refused(client):
    assert client.post("/get_response", data="hello").status_code == 400
