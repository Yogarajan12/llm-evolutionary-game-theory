"""Sharp marginal WSLS assignment bounds within matched opponent/date strata."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
d=pd.read_csv(ROOT/"results/step3_analysis_results.csv")
r=[(p.name,g) for p in sorted((ROOT/"data").glob("results_*.json"))
   for g in json.loads(p.read_text()) if g["parse_errors"]<=5]
assert all(g["sequence_p1"]==row.seq_p1 and g["sequence_p2"]==row.seq_p2 for (_,g),row in zip(r,d.itertuples()))
d["date"]=[p[-13:-5] for p,g in r]
a=d[[f"dist_p1_{s}" for s in ["ALLC","ALLD","TFT","GRIM","WSLS"]]].to_numpy()
t=np.isclose(a,a.min(1,keepdims=True),atol=1e-12,rtol=0)
n=t.sum(1);d["low"]=t[:,4]&(n==1);d["high"]=t[:,4];d["fractional"]=t[:,4]/n
rows=[]
for m,dd in d.groupby("agent1"):
    for (opp,date),g in dd.groupby(["agent2","date"]):
        b=g[g.framing=="business"];c=g[g.framing=="cybersecurity"]
        if len(b) and len(c):
            rows.append(dict(model=m,opponent=opp,date=date,n_business=len(b),n_cybersecurity=len(c),
                lower=c.low.mean()-b.high.mean(),upper=c.high.mean()-b.low.mean(),
                fractional=c.fractional.mean()-b.fractional.mean()))
out=pd.DataFrame(rows)
out.to_csv(ROOT/"results/robustness/matched_tie_bounds_by_stratum.csv",index=False)
print(out.to_string(index=False))
summary=out.groupby("model")[["lower","upper","fractional"]].mean()
summary.to_csv(ROOT/"results/robustness/matched_tie_bounds_summary.csv")
print(summary)
assert summary.loc["claude-sonnet","lower"]>0
