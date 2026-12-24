# GTO poker bot

![Cards and chips being dealt](media/cowboy_bebop_poker.gif)

A student project from 2024 that read a poker table from screenshots, chose an action and clicked the button. It also has a small simulator where a hand-written strategy, a small neural network and a random player meet. In fair matches, a player that always calls beats our strategy.

![The bot playing on 247freepoker.com, with its log on the left](media/demo.gif)

This demo is a recording. Live play no longer runs, because OpenAI switched off the model that read the screen (`gpt-4-vision-preview`) in December 2024. The simulator does run.

## Run the simulator

You need Python 3.11 or 3.12. TensorFlow 2.16 has no build for newer versions.

```
git clone https://github.com/arnenoori/gto-poker-bot
cd gto-poker-bot
python3.12 -m venv env
source env/bin/activate
pip install -r requirements.txt
python evaluate.py
```

On Windows, activate with `env\Scripts\activate`. The last command prints the results below in a few seconds. `--hands` and `--seed` change the match, `--save results.png` draws the chart, and `--verbose` shows how the fixed strategy decides.

Run the tests with `python -m unittest discover tests`.

## Results

![Chips won per hand for each pair of agents](media/evaluator.png)

| Match | Chips per hand for the first agent | Hands won by the first agent |
|---|---|---|
| Fixed strategy against trained model | -5.2 ± 0.2 | 30.7% ± 0.5% |
| Fixed strategy against random | +7.3 ± 0.4 | 56.1% ± 0.7% |
| Trained model against random | +22.5 ± 0.4 | 89.6% ± 0.4% |

Each pair played 20,000 hands of heads-up limit hold'em with blinds of 10 and 20. Every deal is played twice with the seats swapped, so neither agent gets the better cards. The ranges are 95%.

**The old result was wrong.** This page and our CSC 481 report said that the fixed strategy won 927 of 1,000 hands. The script let all three agents play the same seat and counted each hand the fixed strategy folded as a win for it.

**The trained model never saw a card.** Its input was 56 zeros in every hand, so it learned one answer: call. Its training opponent never acted, so there was no real self-play.

So the simulator shows that always calling beats both other agents. The fixed strategy gives up too many hands before the flop, often when checking is free. With those free folds turned into checks, it still loses 1.6 chips per hand to the trained model. None of the agents plays game theory optimal (GTO) poker. The name is what we were aiming for.

## The agents

- [`gamer/fixed.py`](gamer/fixed.py) compares the strength of its hand with the price of a call. It can check, call or fold, but never raises, and it does not count a pocket pair as a pair before the flop.
- [`dqn_agent.py`](dqn_agent.py) is a deep Q-network with two layers of 64, trained on 1,000 simulated hands and saved in `trained_model.h5`.
- [`random_agent.py`](random_agent.py) folds, calls or raises with equal chance.

[`heads_up.py`](heads_up.py) plays the matches and [`hand_rank.py`](hand_rank.py) decides who wins.

## How live play worked

`play.py` ran on a Mac. Every few seconds it took a screenshot, asked GPT-4 with vision for the cards, the pot and the raises, passed them to the fixed strategy and clicked the button it chose. We played against the bots on 247freepoker.com.

![A screenshot of the table with the text we detected outlined](media/ocr_image_output.png)

An early version found the buttons by reading their text, as in this picture. The last one clicked fixed positions on the screen.

## Next steps

- Give the network its cards, the pot and the stacks, let the training opponent act, and train it again.
- Train in batches. One training step takes about 5 seconds today because it feeds the network one example at a time.

## Credits

Made by Arne Noori, Ido Pesok and Wes Convery for CSC 481 (Knowledge Based Systems, with Professor Rodrigo Canaan) and CSC 487 (Deep Learning) at Cal Poly.

Screen control is based on [self-operating-computer](https://github.com/OthersideAI/self-operating-computer) by HyperWriteAI.

The [CSC 481 report](report/GTOPokerFinalProjectReport481.pdf), the [CSC 487 report](report/GTOPokerFinalProjectReport487.pdf) and the [slides](report/final_presentation.pdf) are as we handed them in. The CSC 481 report still contains the old result, and both reports describe self-play that did not really happen.
