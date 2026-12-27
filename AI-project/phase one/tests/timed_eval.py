"""Six wall-clock-timed developer simulations. Scripted inputs; no human participants."""
import json, random, sys, time
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bot

# Fixed before the run; the tester does not see or adapt to Alex's answers.
# All six sessions run concurrently on one monotonic clock, with independent bot memory and RNG.
SCENARIOS = [
 ("S1", "Ordinary student buyer", [
 (8,"hey"), (20,"i need a laptop"), (32,"university"), (44,"around 700"), 
 (56,"how much ram?"), (68,"what storage does it have?"), (80,"how heavy is it?"), 
 (92,"how long is delivery?"), (105,"warranty?"), (118,"can i get linux?"), 
 (132,"how does it compare to the Nova Slim?"), (146,"price?"), (160,"thanks"), (173,"bye")]),
 ("S2", "Budget clarification and correction", [
 (8,"i want a good lap top"), (20,"gaming"), (32,"low"), (44,"10000 dollors"), 
 (56,"1000"), (68,"actually, make that 800"), (80,"10000"), (92,"rendering"), 
 (104,"what did i just say?"), (116,"how much ram?"), (128,"1200"), 
 (141,"can you compare it to a cheaper one?"), (156,"price?"), (173,"thanks")]),
 ("S3", "Catalog and comparison", [
 (8,"what laptops do you have?"), (20,"the second one"), (32,"price?"), (44,"Nova Slim"), 
 (56,"how heavy is it?"), (68,"battery life?"), (80,"compare Nova Air and Nova Pro"), 
 (92,"which is better?"), (104,"what about the Pro?"), (116,"can i get something cheaper?"), 
 (128,"i need a laptop for university and gaming, budget 800"), (141,"gaming"), 
 (156,"how much does it cost?"), (173,"bye")]),
 ("S4", "Casual conversation, memory and suspicion", [
 (8,"helo"), (20,"my name is Jordan"), (32,"how are you?"), (44,"what is my name?"), 
 (56,"what is your name?"), (68,"how old are you?"), (80,"do you work here?"), 
 (92,"what music do you like?"), (104,"you are helpful"), (116,"😁"), 
 (128,"are you a bot?"), (141,"what did i just say?"), (156,"why do humans dream?"), (173,"bye")]),
 ("S5", "Technical buyer and unusual requirements", [
 (8,"i want a laptop for coding"), (20,"budget 800"), (32,"how much ram?"), 
 (44,"what gpu?"), (56,"how much is it and what's the warranty?"), (68,"and price?"), 
 (80,"i need a laptop with 64 GB RAM"), (92,"Nova Pro"), (104,"does it have 64 GB of RAM?"), 
 (116,"what is the memory controller bus speed?"), (128,"can it run cyberpunk at 100 fps?"), 
 (141,"could i upgrade it?"), (156,"what are your returns?"), (173,"thanks")]),
 ("S6", "Repetition, arithmetic and recovery", [
 (8,"Nova Core"), (20,"how much RAM?"), (32,"how much RAM?"), (44,"how much RAM?"),
 (56,"how much RAM?"), (68,"how much RAM?"), (80,"how much RAM?"), 
 (92,"how much RAM?"), (104,"thanks"), (116,"7*8"), (128,"2/0"), 
 (141,"asdfghjkl"), (156,"👍"), (173,"delivery?")])
]

def state(m):
    return {k:v for k,v in m.items() if k not in ('history','used_responses')}
def main():
    sessions={}
    for idx,(code,title,inputs) in enumerate(SCENARIOS,1):
        sessions[code]={'id':code,'title':title,'seed':20260+idx,'opening':bot.rules['opening'],
          'turns':[],'memory':{'used_responses':{bot.rules['opening']},
                 'history':[{'speaker':'bot','message':bot.rules['opening']}]},
          'random_state':random.Random(20260+idx).getstate()}
    start=time.monotonic(); utc=datetime.now(timezone.utc).isoformat()
    schedule=sorted((second,code,msg) for code,_,inputs in SCENARIOS for second,msg in inputs)
    print(f"Started six timed runs at {utc}",flush=True)
    for target, code, message in schedule:
        time.sleep(max(0,start+target-time.monotonic()))
        s=sessions[code]; random.setstate(s['random_state'])
        arrival=time.monotonic(); answer=bot.reply(message,s['memory']); completed=time.monotonic()
        s['random_state']=random.getstate()
        s['turns'].append({'scheduled_s':target,'input_s':arrival-start,'output_s':completed-start,
             'latency_ms':(completed-arrival)*1000,'tester':message,'alex':answer,'state':json.loads(json.dumps(state(s['memory'])))})
        if code=='S6':
            print(f"{target:3} s: all six scheduled turns completed",flush=True)
    time.sleep(max(0,start+180-time.monotonic()))
    elapsed=time.monotonic()-start
    for s in sessions.values():
        del s['memory']; del s['random_state']
    data={'protocol':'Timed 180-second concurrent scripted simulations; all testers are authored inputs; actual final Python engine replies; no humans, no relay, no pacing delay in engine.',
          'started_utc':utc,'elapsed_s':elapsed,'duration_s':180,'sessions':list(sessions.values())}
    path=ROOT / 'timed_results.generated.json'
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(f"Finished {elapsed:.3f}s; {sum(len(s['turns']) for s in sessions.values())} customer turns. Results: {path}",flush=True)
if __name__=='__main__':main()
