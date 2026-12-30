"""Five left-to-right digits: absent 0, misplaced 1, exact 2."""

from collections import Counter
import re


def feedback(guess: str, target: str) -> str:
    for word in (guess, target):
        if not isinstance(word, str) or not re.fullmatch("[a-zA-Z]{5}", word):
            raise ValueError("expected exactly five ASCII letters")
    guess, target = guess.lower(), target.lower()
    tiles = ["0"] * 5
    unused = Counter()
    for i, letter in enumerate(target):
        if guess[i] == letter:
            tiles[i] = "2"
        else:
            unused[letter] += 1
    for i, letter in enumerate(guess):
        if tiles[i] == "0" and unused[letter]:
            tiles[i] = "1"
            unused[letter] -= 1
    return "".join(tiles)
