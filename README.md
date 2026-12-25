# Evolutionary Dynamics of Large Language Model Agents in the Iterated Prisoner's Dilemma

Yogarajan Sivakumar and Gabriel Fanshteyn · Stevens Institute of Technology · AAI 672 research project, 2026

**Do LLMs that look cooperative in pairwise games induce the same population dynamics as idealized game-theoretic strategies?**

Two language-model agents may appear equally cooperative during a short interaction yet respond differently to defection, changes in framing, or a new opponent. The iterated prisoner's dilemma offers a controlled environment for studying these patterns of reciprocity and cooperation. Drawing on **evolutionary game theory**, the analysis connects observed actions to canonical strategy labels and examines how estimated payoffs affect simulated changes in strategy frequencies. Scripted behavioral probes and sensitivity analyses help distinguish conclusions supported by the recorded games from those dependent on assumptions about strategy assignment and unobserved payoffs. For trustworthy multi-agent AI, the lesson is that collective behavior cannot be reliably inferred from isolated interactions or a single strategy classification; long-run predictions require explicit attention to uncertainty in the underlying behavioral evidence.

This project studies GPT-4o and Claude Sonnet in repeated games, classifies their action trajectories against canonical strategies, constructs a payoff matrix from observed outcomes, and simulates how strategy frequencies change under replicator dynamics. Scripted opponents test whether a model resumes cooperation after a defection.

## Results at a glance

- **1,000 production games:** 950 retained under the original parse-error filter, each with 20 rounds, across neutral, business and cybersecurity framings.
- **Robust behavioral finding:** Claude's first-player WSLS-compatible share rises from business to cybersecurity framing under every assignment of tied nearest strategies: +3.5 to +52 percentage points (equal-weight estimate +33 points). Matching opponent and date gives +0.67 to +38 points (equal-weight +22.56). The original strong Tit-for-Tat identification is not robust.
- **Direct behavior:** matching opponent and collection date, Claude's cooperation increases by 5.90 percentage points and GPT-4o's by 1.80 points under cybersecurity versus business framing. These describe observed games rather than establish a causal effect.
- **Conditional evolutionary finding:** the original hard-label, theoretically filled payoff matrix has WSLS as its unique ESS within the three-strategy game. All 90 trajectories exceed 90% WSLS at time 300. Equal-weight assignment of tied labels instead yields an ALLC-dominated simulation. Five of nine original payoff cells were imputed; the original ESS can disappear under a 0.01-unit perturbation.
- **Scripted probes:** 40 games were collected; 35 received a response-pattern label using the original rules. Claude showed 13 TFT-family, 5 Grim and 2 Other labels; GPT-4o showed 15 Grim labels among its 15 classifiable games.

These are **conditional results under the specific protocol**, not evidence that either model implements a unique internal strategy.

## Why nearest-strategy labels need qualification

![Tie-aware shares and bounds](figures/tie_aware_bounds.png)

Dots are equal-weight assignments, whiskers are attainable marginal bounds and crosses are the original tie-breaking estimate. 1,694 of 1,900 trajectories have multiple nearest strategies, so most labels are ambiguous. No game has uniquely identified nearest strategies for both players. The original classifier's strategy order systematically affects the labels.

## Why the payoff matrix matters

The original analysis uses three nearest-strategy labels: Always-Cooperate (ALLC), Tit-for-Tat (TFT), and Win-Stay-Lose-Shift (WSLS).

| Row strategy / opponent | ALLC | TFT | WSLS |
| --- | ---: | ---: | ---: |
| ALLC | 58.59 | 60* | 60* |
| TFT | 60* | 55.24 | 55.03 |
| WSLS | 60* | 59.96 | 60* |

Mean payoff over a 20-round game; **asterisks indicate theoretical fills, not measurements.** Only four of nine entries were observed under the original hard labels.

![Sensitivity to the five missing entries](figures/payoff_imputation_sensitivity.png)

The filled matrix admits a rigorous ESS proof even though WSLS has a zero first-order invasion eigenvalue. However, this does not identify the actual game played by LLMs: changing the WSLS self-payoff from 60 to 59.99 invalidates ESS, and equal-weight tie assignments reverse the simulated outcome.

