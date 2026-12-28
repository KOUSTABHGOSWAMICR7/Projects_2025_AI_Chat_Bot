"""Trains the network on intents.json and saves it. Run this after changing intents.json."""

import json

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from chatbot import (FALLBACK, FOLDER, MODEL_PATH, Chatbot, ChatbotModel, bag_of_words,
                     load_intents, tokenize)

TEST_PHRASES_PATH = FOLDER / "tests" / "unseen_phrases.json"


def train(intents, epochs=150, batch_size=8, learning_rate=0.001, seed=42):
    torch.manual_seed(seed)  # the same data always gives the same model

    documents = [(tokenize(pattern), intent["tag"]) for intent in intents for pattern in intent["patterns"]]
    vocabulary = sorted({word for words, _ in documents for word in words})
    tags = [intent["tag"] for intent in intents]

    inputs = torch.tensor([bag_of_words(words, vocabulary) for words, _ in documents])
    targets = torch.tensor([tags.index(tag) for _, tag in documents])
    loader = DataLoader(TensorDataset(inputs, targets), batch_size=batch_size, shuffle=True)

    model = ChatbotModel(len(vocabulary), len(tags))
    loss_function = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)

    model.train()
    for epoch in range(1, epochs + 1):
        total = 0.0
        for batch_inputs, batch_targets in loader:
            optimizer.zero_grad()
            loss = loss_function(model(batch_inputs), batch_targets)
            loss.backward()
            optimizer.step()
            total += loss.item()
        if epoch % 25 == 0:
            print(f"Epoch {epoch}: loss {total / len(loader):.4f}")

    return Chatbot(model, vocabulary, tags, intents)


def evaluate(bot):
    """Checks the bot on phrases it was never trained on. Returns (right, total) for known and unknown topics."""
    with open(TEST_PHRASES_PATH, encoding="utf-8") as file:
        phrases = json.load(file)

    def answered_as(message):
        tag, _ = bot.classify(message)
        return None if bot.reply(message) == FALLBACK else tag

    known = [(message, tag) for tag, messages in phrases["known"].items() for message in messages]
    known_right = 0
    for message, tag in known:
        given = answered_as(message)
        known_right += given == tag
        if given != tag:
            print(f"  missed: {message!r} is {tag}, bot said {given or 'I do not know'}")

    unknown_right = 0
    for message in phrases["unknown"]:
        given = answered_as(message)
        unknown_right += given is None
        if given:
            print(f"  should not know: {message!r}, bot said {given}")

    return (known_right, len(known)), (unknown_right, len(phrases["unknown"]))


if __name__ == "__main__":
    chatbot = train(load_intents())
    chatbot.save()
    print(f"Saved {MODEL_PATH.name}")

    known, unknown = evaluate(chatbot)
    print(f"New phrases answered correctly: {known[0]} of {known[1]}")
    print(f"Unknown topics turned down: {unknown[0]} of {unknown[1]}")
