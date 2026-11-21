import json,os,re,subprocess,glob
import numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=2)
SCORE=re.compile(r'(\d+(?:[.,]\d)?|eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn)\s*(?:von|/|aus)\s*(?:10|zehn)|punkte',re.I)
def load(p):
    out=subprocess.run(["ffmpeg","-v","quiet","-i",p,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32)
n=0
for f in sorted(glob.glob('transcripts/*.json')):
    t=json.load(open(f))
    if 'tail' in t: continue
    i=t['id']; text=t['text']
    if len(text)<200 or SCORE.search(text[int(len(text)*0.55):]):
        t['tail']=None; json.dump(t,open(f,'w'),ensure_ascii=False); continue
    w=f'audio/{i}.wav'
    if not os.path.exists(w):
        subprocess.run(['yt-dlp','--impersonate','chrome','-q','-f','bestaudio/best','-x','--audio-format','wav','--postprocessor-args','ffmpeg:-ar 16000 -ac 1','-o',f'audio/{i}.%(ext)s',f'https://www.tiktok.com/@florganized/video/{i}'],capture_output=True)
    if not os.path.exists(w): continue
    a=load(w)
    segs,_=m.transcribe(a[-16000*30:],language="de",beam_size=1,vad_filter=False,condition_on_previous_text=False,repetition_penalty=1.1)
    t['tail']=' '.join(s.text.strip() for s in segs)
    json.dump(t,open(f,'w'),ensure_ascii=False); n+=1
    os.remove(w)
print('TAILFIX DONE',n,flush=True)
