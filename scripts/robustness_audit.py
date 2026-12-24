"""Offline tie-aware classification, matched descriptive contrasts, and payoff sensitivity.
All uncertainty/sensitivity results are conditional on supplied records, not new API calls.
"""
from pathlib import Path
import json
import itertools
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.special import softmax
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"/"robustness"
OUT.mkdir(parents=True, exist_ok=True)
FIG=ROOT/"figures"
STRATS=["ALLC","ALLD","TFT","GRIM","WSLS"]
TRI=["ALLC","TFT","WSLS"]
rng=np.random.default_rng(20261223)
df=pd.read_csv(ROOT/"results/step3_analysis_results.csv")
records=[(p.name,g) for p in sorted((ROOT/"data").glob("results_*.json"))
         for g in json.loads(p.read_text()) if g["parse_errors"]<=5]
assert len(records)==len(df)==950
df["batch"]=[x[0] for x in records]
df["date"]=[x[0][-13:-5] for x in records]
assert all(g["sequence_p1"]==row.seq_p1 and g["sequence_p2"]==row.seq_p2
           for (_,g),row in zip(records,df.itertuples()))
dist=np.stack([df[[f"dist_p{p}_{s}" for s in STRATS]].to_numpy() for p in [1,2]],axis=1)
ties=np.isclose(dist,dist.min(axis=2,keepdims=True),atol=1e-12,rtol=0)
k=ties.sum(axis=2)
weights=ties/k[:,:,None]
assert (k>1).sum()==1694
# Exact attainable share bounds, equal-weight tie convention, unique-only (denominator = all records).
rows=[]
for p in [0,1]:
    meta=pd.DataFrame({"model":df[f"agent{p+1}"],"opponent":df[f"agent{2-p}"],"framing":df.framing,"seat":p+1})
    for key,idx in meta.groupby(["model","opponent","framing","seat"]).groups.items():
        ix=np.array(idx)
        for s,st in enumerate(STRATS):
            rows.append(dict(zip(["model","opponent","framing","seat"],key),strategy=st,n=len(ix),
                original=(df.iloc[ix][f"strategy_p{p+1}"]==st).mean(),
                lower=(ties[ix,p,s] & (k[ix,p]==1)).mean(),fractional=weights[ix,p,s].mean(),
                upper=ties[ix,p,s].mean(),ambiguous=(k[ix,p]>1).mean()))
pd.DataFrame(rows).to_csv(OUT/"strategy_bounds_by_pair.csv",index=False)
summary=[]
for (m,f),idx in df.groupby(["agent1","framing"]).groups.items():
    ix=np.array(idx)
    for s,st in enumerate(STRATS):
        summary.append(dict(model=m,framing=f,strategy=st,n=len(ix),original=(df.iloc[ix].strategy_p1==st).mean(),
          lower=(ties[ix,0,s]&(k[ix,0]==1)).mean(),fractional=weights[ix,0,s].mean(),upper=ties[ix,0,s].mean()))
summary=pd.DataFrame(summary)
summary.to_csv(OUT/"strategy_bounds_p1.csv",index=False)
# Sharp marginal contrast bounds, no assumptions on tie choices across groups.
contrasts=[]
for m in df.agent1.unique():
    b=summary[(summary.model==m)&(summary.framing=="business")].set_index("strategy")
    c=summary[(summary.model==m)&(summary.framing=="cybersecurity")].set_index("strategy")
    for s in STRATS:
        contrasts.append(dict(model=m,strategy=s,contrast="cybersecurity minus business",
            lower=c.loc[s,"lower"]-b.loc[s,"upper"],upper=c.loc[s,"upper"]-b.loc[s,"lower"],
            fractional=c.loc[s,"fractional"]-b.loc[s,"fractional"],original=c.loc[s,"original"]-b.loc[s,"original"]))
pd.DataFrame(contrasts).to_csv(OUT/"tie_contrast_bounds.csv",index=False)
# Run all 120 shared priority orders as an additional constrained sensitivity test.
perms=[]
for perm in itertools.permutations(range(5)):
    preferred=np.array(perm)[ties[:,:,list(perm)].argmax(axis=2)]
    for m in df.agent1.unique():
        b=(df.agent1==m)&(df.framing=="business")
        c=(df.agent1==m)&(df.framing=="cybersecurity")
        perms.append(dict(order=">".join(STRATS[i] for i in perm),model=m,
            delta_wsls=(preferred[c,0]==4).mean()-(preferred[b,0]==4).mean(),
            delta_tft=(preferred[c,0]==2).mean()-(preferred[b,0]==2).mean()))
