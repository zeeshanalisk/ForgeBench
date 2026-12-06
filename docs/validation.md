# Validation Protocol and Evidence Ledger

## Required acceptance matrix

| Gate | Expected | Why it matters |
|---|---|---|
| Clean checkout + exact 40-char commit | pass | Reproducible base state |
| Full baseline `pytest -q` before generation | pass | Existing repository behavior is healthy |
| Static package audit | 5/5 pass | Harbor structure and instruction isolation |
| `nop` feature tests | fail | Task is not already solved upstream |
| `nop` regression checks | pass | New task does not start from a broken base |
| `oracle` feature tests | pass | Reference implementation proves solvability |
| `oracle` regression checks | pass | Feature does not damage existing behavior |
| Mutation audit | 5/5 mutants rejected | Tests detect key classes of incorrect implementation |

## Reward calculation

Each task test runner writes `0.0` if any regression test fails, `1.0` if all feature tests and regression checks pass, and `0.0` for other failures. This deliberately avoids awarding partial feature credit in the sample tasks; the runner is conservative. Harbor's trial result remains the authoritative result.

## Evidence files to preserve

- `artifacts/preflight.json` and full baseline pytest output
- Harbor output folders for every `nop` and `oracle` run
- Each task's `/logs/verifier/reward.txt`
- `evidence/mutation_audit.json`
- `factory_manifest.json`, including per-file hashes and repository fingerprint

## Current authoring-session status

- Factory code and five Harbor-shaped packages: generated locally.
- Static package audit: run during finalization.
- Mutation test suite: run during finalization; only this local suite is not a substitute for the repository baseline.
- Click 8.5.1 full baseline tests: not run in this environment.
- Harbor 0.25.x Docker matrix: not run in this environment because Docker is unavailable and the container cannot fetch GitHub.

