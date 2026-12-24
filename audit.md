# GTO poker bot audit, 24 December 2026

The project does not work from its README today: the install fails on Linux and on Python 3.13, `evaluate.py` crashes, and `play.py` asks for an OpenAI model that was switched off in December 2024.
What matters most is the headline result. "Fixed Model Wins: 927" is wrong: those hands are the fixed model **folding**, and the script counts each fold as a win for it.
The trained model also never saw a card. Its input is 56 zeros in every hand, so it always calls. This is a public repo with 62 stars that Arne's site points to, so honest results and a working first command come before polish.

## Ranked table

| # | Area | What is wrong, with evidence | Fix | What the user gets | Size | Risk | Files | Needs |
|---|---|---|---|---|---|---|---|---|
| 1 | Results | The published 927 / 51 / 6 / 16 is a scoring mistake. All three agents take turns playing the **same** seat (`evaluate.py:42-68`), a fold gives a negative reward (`dqn_agent.py:67`), and a negative reward on the fixed model's turn counts as its win (`evaluate.py:88-90`). Rerun with the two crashes patched, 3 seeds: fixed "wins" 939, 920, 935, and **every one is a fold**. Replace the fixed model with "always fold" and it "wins" 1000 of 1000. Replace it with "always call" and it wins 0. | Score real heads-up matches: one agent per seat, a fold loses, report chips and win rate per pair with a seed. Replace the chart and the numbers. Leave the two course reports as they were handed in, and say in the README that their result was a scoring mistake. | A result that is true | M | medium: the headline changes | `evaluate.py`, `random_agent.py`, `README.md`, `media/evaluator.png` | 2, 5 |
| 2 | Broken command | `python evaluate.py` crashes on the first hand: `AttributeError: 'PokerEnv' object has no attribute 'current_player'` (`evaluate.py:119` builds the wrong class). With that fixed it crashes again on the random agent's first turn: `calculate_action() missing 1 required positional argument` (`evaluate.py:65` against `random_agent.py:10`). Both date from the commit that added the evaluator. | Build the right class, pass the agent. Best done as part of row 1, so it never prints the false result again. | The README command runs | S | low | `evaluate.py`, `random_agent.py` | none |
| 3 | Install | `pip install -r requirements.txt` fails on Linux with Python 3.11, 3.12 and 3.13: the Mac-only `pyobjc` packages have no platform marker. For a Mac, the pins resolve only on 3.11 and 3.12 (keras needs 3.11 or newer, tensorflow 2.16.1 stops at 3.12), and the README names no version. `matplotlib==3.5.1` has no ready-made build for either, so it compiles from source. | Mark Mac packages `sys_platform == "darwin"`, move matplotlib to a version with wheels, state Python 3.11 or 3.12. List only direct packages. | Install works the first time | S | low | `requirements.txt`, `README.md` | none |
| 4 | Live play | `play.py` cannot get an answer: `gpt-4-vision-preview` (`gamer/api.py:55,108`) was shut down on 6 December 2024. | One model name in `gamer/config.py`, changeable with an environment variable, set to a current vision model. | The bot can play again | S | medium: needs a real key to prove | `gamer/api.py`, `gamer/config.py`, `README.md` | none |
| 5 | Wrong rules | The simulator picks the wrong winner in **39%** of 20,000 random showdowns, mostly because it has no kickers and does not compare pair ranks (`dqn_agent.py:135-174`), so many wins become ties. It misnames 6.0% of hands: ten-to-ace is never a straight (`:179`), a full house in 7 cards is usually read as trips (`:161`), three pairs as one pair (`:169`). `gamer/fixed.py:49-53,62-66` has a second evaluator with its own mistakes, 5.4% of 4,000 hands: trips read as a full house, and straights missed when a card pairs. | One small evaluator used by both, tested against a brute-force best-5-of-7 check. | Correct hands in play and in results | M | medium: the fixed model's choices shift | new `hand_rank.py`, `dqn_agent.py`, `gamer/fixed.py`, one test file | none |
| 6 | Learning | The network learns nothing about poker. `self.state` is set to zeros (`dqn_agent.py:29`) and never written again. Over 2,000 hands there was 1 distinct input. For it the committed model scores fold -4.60, call 1.01, raise 0.39, so it always calls. The opponent never acts either: nothing calls `opponent_decision`, and it would crash on the missing `estimate_hand_strength` (`:98-106`), so there is no self-play. | **Tonight:** say this plainly in the README. **Later, Arne's choice:** encode cards, pot and stacks, let the opponent act, and retrain. That replaces the committed model, which this lane may not do. | Honest claims now, a real agent later | S now, L later | low now, high later | `README.md` (later `dqn_agent.py`, `trained_model.h5`) | none |
| 7 | README | A visitor meets a cartoon GIF, then acknowledgements, then six separate one-line code boxes. What the bot does and its demo come near the bottom (`readme-1440-light.png`, `readme-390-light.png`). There is no summary, the demo has the caption of the screenshot below it, "coomputer" is misspelled, the instructor's grading checklist is still in a comment (`README.md:5-13`), the file list repeats GitHub's own and links to a `.env` that is not there, and co-authors Ido Pesok and Wes Convery are not named. | Open with one honest sentence and the demo, then one install block, how it works, results, limits, credits. Keep the Cowboy Bebop GIF. Drop the file list. | Understands the project in ten seconds | M | low | `README.md` | 1, 3, 4, 6 |
| 8 | Bot play | The bot never raises: 0 raises in 20,000 random spots (`gamer/fixed.py:35-54`), and there is no Raise button position (`gamer/api.py:231-236`). A visitor asks about this in open issue #7. The code never counts a pocket pair as a pair before the flop, because every check needs 5 cards, so it **folds 22 to 77, TT and JJ** in an unraised pot. "GTO" describes the inspiration, not the play. | Count pocket pairs, and correct the hole-card scores that go down as cards go up (J2 suited scores below 82 suited, `:101-102`). Say "check, call or fold only" in the README. Adding a raise is a separate choice, because it needs a bet size and live testing. | Stops folding jacks | S | medium: changes play | `gamer/fixed.py` | 5 |
| 9 | Live play | One odd reply ends the session. With a fake screen and API, `play.py` crashed on plain text, on `boardState` sent as an object, on a pot of 0, and on **the exact example in our own prompt**, which has a trailing comma (`gamer/prompts.py:29`). | Fix the example, accept both shapes, and on a bad reply log it and look again without clicking. | A session survives a bad read | S | low | `gamer/api.py`, `gamer/prompts.py`, `gamer/fixed.py` | 4 |
| 10 | Live play | Clicks go to fixed screen positions (`gamer/api.py:231-236`). Check is set to 56% across and 86% down. In the README's own screenshot that button is at 50% and 77%, so the click would land in the terminal below. When a hand is over it clicks the middle of the screen (`:128-138`). | Move the positions to one place in `gamer/config.py` and tell the reader to adjust them. Restoring the commented-out text search needs a Mac to test. | People can match it to their own screen | S | low | `gamer/config.py`, `gamer/api.py`, `README.md` | 4 |
| 11 | Training speed | One training step takes **5.47 s** (median of 5): it runs the network and fits one sample at a time (`dqn_agent.py:221-228`). 1,000 episodes is about 1.5 hours. One batched step on the same 32 samples takes **0.009 s**, about 600 times faster. A single decision takes 68 ms through `predict`, about 2.7 ms by calling the model. | Batch the step, call the model directly. This is one update per batch instead of 32, so learning would differ. The committed file stays as it is. | Training in minutes | S | medium | `dqn_agent.py` | useful only with 6, later part |
| 12 | Dead code | Not used by anything: `get_sm64_operation` (a Mario 64 leftover, `gamer/api.py:25-75`), about 60 commented lines (`:181-256`), `gamer/utils.py`, the first `act` (`dqn_agent.py:214`, replaced at `:238`), two opponent methods, `random_action` (`evaluate.py:33`). `easyocr` is imported and never used, and it brings in PyTorch. | Delete, and drop `easyocr`. Keep one line in the README saying button search by text was tried. | Smaller install, code you can read | S | low | `gamer/api.py`, `gamer/utils.py`, `dqn_agent.py`, `evaluate.py`, `requirements.txt` | 2, 3 |
| 13 | Tests | No tests and no CI, which is how `evaluate.py` was committed broken. The only workflow is GitHub's own dependency scan. | One small test file: hand ranks, a fold is a loss, `evaluate.py` runs 20 hands. One short cached job. | It cannot break silently again | S | low | `tests/`, `.github/workflows/test.yml` | 1, 3, 5 |
| 14 | Running | `evaluate.py` finds the model only from the repo folder, prints several lines per hand, then opens a chart window that blocks. Hand count is fixed at 1,000. Open issue #8 asks how to use the trained model in `play.py`: no option exists, though the 487 report says there is one. | `--hands`, `--seed`, `--save` and `--verbose`; model path relative to the file. Answer #8 in the README: the model always calls, so it is not worth plugging in. | Easy to reproduce | S | low | `evaluate.py`, `dqn_agent.py`, `README.md` | 1 |
| 15 | Housekeeping | `.DS_Store` is committed. The README loads 8.4 MB of pictures (the two GIFs are 7.6 MB). A clone is 50 MB, 32 MB of it one slide PDF. | Remove `.DS_Store` and ignore it, shrink the two GIFs at the same size and motion. Leave the PDF: deleting it does not shrink history. | README loads faster | S | low | `.DS_Store`, `.gitignore`, `media/*.gif` | none |

