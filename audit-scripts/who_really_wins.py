import io,contextlib,random,numpy as np,sys,time
import evaluate as ev, dqn_agent as d
from collections import Counter
from random_agent import RandomAgent, calculate_action as rc
from gamer.fixed import calculate_action as fc
a=d.DQNAgent(56,3);a.load("trained_model.h5")
q=lambda:contextlib.redirect_stdout(io.StringIO())
a.act=lambda s,eval_mode=False:1   # constant: Q(zeros) argmax, proven in probe
ra=RandomAgent(3)
with q(): env=ev.PokerEnvEvaluator()
def tally(dqn,fixed,rand,seed,n=1000):
    random.seed(seed);np.random.seed(seed);c=Counter()
    a.act=lambda s,eval_mode=False:dqn()
    for i in range(n):
        with q(): r,ac=ev.simulate_hand(env,a,fixed,rand,i)
        c['dqn' if r>0 else 'tie' if r==0 else 'fixed' if env.current_player==1 else 'random']+=1
        if r<0 and ac[-1]==0:c['of which a fold credited to '+('fixed' if env.current_player==1 else 'random/other')]+=1
    return dict(c)
R=lambda *x: rc(ra,*x)
for s in (1,2,3): print("as intended, seed",s,tally(lambda:1,fc,R,s))
print("fixed replaced by always-fold",tally(lambda:1,lambda *x:'fold',R,1))
print("fixed replaced by always-call",tally(lambda:1,lambda *x:'call',R,1))
