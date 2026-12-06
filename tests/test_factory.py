import json
from pathlib import Path
from forgebench.catalog import RECIPES, BASE_COMMIT
from forgebench.generator import render_tasks
from forgebench.audit import audit_tasks


def test_catalog_has_five_distinct_behavior_families():
    assert len(RECIPES) == 5
    assert len({r.signature for r in RECIPES}) == 5
    assert len({r.family for r in RECIPES}) == 5


def test_render_and_audit_sample_tasks(tmp_path):
    out = tmp_path / "tasks"
    manifest = render_tasks(out)
    assert manifest["base_commit"] == BASE_COMMIT
    assert len(manifest["tasks"]) == 5
    report = audit_tasks(out)
    assert report["passed"], report["errors"]
    assert len(list(out.glob("*/instruction.md"))) == 5
    on_disk = json.loads((out / "factory_manifest.json").read_text())
    assert on_disk["verification_status"] == "repository_preflight_not_run"
