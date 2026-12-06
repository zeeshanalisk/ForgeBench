from __future__ import annotations
import hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
from .catalog import BASE_COMMIT, REPOSITORY, LICENSE, RECIPES, recipe_root


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_tasks(output_dir: str | Path, *, base_commit: str = BASE_COMMIT, analysis: dict | None = None) -> dict:
    out = Path(output_dir).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    root = recipe_root()
    manifest = {
        "factory": "ForgeBench",
        "factory_version": "1.0.0",
        "repository": REPOSITORY,
        "base_commit": base_commit,
        "license": LICENSE,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "verification_status": "repository_preflight_not_run" if analysis is None else "repository_preflight_passed",
        "analysis": analysis,
        "tasks": [],
    }
    signatures = set()
    for recipe in RECIPES:
        if recipe.signature in signatures:
            raise ValueError(f"Duplicate behavioral signature: {recipe.signature}")
        signatures.add(recipe.signature)
        src = root / recipe.slug
        dest = out / recipe.slug
        if not src.is_dir():
            raise FileNotFoundError(f"Missing recipe template: {src}")
        shutil.copytree(src, dest)
        for path in dest.rglob("*"):
            if path.is_file() and (path.name == "Dockerfile" or path.suffix in {".md", ".toml", ".json", ".sh", ".py"}):
                try:
                    content = path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                content = content.replace("__BASE_COMMIT__", base_commit)
                content = content.replace("__REPOSITORY__", REPOSITORY)
                content = content.replace("__LICENSE__", LICENSE)
                path.write_text(content, encoding="utf-8")
        for script in dest.rglob("*.sh"):
            script.chmod(0o755)
        task_hashes = {str(p.relative_to(dest)): _sha256(p) for p in sorted(dest.rglob("*")) if p.is_file()}
        manifest["tasks"].append({
            "id": recipe.slug,
            "title": recipe.title,
            "behavior_family": recipe.family,
            "behavior_signature": recipe.signature,
            "files": task_hashes,
        })
    manifest_path = out / "factory_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
