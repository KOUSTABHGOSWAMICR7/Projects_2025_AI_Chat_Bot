"""Chat in the terminal. Start it with: python chat.py"""

from actions import ACTIONS
from chatbot import Chatbot

if __name__ == "__main__":
    bot = Chatbot.load(actions=ACTIONS)
    print("Type a message, or /quit to stop.")
    while (message := input("You: ").strip()) != "/quit":
        if message:
            print("Bot:", bot.reply(message))
