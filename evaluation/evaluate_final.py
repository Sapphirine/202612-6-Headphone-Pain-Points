"""Evaluate frozen labels; do not revise labels after viewing predictions."""
import csv,json,hashlib,collections
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
ASPECTS=['battery','sound','comfort','connectivity','durability']
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,rs):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
source=OUT/'Frozen_Label_Source_224.csv'
raw_pred=OUT/'Frozen_Predictions_400.jsonl'
allgold=read(source)
gold=[dict(r) for r in allgold if r['scope_status']=='include']
assert len(gold)==218
for r in gold:
    assert all(r['label_'+a] in ['0','1'] for a in ASPECTS)
    r['annotation_status']='complete'
    r['human_verified']='yes_user_reported'
    r['verification_provenance']='User stated labels verified; accepted six exclusions on 2026-12-09. No separate edited file supplied.'
save('Verified_Test_218.csv',gold)
excluded=[dict(r) for r in allgold if r['scope_status']!='include']
assert len(excluded)==6
save('Excluded_Test_6.csv',excluded)
ps=[json.loads(x) for x in raw_pred.open() if x.strip()]
assert len(ps)==len({str(r['review_id']) for r in ps})==400
lookup={str(r['review_id']):r for r in ps}
assert all(r['review_id'] in lookup for r in gold)
audit=[];binary=[];detailed=[]
for g in gold:
    rid=g['review_id'];p=lookup[rid];assert isinstance(p['baseline'],dict)
    entries=p.get('llm');reasons=[];valid=[]
    if not isinstance(entries,list):reasons.append('null_or_nonlist_output')
    else:
        for e in entries:
            if not isinstance(e,dict) or not isinstance(e.get('aspect'),str) or e.get('sentiment') not in ('negative','positive','mixed','neutral'):
                reasons.append('malformed_entry');continue
            valid.append(e)
    validrow=not reasons
    audit.append(dict(review_id=rid,llm_schema_valid=validrow,issues=';'.join(sorted(set(reasons))),
                      unsupported_aspects=';'.join(sorted({e['aspect'] for e in valid if e['aspect'] not in ASPECTS})),
                      empty_list=isinstance(entries,list) and not entries))
    b=dict(review_id=rid)
    for a in ASPECTS:
        base=int(a in p['baseline'])
        # End-to-end: malformed entries yield no extracted negative for that entry.
        # A failed full response is not removed from the denominator.
        neg=int(any(e['aspect']==a and e['sentiment'] in ('negative','mixed') for e in valid))
        strict=int(any(e['aspect']==a and e['sentiment']=='negative' for e in valid))
        b['baseline_'+a]=base;b['llm_'+a]=neg
        detailed.append(dict(review_id=rid,parent_asin=g['parent_asin'],product_title=g['product_title'],
                             aspect=a,gold=int(g['label_'+a]),baseline=base,llm=neg,llm_negative_only=strict,
                             llm_schema_valid=validrow,
                             baseline_evidence=p['baseline'].get(a,''),
                             llm_entries=json.dumps([e for e in valid if e['aspect']==a],ensure_ascii=False),
                             gold_evidence=g['evidence_notes'],text=g['text']))
    binary.append(b)
save('Predictions_Test_218.csv',binary);save('Prediction_Quality_Audit.csv',audit)
save('Per_Review_Aspect_Results.csv',detailed)
save('Error_Cases.csv',[r for r in detailed if r['gold']!=r['baseline'] or r['gold']!=r['llm']])
metrics=[]
validids={r['review_id'] for r in audit if r['llm_schema_valid']}
for scenario in ['all_218_negative_or_mixed','all_218_negative_only','common_schema_valid_subset']:
    dd=[r for r in detailed if scenario!='common_schema_valid_subset' or r['review_id'] in validids]
    for method in ['baseline','llm']:
        for a in ASPECTS:
            rr=[r for r in dd if r['aspect']==a]
            key='llm_negative_only' if method=='llm' and scenario=='all_218_negative_only' else method
            tp=sum(r['gold']==1 and r[key]==1 for r in rr);fp=sum(r['gold']==0 and r[key]==1 for r in rr)
            fn=sum(r['gold']==1 and r[key]==0 for r in rr);tn=sum(r['gold']==0 and r[key]==0 for r in rr)
            metrics.append(dict(scenario=scenario,method=method,aspect=a,n_reviews=len(rr),
                                gold_negative=tp+fn,tp=tp,fp=fp,fn=fn,tn=tn,
                                precision=tp/(tp+fp) if tp+fp else 0,
                                recall=tp/(tp+fn) if tp+fn else 0,
                                f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0))
save('All_Scenarios_Metrics.csv',metrics)
main=[r for r in metrics if r['scenario']=='all_218_negative_or_mixed'];save('Final_Test_Metrics.csv',main)
summary=[]
for scenario in dict.fromkeys(r['scenario'] for r in metrics):
    for method in ['baseline','llm']:
        rs=[r for r in metrics if r['scenario']==scenario and r['method']==method]
        summary.append(dict(scenario=scenario,method=method,n_reviews=rs[0]['n_reviews'],macro_f1=sum(r['f1'] for r in rs)/5))
save('Macro_F1_Summary.csv',summary)
manifest=dict(n_test_reviews=218,excluded_reviews=6,n_aspect_decisions=1090,
              n_prediction_rows=400,llm_schema_invalid=sum(not r['llm_schema_valid'] for r in audit),
              llm_schema_valid=len(validids),label_source='AI drafted, human review reported by user',
              label_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              prediction_sha256=hashlib.sha256(raw_pred.read_bytes()).hexdigest(),
              labels_modified_after_reading_predictions=False,
              prediction_source='https://drive.google.com/file/d/12gKjvXNkE-MMax5ZxP9XdhGPn9-RgIcv/view',
              prediction_modified_time='2026-12-08T22:46:15.288Z',
              model_version_and_prompt='Not provided; not independently verified',
              notes='Main scenario counts negative and mixed as a negative-aspect prediction. No post-hoc alias remapping, evidence filtering or reparsing of raw generations. Invalid entries extract no negative; failures remain in denominator. Shared-valid-subset and strict-negative scenarios are sensitivity analyses, not replacements for primary scores.')
(OUT/'Evaluation_Manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps({'summary':summary,'audit':manifest},ensure_ascii=False,indent=2))
