import json,os,subprocess,glob,re
from rapidocr_onnxruntime import RapidOCR
ocr=RapidOCR()
ids=json.load(open('vis_ids.json'))
res={}
for i in ids:
    d=f'frames/{i}'; os.makedirs(d,exist_ok=True)
    if not glob.glob(d+'/*.jpg'):
        subprocess.run(['ffmpeg','-v','quiet','-y','-i',f'vid/{i}.mp4','-vf','fps=1/3,scale=540:-1','-q:v','4',f'{d}/f_%03d.jpg'])
    lines=[]
    for f in sorted(glob.glob(d+'/*.jpg')):
        r,_=ocr(f)
        t=[x[1] for x in (r or []) if float(x[2])>0.65 and len(x[1])>1]
        if t: lines.append((os.path.basename(f)[2:5],t))
    res[i]=lines
json.dump(res,open('frame_ocr.json','w'),ensure_ascii=False)
print('done',len(res))
