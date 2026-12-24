

![Poker](media/cowboy_bebop_poker.gif)

## GTO Poker Bot

<!-- 
Acknowledges that this is a project in CSC 481 - Knowledge Based Systems at Cal Poly and includes the instructor's name
Gives credit to any external resources the project is based on (libraries, competition frameworks, etc.)
Has clear instructions for how to install any dependencies and how to run the main use cases with various parameters.
For example, if you implemented various agents that play tic-tac-toe on a board of any size versus either a human or another agent , your readme should inform the reader how to play as a human versus any of the agents, on a board of any size.
Either has instructions for how to reproduce the main results in your report, or has links to any tables, graphics and summarizations of the result.
For example, if you validated a heuristic agent and a tree search agent by having them play 10k matches against each other, your readme should also inform the reader how to run that evaluation scenario. If you collected data about a high number of agents, it should also include a table that summarizes the result of each match-up.

-->

### Acknowledgements

This project is part of CSC 481 - Knowledge Based Systems at Cal Poly with Professor Rodrigo Canaan.

The autonomous part of our project is based of the work of self-operating coomputer by HyperwriteAI https://github.com/OthersideAI/self-operating-computer.

### Getting started (usage instructions):
------
Clone the repository
```
git clone https://github.com/arnenoori/gto-poker-bot
```
Create venv (use Python 3.11 or 3.12, TensorFlow 2.16 has no build for newer versions)
```
python3.12 -m venv env
```
Activate it (Mac)
```
source env/bin/activate
```
Install requirements
```
pip install -r requirements.txt
```
Add OpenAI Key
```
export OPENAI_API_KEY=yourkeyhere
```

Go on your poker website of choice. We used www.247freepoker.com and played against bots.

To run the agent with the fixed strategy agent (default), simply run:
```
python play.py
```

#### 3 different agents
---

-  ``random_agent.py``: an agent making random decisions (used for testing and comparison)
-  ``dqn_agent.py``: a deep q agent
-  ``gamer/fixed.py``: a fixed model

### Results

Play the three agents against each other, one agent per seat:
```
python evaluate.py
```

![Results](media/evaluator.png)

20,000 hands per pair of heads-up limit hold'em with blinds of 10 and 20. Every deal is played twice with the seats swapped. The ranges are 95%.

| Match | Chips per hand for the first agent | Hands won by the first agent |
|---|---|---|
| Fixed strategy against trained model | -5.2 ± 0.2 | 30.7% ± 0.5% |
| Fixed strategy against random | +7.3 ± 0.4 | 56.1% ± 0.7% |
| Trained model against random | +22.5 ± 0.4 | 89.6% ± 0.4% |

Earlier versions of this page, and the course reports, said the fixed strategy won 927 of 1,000 hands. That was a scoring mistake: the script counted each hand it folded as a win.

### How it works:

GPT-V is used to extract the game state from the screenshots. The extracted information is then used to make decisions based on the current state of the game. Here is an example of the screenshot sent to GPT-V:


![Demo gif](media/demo.gif)

Example of the screenshot sent to GPT-V:

![Bot](media/ocr_image_output.png)

Read more in our [technical report](./report/GTOPokerFinalProjectReport481.pdf).


### Repository Structure
---

* [gamer/](./gamer)
  * [adapter.py](./gamer/adapter.py)
  * [api.py](./gamer/api.py)
  * [config.py](./gamer/config.py)
  * [fixed.py](./gamer/fixed.py)
  * [operating_system.py](./gamer/operating_system.py)
  * [prompts.py](./gamer/prompts.py)
  * [tools.py](./gamer/tools.py)
  * [utils.py](./gamer/utils.py)
* [media/](./media)
  * [cowboy_bebop_poker.gif](./media/cowboy_bebop_poker.gif)
* [report/](./report)
  * [proposal/](./report/proposal)
    * [CSC481_Project_Proposal.pdf](./report/proposal/CSC481_Project_Proposal.pdf)
    * [projectproposal.md](./report/proposal/projectproposal.md)
  * [481_report.md](./report/481_report.md)
  * [487_report.md](./report/487_report.md)
  * [final_presentation.pdf](./report/final_presentation.pdf)
* [.env](./.env)
* [.gitignore](./.gitignore)
* [README.md](./README.md)
* [dqn_agent.py](./dqn_agent.py)
* [evaluate.py](./evaluate.py)
* [play.py](./play.py)
* [random_agent.py](./random_agent.py)
* [requirements.txt](./requirements.txt)
