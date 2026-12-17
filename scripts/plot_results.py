"""Recreate evaluation charts from frozen results (no model inference)."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
with (ROOT/'evaluation'/'Final_Test_Metrics.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
aspects=['battery','sound','comfort','connectivity','durability']
fig,ax=plt.subplots(figsize=(9,5))
for offset,method,label,color in [(-.18,'baseline','Keyword baseline','#46688c'),(.18,'llm','LLM','#e59b45')]:
 values=[float(next(r['f1'] for r in rows if r['method']==method and r['aspect']==a)) for a in aspects]
 bars=ax.bar([i+offset for i in range(5)],values,width=.36,label=label,color=color)
 ax.bar_label(bars,fmt='%.3f',padding=3,fontsize=9)
ax.set_xticks(range(5),[a.title() for a in aspects]);ax.set_ylim(0,.75)
ax.set_ylabel('F1');ax.set_title('Same 218 test reviews: F1 by aspect');ax.legend()
fig.tight_layout();fig.savefig(OUT/'aspect_f1.png',dpi=180);plt.close(fig)
with (ROOT/'evaluation'/'Macro_F1_Summary.csv').open(encoding='utf-8-sig') as f:summary=list(csv.DictReader(f))
main=[r for r in summary if r['scenario']=='all_218_negative_or_mixed']
fig,ax=plt.subplots(figsize=(6,4))
bars=ax.bar([r['method'] for r in main],[float(r['macro_f1']) for r in main],color=['#46688c','#e59b45'])
ax.bar_label(bars,fmt='%.3f',padding=3);ax.set_ylim(0,.65);ax.set_ylabel('Macro-F1')
ax.set_title('Primary end-to-end evaluation (n=218)');fig.tight_layout()
fig.savefig(OUT/'macro_f1.png',dpi=180);plt.close(fig)
print('Saved charts to',OUT)
