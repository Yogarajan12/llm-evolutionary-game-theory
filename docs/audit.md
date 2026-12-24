# Archive verification and scientific limitations

**Follow-up update:** [robustness audit](robustness_audit.md) and [stability proof](stability_proof.md) supersede the earlier open stability question. They establish conditional ESS for the filled matrix, but demonstrate sensitivity to missing payoffs and ties.

## Provenance and release hygiene

The original uploaded notebooks and outputs were not edited. This release candidate removes notebook execution outputs (including API key prefixes), Deepnote-specific metadata and promotional cells, and raw model responses from JSON. It retains action sequences, per-round actions/payoffs, timestamps, parse-error counts, and experimental metadata for replay. Historical CSVs and selected PNGs are copied. The ESS-comparison plot is omitted because the associated notebook prints inconsistent ESS conclusions. No full API key was detected using a limited pattern scan of the prepared text files; this is not a guarantee of absence. The original collection notebook printed key prefixes: remove those outputs from any shared copies; revoke/rotate keys if a full key was exposed. Both co-authors have authorized public release of the sanitized material under the licenses described in the README.

Collection notebooks are intentionally opt-in: running a collection cell can incur provider charges, and batch filenames may overwrite previous results. Run only from a fresh working directory. Notebook sources retain historical analysis (including statements that need correction); the README and this audit take precedence when interpreting those claims. The original report is not included because it contains unsupported stronger claims and is jointly authored.

## Replayed findings

- 20 batch files contain 1,000 games. There are no byte-equivalent game records after action-level sanitization. 949 games have zero parse errors, one has one error, and 50 have 20 errors. The original filter retains 950. The archive does not contain full raw model responses in this prepared release, so parse correctness cannot be re-established.
- All 1,000 record sequences contain 20 valid rounds and their recorded summed payouts agree with the stated payoff matrix. This establishes internal arithmetic consistency, not original parsing accuracy.
- All 950 archived classification rows and four observed payoff cells replay. Five missing payoff cells are filled with the theoretical value 60.
- 1,694/1,900 player records have tied nearest strategy labels. The original order is ALLC, ALLD, TFT, GRIM, WSLS; minimum-distance tie breaking can systematically affect the distributions and payoff matrix. A confidence threshold of three mismatches is not an identifiability test. In this implementation the fingerprint features are recorded but do not change the primary nearest-sequence label. WSLS is scored using the actual previous move, unlike a free-running deterministic policy.
- The first-player framing counts combine different opponents and unbalanced batch counts. Pairing/seat effects, dependence, and multiple comparisons should be accounted for in future tests. Avoid claiming a causal population effect on the basis of these descriptive comparisons.
- Under the archived filled matrix, 90/90 tested initial conditions end with WSLS fraction >0.9 by time 300 (mean 0.997739). This is finite-time simulation evidence conditional on the matrix, not proof that all initial conditions converge. In particular, the original numerical tangent eigenvalues at WSLS are approximately 0 and -4.966; a zero eigenvalue does not satisfy the strict asymptotic linear-stability criterion. The notebook actually reports no ESS by that criterion. The theoretical all-60 matrix has a continuum of rest points. The follow-up proof and sensitivity analysis now address this question; the linear test alone was inconclusive.
- Of 40 scripted games, 35 have a classified response pattern. GPT-4o has 15 classified and 5 excluded; Claude has 20 classified including 2 Other. The probe is a scripted opponent, not a blinded trial with independent human subjects. Probe rules, known horizon and terminal defection influence labels; they are operational classifications rather than confirmed internal policies.

## Verification scope

The Python verifier reuses the saved notebook classification functions, compares stored CSVs, and recomputes the 90 trajectories without network access. It is an archive replay, not an independent experimental replication. Original plots were copied, not regenerated. The full interactive collection notebooks were not executed, and no paid model sessions were initiated. The original report and raw responses remain outside this package.

Next experiment: directly observe informative opponent-strategy pairings and collect independent batches rather than infer missing cells from ambiguous labels. 