**Suggested order:** 3, then 5, then 1 with 2, then 7 with the README part of 6. After that 4 with 9 and 10, then 12, 13, 8, 14, 15. Skip 11 unless Arne wants to retrain.

## Open work by others

- Pull request #10, from an outside contributor, corrects the three agent file names in the README (`agent_random.py` is really `random_agent.py`, and so on). It is right. Merge it first, or stack row 7 on it. Those names are not counted above.
- `fix/dependabot-security-bumps` is already merged and can be deleted.

## README claims checked

| README or report says | Code says | True |
|---|---|---|
| "Fixed Model Wins: 927" | 920 to 939 folds counted as wins | code |
| "uses reinforcement learning and self-play" (GitHub description) | constant input, opponent never acts | code |
| "`agent_random.py`", "`agent_dqn.py`", "`fixed.py`" | `random_agent.py`, `dqn_agent.py`, `gamer/fixed.py` | code, fixed by #10 |
| "Go on your poker website of choice" | button positions are fixed for one layout | code |
| "`play.py` script allows the user to specify the desired agent" (487 report) | no options | code |
| "Selenium, Puppeteer", "OpenCV", "`simulate.py`" (reports) | none of them is in the repo | code |
| "Activate it (Mac)" | live play needs a Mac: it runs `screencapture` (`gamer/operating_system.py:32`) | both, but say it plainly |

