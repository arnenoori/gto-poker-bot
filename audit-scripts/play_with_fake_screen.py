import sys,types,json,io,contextlib,os,traceback
from unittest.mock import MagicMock
clicks=[];calls=[]
pg=MagicMock();pg.size.return_value=(1440,900);pg.click.side_effect=lambda x,y:clicks.append((x,y));sys.modules['pyautogui']=pg;sys.modules['easyocr']=MagicMock()
import subprocess
def cap(cmd,**k): open(cmd[-1],'wb').write(b'x')
subprocess.run=cap
os.environ.pop('OPENAI_API_KEY',None)
try: import gamer.api
except Exception as e: print("no key ->",type(e).__name__,str(e)[:110])
for m in [m for m in sys.modules if m.startswith('gamer')]: del sys.modules[m]
os.environ['OPENAI_API_KEY']='x'
import gamer.api as api,play,time
time.sleep=lambda s:None
def run(name,content):
    clicks.clear()
    r=MagicMock();r.choices[0].message.content=content;api.client=MagicMock();api.client.chat.completions.create.side_effect=lambda **k:(calls.append(k['model']),r)[1]
    try:
        with contextlib.redirect_stdout(io.StringIO()): 
            op=api.get_poker_operation([]);play.operate(op)
        print(name,"-> click",clicks)
    except Exception as e: print(name,"-> CRASH",type(e).__name__,str(e)[:80])
b=dict(isGameOver=False,communityCards=["A-S","K-H","3-C"],holeCards=["A-D","A-H"],currentPotValue=64,whoRaised=[])
J=lambda d:json.dumps({"boardState":json.dumps(d)})
run("set of aces, no bet",J(b)); run("pocket jacks preflop, no raise",J({**b,"communityCards":[],"holeCards":["J-D","J-H"]}))
run("game over",J({**b,"isGameOver":True})); run("boardState as object",json.dumps({"boardState":b}))
run("example from the prompt (trailing comma)",json.dumps({"boardState":'{"isGameOver": false,"communityCards": [],"holeCards": ["5-D","6-S"],"currentPotValue": 64,"whoRaised": [{"name":"John","raise": 20,}]}'}))
run("plain text reply","Sorry, I can't help with that."); run("all-in 0 pot",J({**b,"currentPotValue":0}))
print("model asked for:",set(calls))
