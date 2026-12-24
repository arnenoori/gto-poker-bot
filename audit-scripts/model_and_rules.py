import sys,io,contextlib,time,random,itertools
sys.path.insert(0,sys.argv[1])
import numpy as np
from collections import Counter
import dqn_agent as d
quiet=lambda:contextlib.redirect_stdout(io.StringIO())
random.seed(1);np.random.seed(1)
a=d.DQNAgent(56,3); a.load(sys.argv[1]+"/trained_model.h5")
with quiet(): e=d.PokerEnv()
seen=Counter();acts=Counter();n=0
for _ in range(2000):
    with quiet():
        s=e.reset();done=False
        while not done:
            seen[tuple(s)]+=1; s,r,done,_x=e.step(random.choice([1,2]))
print("distinct states over 2000 hands:",len(seen),"all zero:",set(seen)=={(0,)*56})
print("Q(zeros)=",a.model.predict(np.zeros((1,56)),verbose=0))
ws=a.model.get_weights();print("weights",[w.shape for w in ws], sum(w.size for w in ws),"params")
x=np.zeros((1,56))
t=time.perf_counter()
for _ in range(100): a.model.predict(x,verbose=0)
p=(time.perf_counter()-t)/100
a.model(x)
t=time.perf_counter()
for _ in range(100): np.asarray(a.model(x,training=False))
c=(time.perf_counter()-t)/100
w=[np.array(v) for v in ws]
t=time.perf_counter()
for _ in range(10000):
    h=np.maximum(x@w[0]+w[1],0);h=np.maximum(h@w[2]+w[3],0);q=h@w[4]+w[5]
m=(time.perf_counter()-t)/10000
print(f"per decision ms: predict {p*1e3:.2f}  model() {c*1e3:.2f}  numpy {m*1e3:.4f}; numpy Q {q}")
# reference 7-card category
def cat5(c):
    r=sorted((k%13 for k in c),reverse=True);fl=len({k//13 for k in c})==1;u=sorted(set(r))
    st=len(u)==5 and (u[4]-u[0]==4 or u==[0,1,2,3,12]);cc=sorted(Counter(r).values(),reverse=True)
    return 8 if fl and st else 7 if cc[0]==4 else 6 if cc==[3,2] else 5 if fl else 4 if st else 3 if cc[0]==3 else 2 if cc==[2,2,1] else 1 if cc[0]==2 else 0
def ref(c): return max(cat5(h) for h in itertools.combinations(c,5))
def ref_full(c):
    def k(h):
        cc=Counter(x%13 for x in h);u=sorted(cc)
        t=cat5(h)
        tie=[3] if t in(4,8) and u==[0,1,2,3,12] else [r for r,_ in sorted(cc.items(),key=lambda z:(z[1],z[0]),reverse=True)]
        return (t,tie)
    return max(k(h) for h in itertools.combinations(c,5))
from gamer.fixed import evaluate_hand_strength as ehs
rv=['2','3','4','5','6','7','8','9','10','J','Q','K','A']
f=lambda c:f"{rv[c%13]}-{'SHDC'[c//13]}"
N=20000;bad=Counter();badf=Counter();tot=Counter();wrongwin=0;tie=0
for i in range(N):
    dk=random.sample(range(52),9);b=dk[4:];h1=b+dk[:2];h2=b+dk[2:4]
    r=ref(h1);tot[r]+=1;g=e.calculate_hand_score(h1)
    if g!=r:bad[(r,g)]+=1
    if i<4000:
        v=int(ehs([f(c) for c in h1],[f(c) for c in dk[:2]]))-1
        if v!=r:badf[(r,v)]+=1
    s1,s2=g,e.calculate_hand_score(h2);R1,R2=ref_full(h1),ref_full(h2)
    sg=(s1>s2)-(s1<s2);sR=(R1>R2)-(R1<R2)
    if sg!=sR:wrongwin+=1
print("env evaluator wrong category (true,got):",dict(bad),sum(bad.values())/N)
print("env showdown winner wrong:",wrongwin/N)
print("fixed evaluator wrong (true,got):",dict(badf),sum(badf.values())/4000)
print("fixed preflop pair AA:",ehs(['A-S','A-H'],['A-S','A-H']),"72o",ehs(['7-S','2-H'],['7-S','2-H']),"AKo",ehs(['A-S','K-H'],['A-S','K-H']))
from gamer.fixed import calculate_action as ca
strong=ehs([f"{x}-S" for x in ('10','J','Q','K','A')]+['2-H','3-H'],['A-S','K-S'])
out=Counter()
with quiet():
    for i in range(20000):
        dk=random.sample(range(52),7);k=random.choice([0,3,4,5]);out[ca([f(c) for c in dk[2:2+k]],[f(c) for c in dk[:2]],random.randint(10,500),random.choice([[],[random.randint(1,200)]]))]+=1
    fold={}
    for x in range(52):
        for y in range(x):
            lab=''.join(sorted((rv[x%13],rv[y%13]),key=rv.index,reverse=True))+('p' if x%13==y%13 else 's' if x//13==y//13 else 'o')
            fold[lab]=ca([],[f(x),f(y)],30,[])
print("fixed agent actions:",out)
print("preflop unraised: pairs folded",[k for k,v in fold.items() if k.endswith('p') and v=='fold'],"played",sum(v!='fold' for v in fold.values()),"of",len(fold))
print("suited order check: J2s..",{r+'2s':round(ehs([r+'-S','2-S'],[r+'-S','2-S']),2) for r in ['4','7','8','10','J','Q','K','A']})
