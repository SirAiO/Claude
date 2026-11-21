import json,os,subprocess,glob
from concurrent.futures import ThreadPoolExecutor
from rapidocr_onnxruntime import RapidOCR
ids=[]
for f in ('vis_ids.json','vis2_ids.json'):
    for i in json.load(open(f)):
        if i not in ids: ids.append(i)
def dl(i):
    out=f'vid/{i}.mp4'
    if not os.path.exists(out):
        subprocess.run(['yt-dlp','--impersonate','chrome','-q','-f','b[acodec!=none]','-S','+res,+br','-o',out,f'https://www.tiktok.com/@florganized/video/{i}'],capture_output=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(dl,ids))
ocr=RapidOCR(); res={}
for i in ids:
    if not os.path.exists(f'vid/{i}.mp4'): continue
    d=f'endframes/{i}'; os.makedirs(d,exist_ok=True)
    if not glob.glob(d+'/*.jpg'):
        subprocess.run(['ffmpeg','-v','quiet','-y','-sseof','-25','-i',f'vid/{i}.mp4','-vf','fps=2,scale=540:-1','-q:v','4',f'{d}/e_%03d.jpg'])
    lines=[]
    for f in sorted(glob.glob(d+'/*.jpg')):
        r,_=ocr(f)
        t=[x[1] for x in (r or []) if float(x[2])>0.6 and len(x[1])>1]
        if t: lines.append((os.path.basename(f)[2:5],t))
    res[i]=lines
json.dump(res,open('endcard_ocr.json','w'),ensure_ascii=False)
print('done',len(res))
