"""Heads-up limit hold'em between two agents, one per seat.

Every raise is one big blind and a street allows four bets, so nobody can run out of chips.
An agent is a function that takes a View and returns 'fold', 'call' or 'raise'. 'call' is a check
when there is nothing to pay.
"""
import math
import random
from collections import namedtuple

from hand_rank import hand_rank

SMALL_BLIND = 10
BIG_BLIND = 20
BETS_PER_STREET = 4
BOARD_SIZES = (0, 3, 4, 5)  # Preflop, flop, turn, river
DECK = [(rank, suit) for rank in range(2, 15) for suit in "SHDC"]

View = namedtuple("View", "hole board pot to_call")
Match = namedtuple("Match", "hands chips chips_error won won_error lost split")


def play_hand(agents, deck):
    """Play one hand. agents[0] has the button and the small blind. Returns the chips agents[0] won."""
    holes, board = (deck[0:2], deck[2:4]), deck[4:9]
    paid = [SMALL_BLIND, BIG_BLIND]
    for street, board_size in enumerate(BOARD_SIZES):
        # The button acts first before the flop and last after it. The big blind is the first bet.
        seat = 0 if street == 0 else 1
        bets = 1 if street == 0 else 0
        acted = 0
        while acted < 2 or paid[0] != paid[1]:
            other = 1 - seat
            to_call = paid[other] - paid[seat]
            action = agents[seat](View(holes[seat], board[:board_size], sum(paid), to_call))
            if action == "fold":
                return -paid[0] if seat == 0 else paid[1]
            if action not in ("call", "raise"):
                raise ValueError(f"unknown action {action!r}")
            paid[seat] = paid[other]
            if action == "raise" and bets < BETS_PER_STREET:
                paid[seat] += BIG_BLIND
                bets += 1
            acted += 1
            seat = other
    mine, theirs = (hand_rank(hole + board) for hole in holes)
    return 0 if mine == theirs else paid[1] if mine > theirs else -paid[0]


def _mean_and_error(values):
    """Mean and the half-width of its 95% range."""
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / (len(values) - 1)
    return mean, 1.96 * math.sqrt(variance / len(values))


def play_match(first, second, hands, seed):
    """Play every deal twice with the seats swapped, so neither agent gets the better cards.

    The two hands of a deal are not independent, so the error range counts deals, not hands.
    Chips are what `first` wins per hand.
    """
    if hands < 4 or hands % 2:
        raise ValueError("hands must be an even number, 4 or more")
    rng = random.Random(seed)
    chips, won, lost, split = [], [], 0, 0
    for _ in range(hands // 2):
        deck = rng.sample(DECK, 9)
        results = (play_hand((first, second), deck), -play_hand((second, first), deck))
        chips.append(sum(results) / 2)
        won.append(sum(r > 0 for r in results) / 2)
        lost += sum(r < 0 for r in results)
        split += sum(r == 0 for r in results)
    return Match(hands, *_mean_and_error(chips), *_mean_and_error(won), lost / hands, split / hands)