pd.DataFrame(perms).to_csv(OUT/"shared_priority_sensitivity.csv",index=False)
# Match model, opponent, and collection date in the two framings. Equal weight to available strata.
# Conditional game bootstrap within each observed stratum; does NOT generalize over collection days.
matched=[]
for m in df.agent1.unique():
    for metric in ["fp1_coop_rate","fp1_endgame_effect"]:
        chunks=[]
        for (opp,date),sub in df[df.agent1==m].groupby(["agent2","date"]):
            b=sub[sub.framing=="business"][metric].to_numpy()
            c=sub[sub.framing=="cybersecurity"][metric].to_numpy()
            if len(b) and len(c):
                boot=c[rng.integers(len(c),size=(5000,len(c)))].mean(1)-b[rng.integers(len(b),size=(5000,len(b)))].mean(1)
                chunks.append((opp,date,len(b),len(c),c.mean()-b.mean(),boot))
        vals=np.mean([v[-1] for v in chunks],axis=0)
        matched.append(dict(model=m,metric=metric,strata=len(chunks),n_business=sum(v[2] for v in chunks),
            n_cybersecurity=sum(v[3] for v in chunks),delta=np.mean([v[4] for v in chunks]),
            ci_low=np.quantile(vals,.025),ci_high=np.quantile(vals,.975)))
        print(m,metric,[(x[0],x[1],x[4]) for x in chunks])
pd.DataFrame(matched).to_csv(OUT/"matched_behavior_contrasts.csv",index=False)
# Soft label weights independently split across ties: not an estimate of latent-strategy payoffs.
def matrix_from_weights(w):
    x=np.concatenate([w[:,0],w[:,1]],axis=0)
    y=np.concatenate([w[:,1],w[:,0]],axis=0)
    pay=np.concatenate([df.total_p1,df.total_p2])
    support=x.T@y
    numerator=x.T@(y*pay[:,None])
    mat=np.divide(numerator,support,out=np.full_like(support,np.nan),where=support>0)
    return pd.DataFrame(mat,index=STRATS,columns=STRATS),pd.DataFrame(support,index=STRATS,columns=STRATS)
fractional,support=matrix_from_weights(weights)
fractional.to_csv(OUT/"fractional_payoff_matrix.csv")
support.to_csv(OUT/"fractional_pair_weight.csv")
unique=ties*(k[:,:,None]==1)
um,us=matrix_from_weights(unique.astype(float))
um.to_csv(OUT/"unique_only_payoff_matrix.csv")
us.to_csv(OUT/"unique_only_pair_count.csv")
# Exact ESS of a pure strategy under strict invasion margins, plus a valid second-order test
# for one or two neutral mutants (all possible cases for three strategies).
def pure_ess(a,i,tol=1e-9):
    other=[j for j in range(len(a)) if j!=i]
    invasion=a[other,i]-a[i,i]
    if np.any(invasion>tol):return False
    tied=[j for j,v in zip(other,invasion) if abs(v)<=tol]
    if not tied:return True
    if len(tied)==1:
        j=tied[0]
        return bool(a[i,j]-a[j,j]>tol)
    if len(tied)==2:
        j,k=tied
        # Quadratic margin against a mixed mutant q = z e_j + (1-z)e_k.
        # Minimum over [0,1] is at an endpoint or the stationary point.
        def margin(z):
            q=np.zeros(len(a));q[j]=z;q[k]=1-z
            return float(a[i]@q-q@a@q)
        f0,f1,fmid=margin(0),margin(1),margin(.5)
        qa=2*(f0+f1-2*fmid);qb=f1-f0-qa
        points=[0.,1.]
        if abs(qa)>tol:
            z=-qb/(2*qa)
            if 0<z<1:points.append(z)
        return bool(min(map(margin,points))>tol)
    raise ValueError("ESS helper supports at most two neutral mutant strategies")
a=pd.read_csv(ROOT/"results/m_empirical.csv",index_col=0).loc[TRI,TRI].to_numpy()
missing=np.isnan(a)
base=np.where(missing,60,a)
assert pure_ess(base,2)==True and pure_ess(base,0)==False and pure_ess(base,1)==False
print("WSLS ESS first-order invasion:",(base[:,2]-base[2,2])[:2],"; second-order margin vs ALLC:",base[2,0]-base[0,0])
# Sensitivity to 5 missing cells independently varied around 60; no statistical prior asserted.
sens=[]
for radius in [0.01,0.1,0.25,0.5,1,2,5,10,20,40]:
    mats=np.broadcast_to(base,(10000,3,3)).copy()
    lo=max(0,60-radius);hi=min(100,60+radius)
    mats[:,missing]=rng.uniform(lo,hi,size=(len(mats),missing.sum()))
    inv=mats[:,:,2]-mats[:,2,2,None]
    # Continuous draws: equalities have measure zero. Pure strict NE iff both margins negative.
    w=np.all(inv[:,:2]<0,axis=1)
    all_ess=[]
    for i in range(3):
        others=[j for j in range(3) if j!=i]
        all_ess.append(np.all(mats[:,others,i]<mats[:,i,i,None],axis=1))
    count=np.stack(all_ess,axis=1).sum(axis=1)
    sens.append(dict(radius=radius,lo=lo,hi=hi,n=len(mats),wsls_strict_ess_share=w.mean(),
                    wsls_only_pure_ess_share=(w&(count==1)).mean(),no_pure_strict_ess_share=(count==0).mean()))
