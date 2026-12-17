import csv,json,re,collections,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'data';out=ROOT/'scope';out.mkdir(exist_ok=True)
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,rows,fields=None):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
meta={}
for line in (out/'matched_official_metadata.jsonl').open():
 r=json.loads(line);meta[r['parent_asin']]=r
b=read(src/'baseline_by_product.csv');sample=read(src/'label_sample_400.csv');counts={r['parent_asin']:int(r['n_reviews']) for r in b}
accessory_cats={'Adapters','Cases','Earpads','Extension Cords','Headphone Accessories','Headphone Stands','Cables','Headphone Cables'}
# Conservative rules: use product-level taxonomy and title, never review sentiment.
accessory=re.compile(r'\b(replacement (?:audio |headphone |aux |earphone )?cables?|extension cables?|extension cords?|headphone (?:splitter|stand|hanger|holder)|ear ?pads?|ear cushions?|ear ?tips?|replacement ear ?hooks?|case cover|protective case|carrying case|charging case only|replacement charging case|bluetooth (?:transmitter|receiver)|(?:audio|headphone|headset|usb c|usb-c|jack) adapter)\b',re.I)
headcat={'Headphones & Earbuds','Earbud Headphones','Over-Ear Headphones','On-Ear Headphones','Headsets','Computer Headsets','Gaming Headsets','Bluetooth Headsets','Cell Phone Headsets','Car Headphones','Open-Ear Headphones','Headphones','Headsets & Microphones'}
rows=[]
for pid,n in sorted(counts.items()):
 r=meta.get(pid);status='uncertain';reason='No Electronics metadata match';title='';cats=[]
 if r:
  title=r.get('title') or '';cats=r.get('categories') or [];prefix=re.split(r'\b(?:with|for|compatible)\b',title,1,flags=re.I)[0];hit=accessory.search(prefix);ishead=bool(re.search(r'\b(headphones?|earbuds?|earphones?|headsets?|airpods?)\b',prefix,re.I))
  if accessory_cats.intersection(cats):
   if ishead and not hit:status='uncertain';reason='Conflict: headphone title and accessory taxonomy'
   else:status='exclude';reason='Accessory taxonomy: '+','.join(sorted(accessory_cats.intersection(cats)))
  elif hit:status='exclude';reason='Accessory title phrase: '+hit.group(0)
  elif headcat.intersection(cats) and re.search(r'\b(headphones?|earbuds?|earphones?|headsets?|airpods?)\b',title,re.I):status='include';reason='Headphone/headset taxonomy and title agree'
  elif not cats or ishead:status='uncertain';reason='Missing or conflicting taxonomy'
  elif not headcat.intersection(cats):status='exclude';reason='Outside headphone/headset taxonomy'
  else:reason='Headphone taxonomy but ambiguous title'
 # Analyst review of ambiguous sample product titles (no review sentiment used).
 reviewed_include={'B001E1UJFU','B009OT53AA','B00HCGPD4I','B00JJNQG98','B06XHBL676','B082D95KNW','B0868LQ91R','B08Q2RBN1C','B09V914Y2T','B0C337TNGS','B0C338S8M7'}
 reviewed_exclude={'B003DZ166Q','B003MX4D0U','B0048IW030','B004C51HRY','B00EX9J9SI','B01CARPD20','B01MS4RTWM','B01ND407NV','B06XJLZS76','B076WX9FXQ','B07C94MDLG','B07QW7F2DB','B07T35Q2XW','B07W4GJGCM','B081CDDL1P','B08H7VZDTZ','B08HK2N3HP','B08MTQDYQ3','B08T1L3KZL','B096L9W8RW','B09MFDQVRG','B09SJWRM95','B09SVJGMN1','B09TPFQ6X6','B0B12Q4HFN','B0B98Y9B2J','B0BRYVZ6VN','B0BVGF6PTC','B0BX9DCWBG'}
 method='metadata_rules_v1'
 if pid in reviewed_include:status='include';reason='Analyst reviewed metadata title: complete audio headphone/headset';method='metadata_title_review'
 if pid in reviewed_exclude:status='exclude';reason='Analyst reviewed metadata title: accessory or unrelated product';method='metadata_title_review'
 if pid=='B010PHUAZW':status='uncertain';reason='Conflicting adapter/headphone title';method='metadata_title_review'
 rows.append(dict(parent_asin=pid,product_title=title,product_categories=' > '.join(cats),store=(r or {}).get('store') or '',n_reviews=n,scope_status=status,scope_reason=reason,decision_method=method,metadata_source='Amazon Reviews 2023 / Electronics'))
lookup={r['parent_asin']:r for r in rows};write('all_products_scope.csv',rows)
write('sample_products_scope.csv',[r for r in rows if r['parent_asin'] in {s['parent_asin'] for s in sample}])
merged=[]
for i,r in enumerate(sample):
 m=lookup[r['parent_asin']]
 merged.append({**r,'split':'dev' if i<100 else 'test','product_title':m['product_title'],'product_categories':m['product_categories'],'scope_status':m['scope_status'],'scope_reason':m['scope_reason'],'evidence_notes':'','annotation_status':''})
write('dev_100_with_product_info.csv',merged[:100]);write('test_300_with_product_info.csv',merged[100:]);write('sample_excluded_or_uncertain.csv',[r for r in merged if r['scope_status']!='include'],list(merged[0]))
keep=[r for r in b if lookup[r['parent_asin']]['scope_status']=='include']
for r in keep:r['product_title']=lookup[r['parent_asin']]['product_title']
write('baseline_by_product_headphones_RULE_FILTERED.csv',keep)
write('baseline_chart_products_n20_RULE_FILTERED.csv',[r for r in keep if int(r['n_reviews'])>=20],list(keep[0]))
agg=[]
for a in ['battery','sound','comfort','connectivity','durability']:
 rs=[r for r in keep if r['aspect']==a];n=sum(int(r['n_reviews']) for r in rs);neg=sum(int(r['neg_reviews']) for r in rs)
 agg.append(dict(aspect=a,n_reviews=n,neg_reviews=neg,complaint_rate=neg/n if n else '',scope='metadata_rules_v1_include_only'))
write('baseline_overall_headphones_RULE_FILTERED.csv',agg)
report={'all_product_scope':dict(collections.Counter(r['scope_status'] for r in rows)),'all_review_scope':{s:sum(r['n_reviews'] for r in rows if r['scope_status']==s) for s in ['include','exclude','uncertain']},'sample_scope_by_split':{split:dict(collections.Counter(r['scope_status'] for r in merged if r['split']==split)) for split in ['dev','test']},'metadata_matches':len(meta),'metadata_source':'https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/meta_categories/meta_Electronics.jsonl.gz','warning':'Rule-based product scope, not manual sentiment labels. Existing sample rows and split preserved, no replacements.'}
(out/'scope_summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
