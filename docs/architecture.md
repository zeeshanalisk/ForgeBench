# ForgeBench Architecture

## Design principle

A generated benchmark item is not accepted because an LLM wrote a plausible story. It is accepted only when the repository state, implementation, tests, and execution environment form a reproducible unit.

## Pipeline

```mermaid
flowchart TD
  A[Approved local Click clone] --> B[Git provenance gate]
  B --> C[AST and extension-point inventory]
  C --> D[Behavioral recipe selector]
  D --> E[Five Harbor task packages]
  E --> F[Package and diversity audit]
  F --> G[nop baseline]
  G --> H[oracle reference]
  H --> I[Mutation audit]
  I --> J[Manifest + evidence bundle]
```

## Modules

- `analyzer.py` verifies repository origin, exact commit, clean worktree, required source anchors, and a SHA-256 fingerprint of the extension-point files. It builds a lightweight AST inventory of public top-level classes and functions.
- `catalog.py` defines the five task recipes and their behavioral signatures. The signatures encode feature family and interaction surface, not prompt wording.
- `generator.py` deterministically renders the task package layout and hashes every generated file into `factory_manifest.json`.
- `audit.py` checks task count, mandatory Harbor files, manifest JSON shape, instruction isolation, and signature uniqueness.
- `cli.py` exposes the repeatable `preflight`, `generate`, `audit`, and `harbor-matrix` commands.
- `scripts/mutation_audit.py` verifies that each reference implementation passes and a deliberately broken implementation fails.

## Why five distinct tasks

The task catalog spans five independent product behaviors: parsing, routing, cross-argument validation, configuration loading, and terminal rendering. This avoids superficial variation such as renaming an option or changing the example strings in one repeated task.

## Isolation model

Only `instruction.md` describes the task to the coding agent. `solution/` is reserved for Harbor's oracle. `tests/` is copied to the verifier. The Dockerfile checks out the exact Click commit recorded in `task.toml`. The verifier has a separate environment so agent edits cannot silently change the tests.
