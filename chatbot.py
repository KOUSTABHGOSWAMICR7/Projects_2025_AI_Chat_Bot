"""The chatbot: turns a message into numbers, asks the neural network what it is about, and answers."""

import json
import random
import re
from pathlib import Path

import torch
from nltk.stem import PorterStemmer
from torch import nn

FOLDER = Path(__file__).parent
INTENTS_PATH = FOLDER / "intents.json"
MODEL_PATH = FOLDER / "chatbot_model.pth"

# The bot only answers when the network is at least this sure.
MIN_CONFIDENCE = 0.6
FALLBACK = "Sorry, I don't know about that yet. Try asking about programming, Python, Java, Git, databases or APIs."

# Words that say nothing about the topic of a message.
COMMON_WORDS = """
a able about actually again all also am an and any anything are at be been but by can could did do
does else even exactly for from get give going has have here how i if im in is it its just lately
like me mean meant more much my now of ok okay on one or other please really should so some
something still sure tell that the their them then there these they thing this to too use used very
want was way we well were what when where which who whom whose why will with would you your
""".split()

_stemmer = PorterStemmer()


def tokenize(text):
    """Splits a message into word stems, so 'coding' and 'code' count as the same word."""
    words = re.findall(r"[a-z0-9+#]+", text.lower().replace("'", ""))
    return [_stemmer.stem(word) for word in words]


def load_intents(path=INTENTS_PATH):
    with open(path, encoding="utf-8") as file:
        return json.load(file)["intents"]


_common_stems = set(tokenize(" ".join(COMMON_WORDS)))


class ChatbotModel(nn.Module):
    """Two hidden layers. The output has one score for each topic."""

    def __init__(self, input_size, output_size):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(input_size, 128), nn.ReLU(), nn.Dropout(0.5),
            nn.Linear(128, 64), nn.ReLU(), nn.Dropout(0.5),
            nn.Linear(64, output_size),
        )

    def forward(self, x):
        return self.layers(x)


class Chatbot:
    def __init__(self, model, vocabulary, tags, intents, actions=None):
        self.model = model.eval()
        self.vocabulary = vocabulary
        self.tags = tags
        self.responses = {intent["tag"]: intent["responses"] for intent in intents}
        self.actions = actions or {}

    @classmethod
    def load(cls, model_path=MODEL_PATH, intents_path=INTENTS_PATH, actions=None):
        """The vocabulary is saved with the model, so editing intents.json cannot break a trained model."""
        saved = torch.load(model_path, weights_only=True)
        model = ChatbotModel(len(saved["vocabulary"]), len(saved["tags"]))
        model.load_state_dict(saved["weights"])
        return cls(model, saved["vocabulary"], saved["tags"], load_intents(intents_path), actions)

    def save(self, path=MODEL_PATH):
        torch.save({
            "weights": self.model.state_dict(),
            "vocabulary": self.vocabulary,
            "tags": self.tags,
        }, path)

    def classify(self, message):
        """Returns the most likely topic and how sure the network is, from 0 to 1."""
        words = set(tokenize(message))
        topic_words = words - _common_stems
        known = topic_words & set(self.vocabulary)
        # "What is the weather" looks a lot like "What is Python" to the network, because it cannot
        # see the word it has never met. So stop here when most of the telling words are new.
        if not words or len(known) < len(topic_words) / 2:
            return None, 0.0
        bag = bag_of_words(words, self.vocabulary)
        with torch.no_grad():
            scores = self.model(torch.tensor([bag]))
        confidence, index = torch.softmax(scores, dim=1).max(dim=1)
        return self.tags[index.item()], confidence.item()

    def reply(self, message):
        tag, confidence = self.classify(message)
        if confidence < MIN_CONFIDENCE or tag not in self.responses:
            return FALLBACK
        answer = random.choice(self.responses[tag])
        if tag in self.actions:
            answer = f"{answer} {self.actions[tag]()}"
        return answer


def bag_of_words(words, vocabulary):
    """1 for every vocabulary word that is in the message, 0 for the rest."""
    return [1.0 if word in words else 0.0 for word in vocabulary]