| Scenario (90 initial states, t=300) | Mean WSLS frequency | WSLS >90% |
|---|---:|---:|
| Original fills | 99.77% | 90/90 |
| Equal-weight ties, 3-strategy face | 0.38% | 0/90 |
| WSLS self-payoff reduced by 0.1 | 93.36% | 90/90 |
| WSLS self-payoff reduced by 2 | 41.28% | 0/90 |

Equal weighting is only a sensitivity convention, not a recovered true latent strategy distribution. Finite-time dominance is not sufficient to establish stability. See [robustness audit](docs/robustness_audit.md) and [mathematical stability proof](docs/stability_proof.md).

## Method

1. Give both agents the rules, framing, action history and accumulated payoffs at each round.
2. Collect actions and compare them with the five canonical behaviors ALLC, ALLD, TFT, Grim Trigger and WSLS using normalized sequence mismatch and conditional cooperation features.
3. Aggregate realized payoffs by assigned strategy pair; use the theoretical payoff for unobserved cells.
4. Simulate replicator dynamics from 60 randomly sampled and 30 near-edge initial conditions.
5. Probe reactions to scripted defection and renewed cooperation, helping distinguish behaviors that look similar during passive games.

## Reproduce the archived results (no API key)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/reproduce.py
```

The command runs the three individual analysis scripts in sequence and regenerates the robustness CSVs and figures. The verification checks all 1,000 records' action lengths/payoffs, regenerates the 950-row classification table and observed/filled matrices using the historical analysis functions, integrates the 90 trajectories, and replays 35 classified scripted probes. It compares regenerated outputs against the supplied CSV receipts. It does not call an LLM or establish external validity.

See [data provenance and schema](data/README.md) for a description of the archived records.

## Repository layout

```text
notebooks/
  data_collection.ipynb            # historical live collection (opt-in)
  analysis.ipynb                   # historical analysis
  scripted_probe_collection.ipynb  # historical live scripted probes (opt-in)
data/                              # sanitized archived action-level records
results/                           # original CSV outputs
figures/                           # original selected figures
scripts/                           # archive replay and robustness analyses
docs/                              # audit, robustness results, stability proof
requirements.txt                   # verified offline environment
requirements-live.txt              # optional live collection dependencies
```

For manual notebook replay, copy the relevant JSON files to a fresh working directory and run the analysis notebook there. The analysis writes figures and CSVs into its working directory. Live collection is optional, requires model-provider credentials via environment variables, and incurs API charges; do not run collection against the archived directory. Live provider behavior, versions, costs and availability may change.

## Limitations

- Strategy labels are not unique for most trajectories and depend on the order used to resolve ties.
- Only four payoff cells were measured; five are theoretical fills.
- The WSLS vertex is non-hyperbolic; a separate proof establishes ESS and interior convergence only for the original filled three-strategy matrix. Missing-cell and tie-assignment sensitivity prevent generalizing it as a robust empirical evolutionary result.
- Model pair and player-position composition differ across the framing cells; first-player comparisons are descriptive.
- The game horizon, payoff rules, model families and three framings limit generalization to other agent settings.
- No raw provider responses are included; action-level replay cannot independently audit the original response parser.

## Citation and reuse

This is a 2026 course research project and subsequent offline robustness audit, not a peer-reviewed publication. Cite both authors using [CITATION.cff](CITATION.cff).

- **Code (Python scripts, notebook code and code examples):** [MIT License](LICENSE).
- **Original research documentation, figures, derived results and sanitized action-level dataset:** [CC BY 4.0](LICENSE-DATA), to the extent that the authors hold applicable rights. Third-party materials, model-provider software and trademarks are not relicensed.
- Attribution: Yogarajan Sivakumar and Gabriel Fanshteyn (2026), *Evolutionary Dynamics of Large Language Model Agents in the Iterated Prisoner's Dilemma*. Identify the repository and version used, link the applicable license, and indicate modifications when reusing CC BY materials.

The original course report is excluded because its stronger claims require revision. The follow-up analyses are explicitly distinguished from the original course experiments. Raw provider responses and credentials are not distributed.
