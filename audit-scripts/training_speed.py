import io,contextlib,random,numpy as np,time,sys
import dqn_agent as d
random.seed(0);np.random.seed(0)
q=lambda:contextlib.redirect_stdout(io.StringIO())
with q():
    e=d.PokerEnv();a=d.DQNAgent(56,3)
    while len(a.memory)<40:d.play_game(e,a)
    a.replay(2)
T=[]
for _ in range(5):
    t=time.perf_counter()
    with q():a.replay(32)
    T.append(time.perf_counter()-t)
print("replay(32) s",np.round(T,2),"median",np.median(T))
def batched(n):
    mb=random.sample(a.memory,n);S=np.array([m[0] for m in mb],float);A=np.array([m[1] for m in mb]);R=np.array([m[2] for m in mb],float);N=np.array([m[3] for m in mb],float);D=np.array([m[4] for m in mb])
    y=np.array(a.model(S));y[np.arange(n),A]=R+a.gamma*np.asarray(a.model(N)).max(1)*(~D);a.model.train_on_batch(S,y)
batched(32);T=[]
for _ in range(20):
    t=time.perf_counter();batched(32);T.append(time.perf_counter()-t)
print("batched(32) s median",np.median(T))
T=[]
for _ in range(50):
    t=time.perf_counter();a.model.predict(np.zeros((1,56)),verbose=0);T.append(time.perf_counter()-t)
print("predict ms median",np.median(T)*1e3)