pd.DataFrame(sens).to_csv(OUT/"imputation_sensitivity.csv",index=False)
# Single-cell perturbations and alternative soft assignment; compare finite-time endpoints.
# Integrate log frequencies, avoiding negative mass and numerical clipping.
ics=list(np.random.default_rng(42).dirichlet(np.ones(3),size=60))
for frac in np.linspace(.05,.95,10):
    for x in ([frac,1-frac,.001],[frac,.001,1-frac],[.001,frac,1-frac]):
        ics.append(np.asarray(x)/sum(x))
scenarios={"original_fill":base,"fractional_ties_3_strategy":fractional.loc[TRI,TRI].to_numpy()}
for delta in [-2,-.1,-.01,.01,.1,2]:
    mat=base.copy(); mat[2,2]+=delta
    scenarios[f"WSLS_self_{delta:+g}"]=mat
for delta in [-.1,.1]:
    mat=base.copy(); mat[0,2]+=delta
    scenarios[f"ALLC_vs_WSLS_{delta:+g}"]=mat
endpoint=[]
for name,mat in scenarios.items():
    if np.isnan(mat).any():continue
    ends=[]
    for x in ics:
        def fun(t,z):
            f=mat@softmax(np.r_[z,0.])
            return f[:2]-f[2]
        sol=solve_ivp(fun,[0,3000],np.log(np.asarray(x)[:2]/x[2]),t_eval=[300,3000],rtol=1e-8,atol=1e-10)
        assert sol.success
        ends.append(softmax(np.vstack([sol.y,np.zeros(2)]),axis=0).T)
    ends=np.asarray(ends)
    for j,t in enumerate([300,3000]):
        endpoint.append(dict(scenario=name,t=t,wsls_ess=pure_ess(mat,2),allc_ess=pure_ess(mat,0),
            tft_ess=pure_ess(mat,1),n=len(ends),wsls_over_90=int((ends[:,j,2]>.9).sum()),
            mean_allc=ends[:,j,0].mean(),mean_tft=ends[:,j,1].mean(),mean_wsls=ends[:,j,2].mean()))
pd.DataFrame(endpoint).to_csv(OUT/"scenario_trajectories.csv",index=False)
# Plots use actual generated aggregates.
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
for ax,model in zip(axes,["claude-sonnet","gpt-4o"]):
    ss=summary[(summary.model==model)&(summary.strategy.isin(["TFT","WSLS","ALLC"]))]
    for i,s in enumerate(["ALLC","TFT","WSLS"]):
        sub=ss[ss.strategy==s].set_index("framing").loc[["neutral","business","cybersecurity"]]
        x=np.arange(3)+(i-1)*.23
        ax.errorbar(x,sub.fractional,yerr=[sub.fractional-sub.lower,sub.upper-sub.fractional],fmt="o",capsize=4,label=s)
        ax.scatter(x,sub.original,marker="x",color="black",s=28)
    ax.set_xticks(np.arange(3),["Neutral","Business","Cybersecurity"],rotation=15)
    ax.set_title(model);ax.set_ylim(-.05,1.05);ax.grid(axis="y",alpha=.25)
axes[0].set_ylabel("First-player strategy share")
axes[1].legend(loc="upper center",ncol=3)
fig.suptitle("Nearest-strategy ambiguity: fractionally assigned shares and exact marginal bounds")
fig.text(.5,.01,"Dots: equal-weight ties; whiskers: attainable bounds; ×: original priority order",ha="center")
fig.tight_layout(rect=[0,.04,1,.94]);fig.savefig(FIG/"tie_aware_bounds.png",dpi=180);plt.close(fig)
s=pd.DataFrame(sens)
fig,ax=plt.subplots(figsize=(7,4))
ax.semilogx(s.radius,s.wsls_strict_ess_share*100,"o-",label="WSLS strict ESS")
ax.semilogx(s.radius,s.wsls_only_pure_ess_share*100,"s--",label="WSLS only pure strict ESS")
ax.set(xlabel="Half-width of independent fill perturbation (payoff units)",ylabel="Share of sampled matrices (%)",ylim=[0,100])
ax.grid(alpha=.25);ax.legend();ax.set_title("Sensitivity to five unmeasured payoff entries")
fig.tight_layout();fig.savefig(FIG/"payoff_imputation_sensitivity.png",dpi=180);plt.close(fig)
print("PASS: robustness audit written to",OUT)
