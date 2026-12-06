from __future__ import annotations
import argparse, json, sys, subprocess
from pathlib import Path
from .analyzer import analyze_repository, run_baseline_tests, PreflightError
from .generator import render_tasks
from .audit import audit_tasks
from .catalog import BASE_COMMIT


def main(argv=None):
    parser = argparse.ArgumentParser(prog="forgebench", description="Commit-pinned Harbor coding-task factory")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("preflight", help="verify the clean, pinned Click checkout and run its baseline tests")
    p.add_argument("--repo", required=True)
    p.add_argument("--skip-tests", action="store_true")
    p.add_argument("--report", default="preflight-report.json")
    g = sub.add_parser("generate", help="generate five Harbor task packages from the Click checkout")
    g.add_argument("--repo", required=True)
    g.add_argument("--out", required=True)
    g.add_argument("--skip-baseline-tests", action="store_true")
    a = sub.add_parser("audit", help="check package layout, task count, and instruction isolation")
    a.add_argument("--tasks", required=True)
    h = sub.add_parser("harbor-matrix", help="run nop and oracle passes for each generated task")
    h.add_argument("--tasks", required=True)
    h.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "preflight":
            analysis = analyze_repository(args.repo)
            baseline = None if args.skip_tests else run_baseline_tests(args.repo)
            result = {"analysis": analysis, "baseline_tests": baseline, "baseline_passed": True if baseline is None else baseline["returncode"] == 0}
            Path(args.report).write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(json.dumps({"baseline_passed": result["baseline_passed"], "report": str(Path(args.report).resolve())}, indent=2))
            return 0 if result["baseline_passed"] else 2
        if args.command == "generate":
            analysis = analyze_repository(args.repo)
            if not args.skip_baseline_tests:
                baseline = run_baseline_tests(args.repo)
                if baseline["returncode"]:
                    Path(args.out).mkdir(parents=True, exist_ok=True)
                    Path(args.out, "baseline_failure.log").write_text(baseline["stdout"] + "\n" + baseline["stderr"], encoding="utf-8")
                    raise PreflightError("Baseline pytest failed; refusing to generate tasks")
            manifest = render_tasks(args.out, analysis=analysis)
            audit = audit_tasks(args.out)
            print(json.dumps({"generated": len(manifest["tasks"]), "audit_passed": audit["passed"], "output": str(Path(args.out).resolve())}, indent=2))
            return 0 if audit["passed"] else 3
        if args.command == "audit":
            result = audit_tasks(args.tasks)
            print(json.dumps(result, indent=2))
            return 0 if result["passed"] else 3
        if args.command == "harbor-matrix":
            tasks_root, out_root = Path(args.tasks).resolve(), Path(args.out).resolve()
            out_root.mkdir(parents=True, exist_ok=True)
            for task in sorted(p for p in tasks_root.iterdir() if p.is_dir()):
                for agent in ("nop", "oracle"):
                    target = out_root / agent / task.name
                    target.mkdir(parents=True, exist_ok=True)
                    cmd = ["harbor", "run", "-p", str(task), "-a", agent, "-k", "1", "-o", str(target), "--no-delete", "-y"]
                    print("RUN", " ".join(cmd), flush=True)
                    subprocess.run(cmd, check=True)
            return 0
    except (PreflightError, OSError, ValueError) as exc:
        print(f"ForgeBench error: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
