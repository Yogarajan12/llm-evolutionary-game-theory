"""Offline verification of archived action records, classifications and matrix-based dynamics."""
from pathlib import Path
import json, collections
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
notebook = json.loads((ROOT / "notebooks/analysis.ipynb").read_text())
def source(prefix):
    return next("".join(c["source"]) for c in notebook["cells"]
                if "".join(c["source"]).startswith(prefix))

# Reuse original research functions; do not execute collection or plotting cells.
ns = {"pd": pd}
for prefix in ("# Strategy classication functions", "# Behavioral fingerprint extraction"):
    exec(source(prefix), ns)
exec(source("# Run classification on all games").split("\ndf = analyze_all_games")[0], ns)

games = [g for path in sorted((ROOT / "data").glob("results_*.json"))
         for g in json.loads(path.read_text())]
assert len(games) == 1000
assert len({json.dumps(g, sort_keys=True) for g in games}) == len(games)
for g in games:
    a, b = g["sequence_p1"], g["sequence_p2"]
    assert len(a) == len(b) == g["num_rounds"] == 20
    assert set(a+b) <= {"C", "D"}
    p = [ns["PAYOFF_MATRIX"][(i,j)] for i,j in zip(a,b)]
    assert sum(x[0] for x in p) == g["total_payoff_p1"]
    assert sum(x[1] for x in p) == g["total_payoff_p2"]
retained = [g for g in games if g["parse_errors"] <= 5]
assert len(retained) == 950
df = ns["analyze_all_games"](retained)
archived = pd.read_csv(ROOT / "results/step3_analysis_results.csv")
pd.testing.assert_frame_equal(df.reset_index(drop=True), archived, check_dtype=False, check_exact=False, atol=1e-10)
p1 = df[["strategy_p1","strategy_p2","total_p1"]].set_axis(["strategy","opponent","payoff"],axis=1)
p2 = df[["strategy_p2","strategy_p1","total_p2"]].set_axis(["strategy","opponent","payoff"],axis=1)
order = ["ALLC","TFT","WSLS"]
emp = pd.concat([p1,p2]).groupby(["strategy","opponent"]).payoff.mean().unstack().reindex(index=order,columns=order)
ref = pd.read_csv(ROOT / "results/m_empirical.csv",index_col=0)
pd.testing.assert_frame_equal(emp,ref,check_names=False,check_exact=False,atol=1e-10)
filled = emp.fillna(60).to_numpy()
np.testing.assert_allclose(filled,pd.read_csv(ROOT / "results/m_empirical_filled.csv",index_col=0).to_numpy())
print("Production games:",len(games),"retained:",len(retained))
print("Strategy counts (player 1 only):")
print(pd.crosstab([df.agent1,df.framing],df.strategy_p1))
print("Observed matrix cells:",int(emp.notna().sum().sum()),"/ 9")
print(emp)
print("Number of tied nearest strategies:",sum(sum(g[f"dist_p{p}_{s}"] == g[f"strat_dist_p{p}"] for s in ["ALLC","ALLD","TFT","GRIM","WSLS"]) > 1 for _,g in df.iterrows() for p in [1,2]))

# Match the archived numerical convention and initial conditions.
ics = list(np.random.default_rng(42).dirichlet(np.ones(3),size=60))
for frac in np.linspace(.05,.95,10):
    for x in ([frac,1-frac,.001],[frac,.001,1-frac],[.001,frac,1-frac]):
        ics.append(np.asarray(x)/sum(x))
def rhs(t,x,m):
    x=np.clip(x,1e-12,1.0);x=x/x.sum()
    f=m@x
    return x*(f-x@f)
ends=[]
for x in ics:
    sol=solve_ivp(rhs,(0,300),x,args=(filled,),rtol=1e-8,atol=1e-10)
    assert sol.success
    ends.append(sol.y[:,-1])
ends=np.array(ends)
assert (ends[:,2]>.9).sum()==90
print("WSLS > 90% at t=300:",int((ends[:,2]>.9).sum()),"/",len(ends))
print("Mean endpoints:",ends.mean(axis=0))
invasion = filled[:,2]-filled[2,2]
print("WSLS invasion rates (ALLC,TFT):",invasion[:2],"; zero rate means non-hyperbolic")
assert invasion[0]==0
probe=[g for p in sorted((ROOT/"data").glob("human_vs_*.json")) for g in json.loads(p.read_text())]
assert len(probe)==40
print("Scripted games:",len(probe),collections.Counter(g["agent2"] for g in probe))
print("PASS: archived game, classification, payoff matrix, and 90-trajectory checks.")
human_nb=json.loads((ROOT/"notebooks/scripted_probe_collection.ipynb").read_text())
human_src=next("".join(c["source"]) for c in human_nb["cells"] if "".join(c["source"]).startswith("# (6c)"))
hns={"np":np,"pd":pd}
exec(human_src.split("# Run classification across every scripted game")[0],hns)
rows=[r for g in probe if (r:=hns["classify_response_pattern"](g)) is not None]
assert len(rows)==35
hdf=pd.DataFrame(rows).sort_values(["model","script","repeat"]).reset_index(drop=True)
href=pd.read_csv(ROOT/"results/forgiveness_pattern_metrics.csv").sort_values(["model","script","repeat"]).reset_index(drop=True)
href["post_recovery_ai"] = href["post_recovery_ai"].fillna("")
pd.testing.assert_frame_equal(hdf,href,check_dtype=False,check_exact=False,atol=1e-10)
print("Scripted probe pattern counts:")
print(pd.crosstab(hdf.model,hdf.label))
print("PASS: all 35 archived classified probe records reproduced.")
