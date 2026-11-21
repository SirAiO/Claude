import json,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor
rows=[json.loads(l) for l in open('list.jsonl')]
ids=[r['id'] for r in rows]
def dl(i):
    if os.path.exists(f'transcripts/{i}.json') or os.path.exists(f'audio/{i}.wav'): return
    for attempt in range(3):
        r=subprocess.run(['yt-dlp','--impersonate','chrome','-q','-f','bestaudio/best','-x','--audio-format','wav',
            '--postprocessor-args','ffmpeg:-ar 16000 -ac 1','-o',f'audio/{i}.%(ext)s',f'https://www.tiktok.com/@florganized/video/{i}'],capture_output=True,text=True)
        if os.path.exists(f'audio/{i}.wav'): return
        time.sleep(3*(attempt+1))
    open(f'audio/{i}.fail','w').write(r.stderr[-500:])
os.makedirs('audio',exist_ok=True)
# keep downloads only a bit ahead of the transcriber
with ThreadPoolExecutor(3) as ex:
    for i in ids:
        ex.submit(dl,i)