## Already good

- The committed model loads with the pinned TensorFlow and Keras.
- The flow of a live turn is sound: with a fake screen and API, `play.py` read a valid reply and clicked where the code told it to.
- A search of every commit for OpenAI-style keys found none. `.env` is ignored.
- A missing OpenAI key gives a clear message.
- The split between `gamer/` and the agents is easy to follow. No restructure needed.
- The course reports are a record of what was handed in. I would not rewrite them.

## Could not check

- Live play with a real screen, poker site and OpenAI key: there is no Mac or key here. I tested it with fakes only.
- The full install on a Mac: I checked that versions resolve for Apple silicon, but did not install there.
- The model shutdown date comes from third-party pages ([one](https://manifest.build/models/openai/gpt-4-vision-preview/), [two](https://killedbyai.net/dead/gpt-4-vision-preview/)). I did not open OpenAI's own page or call the API.
- How the original 927 was produced. The committed script cannot run, so the authors must have used another version. My three patched runs land on either side of 927, which makes the fold explanation very likely.
- How the project appears on Arne's website: that repo is not attached here.
- Whether to add a licence. There is none, so others may not legally reuse the code. That is for Arne and the co-authors.

## How it was measured

Python 3.11, 4 CPU cores, no GPU, pinned TensorFlow and Keras. Linux skipped the Mac packages and `easyocr`, and used a newer matplotlib. The scripts are in `audit-scripts/` on this branch. `model_and_rules.py` takes the repo path. The other Python ones run from inside a copy of the repo, and `who_really_wins.py` stands in "always call" for the model, which is what it does on its only input. Pictures of the public GitHub page are in `pr-shots/before/`, phone and desktop, light and dark, with reduced colours to save space.
