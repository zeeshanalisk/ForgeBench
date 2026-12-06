from __future__ import annotations
import json
from pathlib import Path
from .catalog import RECIPES

REQUIRED = ("instruction.md", "task.toml", "environment/Dockerfile", "solution/solve.sh", "tests/test.sh", "tests/fail_to_pass.json", "tests/pass_to_pass.json")


def audit_tasks(tasks_root: str | Path) -> dict:
    root = Path(tasks_root).resolve()
    results = []
    errors = []
    seen = set()
    for recipe in RECIPES:
        task = root / recipe.slug
        task_errors = []
        if not task.is_dir():
            errors.append(f"Missing task directory: {recipe.slug}")
            continue
        for rel in REQUIRED:
            if not (task / rel).is_file():
                task_errors.append(f"missing {rel}")
        instruction = task / "instruction.md"
        if instruction.exists():
            text = instruction.read_text(encoding="utf-8")
            if len(text.strip()) < 180:
                task_errors.append("instruction.md is too short")
            for forbidden in ("fail_to_pass", "pass_to_pass", "pytest", "test_feature"):
                if forbidden.lower() in text.lower():
                    task_errors.append(f"instruction leaks verifier detail: {forbidden}")
        for name in ("fail_to_pass.json", "pass_to_pass.json"):
            p = task / "tests" / name
            if p.exists():
                try:
                    payload = json.loads(p.read_text(encoding="utf-8"))
                    if not isinstance(payload, list) or not all(isinstance(x, str) for x in payload):
                        task_errors.append(f"{name} must be a JSON array of test identifiers")
                except json.JSONDecodeError as exc:
                    task_errors.append(f"{name} invalid JSON: {exc}")
        signature = recipe.signature
        if signature in seen:
            task_errors.append("duplicate behavioral signature")
        seen.add(signature)
        results.append({"task": recipe.slug, "passed": not task_errors, "errors": task_errors})
        for e in task_errors:
            errors.append(f"{recipe.slug}: {e}")
    extra_dirs = sorted(p.name for p in root.iterdir() if p.is_dir() and p.name not in {r.slug for r in RECIPES})
    if extra_dirs:
        errors.append("Unexpected directories: " + ", ".join(extra_dirs))
    return {"passed": not errors, "expected_tasks": len(RECIPES), "audited_tasks": len(results), "results": results, "errors": errors}
