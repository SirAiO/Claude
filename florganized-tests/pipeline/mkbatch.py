import json,os,sys,datetime
rows={json.loads(l)['id']:json.loads(l) for l in open('list.jsonl')}
ocr=json.load(open('ocr.json')) if os.path.exists('ocr.json') else {}
done=sorted(f[:-5] for f in os.listdir('transcripts') if f.endswith('.json'))
taken=set()
for f in os.listdir('batches'):
    taken|=set(json.load(open('batches/'+f))['ids'])
size=int(sys.argv[1]); prefix=sys.argv[2]
order=open('order.txt').read().split()
todo=[i for i in order if i in set(done) and i not in taken]
chunk=todo[:size]
if len(chunk)<size and '--force' not in sys.argv: print('not enough',len(chunk)); sys.exit()
items=[]
for i in chunk:
    r=rows[i]; t=json.load(open(f'transcripts/{i}.json'))
    items.append({'id':i,'date':datetime.datetime.fromtimestamp(r['timestamp']).strftime('%Y-%m-%d'),'duration_s':r['duration'],
      'url':f'https://www.tiktok.com/@florganized/video/{i}','views':r.get('view_count'),
      'description':(r['description'] or '')[:600],'cover_ocr':[x for x in ocr.get(i,[]) if not x.startswith('ERR')][:15],
      'transcript':t['text'],'tail':t.get('tail')})
n=len([f for f in os.listdir('batches')])
name=f'batches/{prefix}{n:02d}'
json.dump({'ids':chunk,'items':items},open(name+'.json','w'),ensure_ascii=False,indent=0)
print(name,len(chunk))
