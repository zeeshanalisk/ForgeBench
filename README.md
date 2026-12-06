# ForgeBench

**A proof-carrying factory for AI coding tasks.** ForgeBench turns a clean, commit-pinned `pallets/click` checkout into five distinct Harbor task packages, then audits package structure and runs a two-pass `nop` / `oracle` validation matrix.

## Why this is different

Most task generators stop when they have written five prompts. ForgeBench treats each task as a claim that must carry evidence:

1. **Repository provenance:** exact 40-character Click baseline commit, clean-worktree check, origin validation, and a source-anchor fingerprint.
2. **Semantic diversity:** five separate behavioral signatures across parameter parsing, command routing, option interaction, configuration, and terminal output. Duplicate signatures are rejected.
3. **Harbor packaging:** each output includes `instruction.md`, reference implementation, tests, `environment/Dockerfile`, and `task.toml`, plus the requested SWE-bench-style test manifests.
4. **Blind evaluation:** the agent only receives `instruction.md`; tests and reference code remain in the verifier/oracle paths.
5. **Proof gates:** `nop` must fail the feature checks while regression checks pass; `oracle` must pass both. A mutation audit deliberately breaks one critical behavior per task and requires the feature tests to catch it.

## Chosen repository and baseline

- Repository: https://github.com/pallets/click
- Release: Click 8.5.1
- Baseline commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- License recorded in each task: BSD-3-Clause

The baseline commit is a real release commit. ForgeBench refuses to generate from an unclean tree, a different commit, or a repository with a different origin. The full baseline `pytest` suite is run by default before generation.

## Five feature tasks

| Task | Behavioral family | New capability |
|---|---|---|
| 01 | Parameter parsing | Typed `KEY=VALUE` Click parameter type |
| 02 | Command routing | Command aliases with canonical help output |
| 03 | Argument interaction | Mutually-exclusive and required-one-of option groups |
| 04 | Configuration | TOML loader for `Context.default_map` |
| 05 | Terminal output | ANSI- and Unicode-aware table rendering |

They are not paraphrases: each changes a different user-facing interaction and has an independent reference module and acceptance tests.

## Requirements

- Python 3.12+
- Git
- Docker running
- Harbor 0.25.x
- Network access during Docker image build to fetch the pinned public Click commit and Python build dependencies. The feature and regression test commands themselves do not call external services or require credentials.

Install the factory:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
```

Install Harbor exactly in the required release family:

```bash
python -m pip install "harbor==0.25.*"
```

## Generate from the approved repository

```bash
git clone https://github.com/pallets/click.git click
cd click
git checkout cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
python -m pip install -e . pytest
cd ..

forgebench preflight --repo ./click --report artifacts/preflight.json
forgebench generate --repo ./click --out ./generated/click
forgebench audit --tasks ./generated/click
```

`generate` runs the baseline pytest suite by default and stops if it fails. Use `--skip-baseline-tests` only for development; do not use that option for final evidence.

## Run the Harbor matrix

The event's requested baseline and reference passes are automated here:

```bash
forgebench harbor-matrix --tasks ./generated/click --out ./artifacts/harbor
```

Equivalent explicit commands for one task:

```bash
harbor run -p ./generated/click/01-keyvalue-paramtype -a nop -k 1 -o ./artifacts/nop --no-delete -y
harbor run -p ./generated/click/01-keyvalue-paramtype -a oracle -k 1 -o ./artifacts/oracle --no-delete -y
```

Expected result for every task: `nop` reward `0.0` with regression checks passing; `oracle` reward `1.0` with feature and regression checks passing. The test runner writes `/logs/verifier/reward.txt`.

## Mutation audit

Run:

```bash
python scripts/mutation_audit.py
```

For each task the audit first confirms that the reference module passes its feature suite, then applies a deliberate single-behavior mutant and confirms the tests reject it. The machine-readable report is written to `evidence/mutation_audit.json`.

## Important validation boundary

The task packages and factory are included in this delivery. In the authoring environment used to assemble this bundle, Docker was not installed and outbound GitHub access was unavailable. Therefore **no claim is made that the full Click 8.5.1 baseline suite or Harbor `nop` / `oracle` runs have already passed here**. Run the commands above on a Docker-enabled machine before submitting; preserve the raw logs. The local mutation audit is separate from the official Harbor matrix and must not be presented as a substitute for it.

## Repository layout

```text
forgebench/                 factory, analyzer, renderer, package auditor
forgebench/recipes/click/   five reusable task blueprints and reference solutions
benchmarks/click/           five rendered sample Harbor task packages
tests/                      factory regression tests
scripts/                    Harbor matrix and mutation audit runners
docs/                       design, evidence protocol, and demo script
evidence/                   generated local validation reports
```

## Security and reproducibility

No credentials are embedded. The task containers need network access only to build the pinned repository image and install declared packages; verifiers themselves are offline tests. Do not add live API calls or real secrets to task instructions, solutions, or tests. Record any model or coding agent used by your team in the final technical notes.
