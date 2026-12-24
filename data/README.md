# Archived action records

This directory contains sanitized action-level observations from the original 2026 course project, not fresh API responses. The 20 production batch files contain 1,000 games of 20 rounds; the historical parse-error rule (at most five errors per game) retains 950. Pilot and test games are supplied for provenance but not included in the production analysis.

| Files | Contents |
| --- | --- |
| `results_*.json` | Production batches (50 games each) |
| `human_vs_*.json` | 40 scripted-opponent probes across Claude Sonnet and GPT-4o. Historical filenames say "human"; the selected schedules are scripted, not independent human participants. |
| `pilot_experiment_results.json` | 15 pilot games |
| `test_game*.json` | Test runs excluded from production evaluation |

## Schema

Each production record gives model identifiers, contextual framing, number of rounds, action sequences, total payoffs, cooperation rates, parse-error count, collection timestamp, and an array of rounds. Each round records its index, both actions and both payoffs. Scripted probes additionally record the script identifier, mode and repeat index, and use historical `human_action` and `ai_action` round fields.

Raw provider responses and notebook execution outputs have been removed. This protects credentials and minimizes disclosure, but means original parsing behavior cannot be independently re-audited using this release. See [archive audit](../docs/audit.md).

The [CC BY 4.0 license](../LICENSE-DATA) applies to the authors' rights in the sanitized archive. It does not grant rights in third-party software or services. Cite the two authors using [CITATION.cff](../CITATION.cff).
