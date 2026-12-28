"""Python functions that add something live to an answer. The key is the tag in intents.json."""

import random
from datetime import datetime

PROBLEMS = [
    "Reverse a string without using a built-in reverse function.",
    "Find the first character in a string that does not repeat.",
    "Check whether the brackets in a string are balanced.",
    "Find the two numbers in a list that add up to a target.",
    "Merge two sorted lists into one sorted list.",
    "Find the longest substring without repeating characters.",
]


def current_time():
    now = datetime.now()
    return f"It is {now:%I:%M %p} on {now:%A}, {now.day} {now:%B %Y}."


def practice_problem():
    return random.choice(PROBLEMS)


ACTIONS = {"time": current_time, "practice": practice_problem}
