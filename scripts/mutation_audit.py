#!/usr/bin/env python3
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK_ROOT = ROOT / "benchmarks" / "click"
MUTATIONS = json.loads((ROOT / "forgebench" / "mutations.json").read_text())


def run_case(task_dir: Path, module_file: str, source: str, label: str):
    with tempfile.TemporaryDirectory(prefix="forgebench-mutation-") as tmp:
        overlay = Path(tmp)
        pkg = overlay / "click" / "contrib"
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text('"""Mutation test overlay."""\n')
        (pkg / module_file).write_text(source)
        # Import the installed Click package first, then add the overlay before pytest imports tests.
        env = os.environ.copy()
        code = (
            "import click, pytest\n"
            f"click.__path__.insert(0, {str(overlay / 'click')!r})\n"
            f"raise SystemExit(pytest.main(['-q', {str(task_dir / 'tests' / 'test_feature.py')!r}]))\n"
        )
        p = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, text=True, capture_output=True)
        return p.returncode, p.stdout + p.stderr


def main():
    summary = []
    for task_name, mutation in MUTATIONS.items():
        task = TASK_ROOT / task_name
        original = (task / "solution" / mutation["file"]).read_text()
        good_status, good_log = run_case(task, mutation["file"], original, "reference")
        if good_status != 0:
            summary.append({"task":task_name, "reference_passed":False, "mutant_rejected":False, "detail":"reference implementation failed", "log":good_log[-2500:]})
            continue
        if mutation["needle"] not in original:
            summary.append({"task":task_name, "reference_passed":True, "mutant_rejected":False, "detail":"mutation anchor missing"})
            continue
        mutant = original.replace(mutation["needle"], mutation["replacement"], 1)
        mutant_status, mutant_log = run_case(task, mutation["file"], mutant, "mutant")
        summary.append({"task":task_name, "reference_passed":True, "mutant_rejected":mutant_status != 0, "mutation":mutation["description"], "mutant_exit_code":mutant_status, "mutant_log":mutant_log[-1200:]})
    passed = all(row.get("reference_passed") and row.get("mutant_rejected") for row in summary)
    result = {"passed":passed, "mutations":summary}
    out = ROOT / "evidence" / "mutation_audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2))
    print(json.dumps({"passed":passed, "tasks":len(summary), "report":str(out)}, indent=2))
    return 0 if passed else 1

if __name__ == "__main__":
    raise SystemExit(main())
