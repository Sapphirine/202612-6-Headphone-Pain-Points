import csv,gzip,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'data';out=ROOT/'scope'/'matched_official_metadata.jsonl'
with (src/'baseline_by_product.csv').open(encoding='utf-8-sig') as f: ids={r['parent_asin'] for r in csv.DictReader(f)}
found=set();t=time.time()
with gzip.open(ROOT/'data'/'meta_Electronics.jsonl.gz','rt',encoding='utf-8') as f,out.open('w',encoding='utf-8') as w:
 for i,line in enumerate(f,1):
  r=json.loads(line);pid=r.get('parent_asin')
  if pid in ids:
   keep={k:r.get(k) for k in ['parent_asin','title','main_category','categories','store','details']};w.write(json.dumps(keep,ensure_ascii=False)+'\n');found.add(pid)
  if i%200000==0:print('scanned',i,'matched',len(found),'seconds',round(time.time()-t),flush=True)
print('DONE matched',len(found),'missing',len(ids-found),flush=True)
