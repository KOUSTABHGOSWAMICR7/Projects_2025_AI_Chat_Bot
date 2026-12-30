# AI Chatbot

A chatbot that works out what a message is about with a neural network I trained in PyTorch, then answers it. It has a web page built with Flask and can also run in the terminal.

![The chatbot explains Git, says it does not know the weather, and gives a coding problem](docs/demo.gif)

It knows 19 topics, such as programming, Python, Java, Git, databases and APIs. It can also give you a coding problem, tell a joke or tell you the time.

## How well it works

I tested it on phrases that are not in its training data:

| Test | Result |
|---|---|
| New ways of asking about its 19 topics | 91 of 95 answered correctly |
| Questions it knows nothing about, such as the weather | 45 of 45 turned down with "I don't know" |

These phrases are in [`tests/unseen_phrases.json`](tests/unseen_phrases.json). I wrote them myself and adjusted the list of common words after the first runs, so real users will get lower numbers. On the last 34 phrases, written after those adjustments, it got 33 right.

## How it works

1. **Words to stems.** "How do I start coding?" becomes `how`, `do`, `i`, `start`, `code`, so "coding" and "code" count as the same word.
2. **Stems to numbers.** The message becomes a list with a 1 for each word the bot knows and a 0 for the rest. This is called a bag of words.
3. **The network scores each topic.** It has two hidden layers of 128 and 64 neurons, with dropout so it does not just memorise the examples.
4. **The bot answers, or says it does not know.** It stays silent on a topic if most of the telling words are new to it, or if the network is less than 60% sure.

Some topics also run a Python function. Asking for the time or a coding problem adds a live result to the answer.

It picks from answers written in `intents.json`. It does not write its own sentences, as ChatGPT does.

## Run it

You need Python 3.10 or newer.

```bash
git clone https://github.com/KOUSTABHGOSWAMICR7/Projects_2025_AI_Chat_Bot.git
cd Projects_2025_AI_Chat_Bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

On Mac or Linux, use `source .venv/bin/activate` for the fourth line.

Open <http://localhost:5000>. The trained model is included, so it works straight away. To chat in the terminal instead, run `python chat.py`.

## Teach it something new

1. Add a topic to `intents.json`, with example phrases and answers:

   ```json
   {
       "tag": "docker",
       "patterns": ["What is Docker", "What is a container", "Explain Docker"],
       "responses": ["Docker packs an app with everything it needs, so it runs the same everywhere."]
   }
   ```

2. Run `python train.py`. It takes a few seconds, saves the new model and prints the test results.

To run a Python function for a topic, add it to `ACTIONS` in `actions.py`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Files

| File | What it does |
|---|---|
| `chatbot.py` | The network, and turning a message into an answer |
| `train.py` | Trains the network and tests it on new phrases |
| `actions.py` | Functions that add live results to an answer |
| `app.py` | The website |
| `chat.py` | The terminal version |
| `intents.json` | The topics, example phrases and answers |
