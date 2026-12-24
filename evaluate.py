"""Play the three agents against each other, one agent per seat, and report chips and win rate."""
import argparse
import itertools
from pathlib import Path

from dqn_agent import NUM_CARDS, DQNAgent
from gamer.fixed import calculate_action
from heads_up import play_match
from random_agent import RandomAgent

MODEL = Path(__file__).with_name("trained_model.h5")
RANKS = {11: "J", 12: "Q", 13: "K", 14: "A"}


def trained_agent():
    """The committed model. In training its input was 56 zeros in every hand, so that is what it gets here."""
    agent = DQNAgent(NUM_CARDS + 4, 3)
    agent.load(str(MODEL))
    choice = ["fold", "call", "raise"][agent.act([0] * (NUM_CARDS + 4), eval_mode=True)]
    return lambda view: choice


def fixed_agent(verbose=False):
    def act(view):
        board, hole = ([f"{RANKS.get(rank, rank)}-{suit}" for rank, suit in cards] for cards in (view.board, view.hole))
        action = calculate_action(board, hole, view.pot, [view.to_call] if view.to_call else [], verbose=verbose)
        return "call" if action == "check" else action
    return act


def describe(name, other, match):
    return (
        f"{name} against {other.lower()}: {match.chips:+.1f} ± {match.chips_error:.1f} chips per hand, "
        f"won {match.won:.1%} ± {match.won_error:.1%}, lost {match.lost:.1%}, split {match.split:.1%}"
    )


def save_chart(matches, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 3.2), dpi=200)
    rows = range(len(matches))
    ax.barh(rows, [m.chips for _, _, m in matches], xerr=[m.chips_error for _, _, m in matches],
            height=0.5, color="#2a6fbb", ecolor="#222222", capsize=4)
    ax.axvline(0, color="#222222", linewidth=1)
    ax.set_yticks(rows, [f"{a} against {b.lower()}" for a, b, _ in matches])
    ax.invert_yaxis()
    ax.margins(x=0.22)
    for row, (_, _, m) in enumerate(matches):
        left = m.chips < 0
        edge = m.chips - m.chips_error if left else m.chips + m.chips_error
        ax.annotate(f"{m.chips:+.1f} ± {m.chips_error:.1f}", (edge, row), xytext=(-8 if left else 8, 0),
                    textcoords="offset points", ha="right" if left else "left", va="center")
    ax.set_xlabel("Chips per hand for the first agent, with 95% range")
    ax.set_title(f"Heads-up results, {matches[0][2].hands:,} hands per pair", loc="left")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hands", type=int, default=20000, help="hands per pair, an even number (default %(default)s)")
    parser.add_argument("--seed", type=int, default=1, help="same seed, same cards (default %(default)s)")
    parser.add_argument("--save", metavar="FILE", help="also save a chart, for example results.png")
    parser.add_argument("--verbose", action="store_true", help="print how the fixed strategy decides")
    args = parser.parse_args()
    if args.hands < 200 or args.hands % 2:
        parser.error("--hands must be an even number, 200 or more, or the ranges mean nothing")
    if args.seed < 0:
        parser.error("--seed must be 0 or more")
    if args.save and not (args.save.endswith(".png") and Path(args.save).parent.is_dir()):
        parser.error("--save needs a .png file in a folder that exists")

    agents = {
        "Fixed strategy": fixed_agent(args.verbose),
        "Trained model": trained_agent(),
        "Random": RandomAgent(args.seed).act,
    }
    matches = []
    print(f"{args.hands:,} hands per pair, seed {args.seed}, 95% ranges")
    for a, b in itertools.combinations(agents, 2):
        match = play_match(agents[a], agents[b], args.hands, args.seed)
        matches.append((a, b, match))
        print(describe(a, b, match))
    if args.save:
        save_chart(matches, args.save)


if __name__ == "__main__":
    main()
