# Follow-up analyses of the archived game theory study

The original data are unchanged. These new offline analyses address strategy ambiguity, payoff imputation, and mathematical stability. They are not preregistered or independent new runs; all are exploratory follow-up analyses conditional on existing game records. No additional API calls were made.

## 1. Strategy assignment ambiguity

We retained the original normalized distances to all five strategies for each player. For each trajectory let S be the set of nearest strategies. The original classification selects its first member according to a fixed priority. Equal-weight assignment distributes 1/|S| to each member (a sensitivity convention). The exact marginal share lower bound counts only singleton assignments, and the upper bound counts every member-containing set. These extrema are individually attainable, not necessarily jointly attainable across different strategies. For contrasts the sharp marginal lower bound is the second group's lower share minus the first group's upper share; vice versa for the upper bound.

Claude, first player, cybersecurity minus business:
- WSLS: original +44 percentage points, fractional +33 pp, exact bounds [+3.5,+52] pp.
- Across all 120 shared priority orders, WSLS difference is [+9.5,+44] pp. TFT difference spans [-46,0] pp under shared priorities and [-98.5,+54.5] pp under arbitrary ties, so a specific TFT increase/decrease is not identified.
- In matched opponent/date strata (three shared strata, 150 games per framing), equal-weight WSLS difference +22.56 pp; exact bounds [+0.67,+38] pp. One cross-model batch/date is absent because of the original excluded batch; comparisons are conditional on the retained sample.
- GPT-4o's WSLS matched difference has exact bounds [-97,+96] pp; fractional -1 pp. This is not evidence of a uniquely identified strategy or absence of a framing effect.
- Zero games have a singleton nearest strategy for both players. A payoff matrix estimated only from uniquely labeled pairs would therefore be entirely empty.

Direct first-player cooperation, cybersecurity minus business, matched on opponent and date and equal-weighted across observed strata:

| Model | Difference | 95% within-stratum game-bootstrap interval |
|---|---:|---:|
| Claude | +5.90 pp | +5.40 to +6.40 pp |
| GPT-4o | +1.80 pp | +1.15 to +2.45 pp |

Endgame effect (late-five cooperation minus first-15 cooperation) is also less negative in cybersecurity: +23.60 pp for Claude, +7.20 pp for GPT-4o. Bootstrap resampling is within strata, 5,000 draws, seed 20261223; it ignores shared API batch dependencies beyond conditioning on observed strata. With only two matched collection dates, this does not generalize to new days or batches. The model-by-framing contrast is descriptive, not a randomized causal effect.

## 2. Sensitivity of payoff inference

The original hard assignment measures only 4/9 payoff cells. For each of 10,000 matrices per radius, independently replace the five unobserved cells with uniform hypothetical values from [60-r,60+r], clipped to the per-game feasible range [0,100]; keep measured cells fixed. This is a stress test, not a probability distribution estimated from data. For r=0.01, 49.50% of sampled matrices have WSLS as a strict ESS, for r=0.1, 50.87%, and for r=2, 49.50%. For r sufficiently small compared with the TFT invasion margin, the continuous perturbation gives about one-half because W-W and A-W are exchangeable independent draws. The conclusion is not robust to *any* arbitrarily small perturbation: W-W=59.99 makes ALLC a more successful mutant.

Under the equal-weight tie convention, the two players' candidate-set weights are multiplied independently to assign each game's payoff fractionally to strategy pairs. This assumes neither a true latent strategy distribution nor independence in real behavior; it is an explicit alternative assignment rule. The 5-strategy result has no ALLD support. On the same 3-strategy face (ALLC/TFT/WSLS), all entries have positive fractional support; some are induced by exactly the same ambiguous games. The table is not new empirical pair-specific data.

Under this fractional matrix, ALLC is an ESS on that face: all strategies tie against an ALLC resident; ALLC payoff against any mutant is a constant 58.5941, greater than the largest entry of the symmetric part of the TFT/WSLS submatrix (57.7247). Thus the second ESS condition holds for every mutant that assigns any positive mass to TFT/WSLS (the payoff difference scales as the square of that mass). WSLS is not an ESS because ALLC earns 58.5941 against WSLS, exceeding WSLS's self-payoff 57.7247.

Simulations use the original 90 full-support initial states and integrate log frequency ratios to preserve positivity. The archived original matrix reproduces 90/90 >90% WSLS at time 300 (mean 99.7739%). Fractional assignment yields mean WSLS 0.3755%, mean ALLC 99.6222%, and 0/90 WSLS-dominated endpoints. At time 3000 these remain strongly contrasted. A -0.1 shift in W-W retains 90/90 >90% WSLS at both horizons, despite *not* being a pure WSLS ESS; -2 yields 41.28% WSLS. See scenario_trajectories.csv for all scenarios. These are theoretical population simulations, not observed LLM populations.

## 3. Formal stability

See [stability_proof.md](stability_proof.md). In the original filled three-strategy matrix, every mixed mutant with positive TFT weight is strictly worse against a WSLS resident, and an ALLC/WSLS mutant that ties loses the second-order ESS test. Thus WSLS is the unique symmetric Nash equilibrium/ESS in that restricted game, and all full-support continuous-time replicator trajectories converge to it. The zero eigenvalue does not contradict this. This exact result does not survive the imputation or tie-assignment ambiguity.

## Reproduce

Run from repository root:
- python scripts/verify_archive.py
- python scripts/robustness_audit.py
- python scripts/matched_tie_audit.py

All tabular outputs appear in results/robustness and both new figures in figures/. The main sensitivity script takes roughly a minute or more depending on CPU. No model credentials are required. Original archived figures remain historical artifacts; the README uses newly generated audit figures and the conditional results above.

## Next experimental step

Collect LLM games against known scripted strategies with adversarial histories that separate previously tied canonical strategies; balance pairing, model seat and collection batch; measure payoff cells directly; and preregister the strategy mapping plus uncertainty analyses before collecting new outcomes. This would test whether a latent-strategy payoff landscape is empirically identifiable.
