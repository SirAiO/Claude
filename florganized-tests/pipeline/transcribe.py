import json,os,re,subprocess,time
import numpy as np
from faster_whisper import WhisperModel, BatchedInferencePipeline
ids=open('order.txt').read().split()
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4)
bp=BatchedInferencePipeline(model=m)
SCORE=re.compile(r'(\d+(?:[.,]\d)?|eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)\s*(?:von|/|aus)\s*(?:10|zehn)|punkte',re.I)
def load(p):
    out=subprocess.run(["ffmpeg","-v","quiet","-i",p,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32)
def tail_pass(a,secs=30):
    t=a[-16000*secs:]
    segs,_=m.transcribe(t,language="de",beam_size=1,vad_filter=False,condition_on_previous_text=False,repetition_penalty=1.1)
    return ' '.join(s.text.strip() for s in segs)
done=0
for i in ids:
    out=f'transcripts/{i}.json'
    if os.path.exists(out): continue
    w=f'audio/{i}.wav'; f=f'audio/{i}.fail'
    while not (os.path.exists(w) or os.path.exists(f)): time.sleep(2)
    if os.path.exists(f) and not os.path.exists(w): continue
    time.sleep(0.5)
    a=load(w)
    if len(a)<16000:
        json.dump({'id':i,'text':'','segments':[],'tail':None},open(out,'w'))
    else:
        segs,info=bp.transcribe(a,language="de",batch_size=8,beam_size=1,condition_on_previous_text=False,repetition_penalty=1.1,no_repeat_ngram_size=0)
        segs=[{'s':round(s.start,1),'e':round(s.end,1),'t':s.text.strip()} for s in segs]
        text=' '.join(s['t'] for s in segs)
        tail=None
        if len(a)>16000*20 and not SCORE.search(text[int(len(text)*0.55):]):
            tail=tail_pass(a)
        json.dump({'id':i,'text':text,'segments':segs,'tail':tail},open(out,'w'),ensure_ascii=False)
    done+=1
    if done%10==0: print(time.strftime('%H:%M:%S'),'done',done,flush=True)
print('ALL DONE',flush=True)
