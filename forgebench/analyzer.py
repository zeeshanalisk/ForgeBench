from __future__ import annotations
import ast
import hashlib
import json
import subprocess
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlparse
from .catalog import BASE_COMMIT, REPOSITORY, RECIPES

class PreflightError(RuntimeError):
    pass


def _git(repo: Path, *args: str) -> str:
    p = subprocess.run(["git", *args], cwd=repo, text=True, capture_output=True)
    if p.returncode:
        raise PreflightError(p.stderr.strip() or f"git {' '.join(args)} failed")
    return p.stdout.strip()


def analyze_repository(repo_path: str | Path, *, require_clean: bool = True) -> dict:
    repo = Path(repo_path).resolve()
    if not (repo / ".git").exists():
        raise PreflightError(f"Not a Git checkout: {repo}")
    origin = _git(repo, "remote", "get-url", "origin")
    normalized = origin.lower().removesuffix(".git").rstrip("/")
    if "pallets/click" not in normalized:
        raise PreflightError(f"Expected pallets/click origin; found {origin!r}")
    head = _git(repo, "rev-parse", "HEAD")
    if head != BASE_COMMIT:
        raise PreflightError(f"Wrong baseline commit: {head}; expected {BASE_COMMIT}")
    status = _git(repo, "status", "--porcelain")
    if require_clean and status:
        raise PreflightError("Working tree is not clean; task generation must start from an unmodified repository")
    source_root = repo / "src" / "click"
    if not source_root.is_dir():
        raise PreflightError("Expected src/click package was not found")
    missing = []
    for recipe in RECIPES:
        for rel in recipe.anchors:
            if not (repo / rel).is_file():
                missing.append(rel)
    if missing:
        raise PreflightError("Missing required Click extension anchors: " + ", ".join(sorted(set(missing))))

    py_files = sorted(source_root.glob("*.py"))
    symbol_rows = []
    for path in py_files:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError) as exc:
            raise PreflightError(f"Cannot parse {path.relative_to(repo)}: {exc}") from exc
        classes, functions = [], []
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                classes.append(node.name)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
                functions.append(node.name)
        symbol_rows.append({"file": str(path.relative_to(repo)), "classes": classes, "functions": functions})
    digest = hashlib.sha256()
    for rel in sorted({a for r in RECIPES for a in r.anchors}):
        digest.update(rel.encode())
        digest.update((repo / rel).read_bytes())
    signatures = [r.signature for r in RECIPES]
    if len(signatures) != len(set(signatures)):
        raise PreflightError("Recipe catalog contains duplicate behavioral signatures")
    return {
        "repository": REPOSITORY,
        "origin": origin,
        "base_commit": head,
        "clean_worktree": not bool(status),
        "python_modules_indexed": len(py_files),
        "anchor_fingerprint_sha256": digest.hexdigest(),
        "symbols": symbol_rows,
        "recipe_count": len(RECIPES),
        "distinct_behavioral_signatures": len(set(signatures)),
    }


def run_baseline_tests(repo_path: str | Path, *, timeout: int = 1800) -> dict:
    repo = Path(repo_path).resolve()
    p = subprocess.run(["python", "-m", "pytest", "-q"], cwd=repo, text=True, capture_output=True, timeout=timeout)
    return {"command": "python -m pytest -q", "returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
