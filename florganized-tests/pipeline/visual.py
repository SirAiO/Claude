import json,os,subprocess,sys,glob
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open('vis_ids.json'))
os.makedirs('vid',exist_ok=True)
def dl(i):
    out=f'vid/{i}.mp4'
    if os.path.exists(out): return
    subprocess.run(['yt-dlp','--impersonate','chrome','-q','-f','b[acodec!=none]','-S','+res,+br','-o',out,f'https://www.tiktok.com/@florganized/video/{i}'],capture_output=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(dl,ids))
print('downloaded',sum(os.path.exists(f'vid/{i}.mp4') for i in ids),'of',len(ids))
