import json,os,shutil,subprocess
from concurrent.futures import ThreadPoolExecutor
m=json.load(open('mismatch.json'))
def dl(i):
    out=f'audio/{i}.wav'
    tmp=f'retry2/{i}.wav'
    for a in range(3):
        subprocess.run(['yt-dlp','--impersonate','chrome','-q','-f','b[acodec!=none]','-S','+res,+br','-x','--audio-format','wav',
          '--postprocessor-args','ffmpeg:-ar 16000 -ac 1','-o',f'retry2/{i}.%(ext)s',f'https://www.tiktok.com/@florganized/video/{i}'],capture_output=True)
        if os.path.exists(tmp): break
    if os.path.exists(tmp):
        shutil.move(tmp,out); return True
    return False
ids=m['wav_mismatch']+m['done_bad']
with ThreadPoolExecutor(3) as ex: res=list(ex.map(dl,ids))
print('redownloaded',sum(res),'of',len(ids))
# invalidate done-bad transcripts so the transcriber redoes them
for i in m['done_bad']:
    f=f'transcripts/{i}.json'
    if os.path.exists(f) and os.path.exists(f'audio/{i}.wav'): shutil.move(f,f'old_transcripts/{i}.json')
json.dump(m['done_bad'],open('redo_ids.json','w'))
