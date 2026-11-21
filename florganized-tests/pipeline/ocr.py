import json,os,sys,requests
from rapidocr_onnxruntime import RapidOCR
ocr=RapidOCR()
rows=[json.loads(l) for l in open('list.jsonl')]
ids=open('order.txt').read().split()
byid={r['id']:r for r in rows}
out={}
if os.path.exists('ocr.json'): out=json.load(open('ocr.json'))
n=0
for i in ids:
    if i in out: continue
    th={t['id']:t['url'] for t in byid[i]['thumbnails']}
    url=th.get('originCover') or th.get('cover')
    p=f'covers/{i}.jpg'
    try:
        if not os.path.exists(p):
            open(p,'wb').write(requests.get(url,timeout=30).content)
        res,_=ocr(p)
        out[i]=[x[1] for x in (res or []) if float(x[2])>0.6]
    except Exception as e:
        out[i]=['ERR '+str(e)[:80]]
    n+=1
    if n%25==0: json.dump(out,open('ocr.json','w'),ensure_ascii=False); print(n,flush=True)
json.dump(out,open('ocr.json','w'),ensure_ascii=False)
print('OCR DONE',flush=True)
