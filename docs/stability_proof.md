# Mathematical stability of the original filled matrix

This is a conditional result about the specified symmetric, three-strategy population game; it is not a discovery of the underlying LLM strategy game. The matrix is

| row / column | A (ALLC) | T (TFT) | W (WSLS) |
|---|---:|---:|---:|
| A | a = 58.5940766551 | 60* | 60* |
| T | 60* | b = 55.2352297593 | c = 55.0339805825 |
| W | 60* | d = 59.9611650485 | 60* |

Asterisks denote theoretical fills. Let M be this matrix, with symmetric payoff f(p,q)=pᵀMq. The standard ESS test (Maynard Smith and Price) requires for every mutant q ≠ W either f(W,W)>f(q,W), or equality plus f(W,q)>f(q,q). See [Vincent Knight, Game Theory, Replicator Dynamics](https://vknight.org/gtb/chapters/replicator-dynamics/) for this two-condition characterization.

## ESS for all mixed mutants

If the mutant q has positive TFT weight, f(q,W)=60-(60-c)q_T<60=f(W,W).
Otherwise q=(u,0,1-u), 0<u≤1. It ties against W, but f(W,q)=60 and f(q,q)=60-(60-a)u²<60. Thus W is an ESS, even against mixed mutants. This is not a strict symmetric Nash equilibrium because ALLC is a best reply to W. Its tangent eigenvalues (0, c-60) are non-hyperbolic; the linearization alone is inconclusive, not a disproof of ESS.

W is the unique symmetric Nash equilibrium in this three-strategy game: for any population x with T present, f(W,x)-f(T,x)=(d-b)x_T+(60-c)x_W>0; T cannot be in equilibrium support. On the A-W edge with positive A, W beats A by (60-a)x_A>0, ruling out any equilibrium with A in support. Hence W is the unique ESS, conditional on this matrix.

## Global attraction from the interior

Write x=(u,v,w) for A,T,W respectively and A₀=60-a>0, B=d-b>0, C=60-c>0, D=60-d>0.
The replicator equations imply

d log(w/v)/dt = Bv+Cw,

d log(w/u)/dt = A₀u-Dv.

All initially positive frequencies remain positive. Define s=v+w. At u=1, both T and W have fitness 60 and A has fitness a<60. By continuity, there is a fixed neighborhood of u=1 in which both T and W strictly outperform A. Since ds/dt = us (average fitness of T and W minus fitness of A), s cannot enter arbitrarily close to zero from an interior start; s≥min(s(0), ε)>0 for some ε. Thus d log(w/v)/dt ≥ min(B,C) min(s(0),ε)>0. Consequently v/w decays exponentially, so v→0 and ∫v dt is finite. Then log(w/u)=log(w(0)/u(0))+A₀∫u dt−D∫v dt. If ∫u dt diverges, u/w→0. If ∫u dt is finite, nonnegative u has a bounded derivative on the compact simplex, hence u→0. Either way u,v→0 and w→1.

The proof concerns continuous-time replicator dynamics and full-support initial states. On a boundary where W is absent it cannot appear without mutation. This does not imply attraction in an arbitrary finite population, altered payoff matrix, or larger strategy space.

## Fragility

If the imputed W-W payoff decreases from 60 to 59.99, ALLC earns 60 against W and therefore invades W at positive first-order rate 0.01. The ESS condition fails. If instead the W-W payoff increases to 60.01, W is a strict best reply to itself. Likewise, increasing the unmeasured A-W payoff alone by 0.01 invalidates ESS. These examples show that the baseline ESS is not robust to an arbitrarily small perturbation of missing values. The robustness audit samples explicit hypothetical intervals rather than estimating the missing payoffs or assigning a posterior probability.
