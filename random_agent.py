import random


class RandomAgent:
    """Picks fold, call or raise with equal chance and never looks at its cards."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def act(self, view):
        return self.rng.choice(["fold", "call", "raise"])
