"""CLI helper for the orchestrating-garden-designs skill.

Supports session discovery (`--check-session`), Stage 0/0.5 validation
(`--validate-intake`), Stage 3.5 Sculta pre-flight (`--preflight-sculta`),
and full pipeline execution (`--run-pipeline`).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def find_repo_root(start: Path | None = None) -> Path:
    cur = (start or Path.cwd()).resolve()
    for candidate in (cur, *cur.parents):
        if (candidate / ".git").exists() or (candidate / "plugins" / "garden-structure-designer").is_dir():
            return candidate
    raise FileNotFoundError("Cannot locate repository root containing the plugin root")


def plugin_scripts_dirs(repo_root: Path) -> list[Path]:
    apm_skills = repo_root / "plugins" / "garden-structure-designer" / ".apm" / "skills"
    dirs = sorted(apm_skills.glob("*/scripts"))
    legacy = repo_root / "plugins" / "garden-structure-designer" / "scripts"
    if legacy.is_dir():
        dirs.append(legacy)
    return [d for d in dirs if d.is_dir()]


def find_plugin_script(repo_root: Path, script_name: str) -> Path:
    for d in plugin_scripts_dirs(repo_root):
        cand = d / script_name
        if cand.is_file():
            return cand
    raise FileNotFoundError(f"Canonical script not found: {script_name}")


def cmd_check_session(repo_root: Path) -> int:
    dashboard = repo_root / "context" / "design-dashboard.md"
    structure = repo_root / "context" / "staging" / "structure.json"
    outputs = repo_root / "outputs"
    past = repo_root / "temp" / "pastoutputs"
    summary = {
        "repo_root": str(repo_root),
        "dashboard_exists": dashboard.is_file(),
        "structure_exists": structure.is_file(),
        "output_projects": sorted(p.name for p in outputs.iterdir() if p.is_dir()) if outputs.is_dir() else [],
        "archived_projects": sorted(p.name for p in past.iterdir() if p.is_dir()) if past.is_dir() else [],
    }
    print(json.dumps(summary, indent=2))
    return 0


def cmd_run_script(repo_root: Path, script_name: str, args: list[str]) -> int:
    import os
    target = find_plugin_script(repo_root, script_name)
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(str(d) for d in plugin_scripts_dirs(repo_root))
    res = subprocess.run([sys.executable, str(target), *args], env=env, check=False)
    return res.returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Orchestrate garden-structure-designer sessions and pipeline gates.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check-session", action="store_true", help="Inspect active dashboard, staging structure, outputs, and archives.")
    group.add_argument("--validate-intake", action="store_true", help="Run Stage 0/0.5 intent and topology validation.")
    group.add_argument("--preflight-sculta", action="store_true", help="Run Stage 3.5 Sculta 3D manifold and intersection pre-flight.")
    group.add_argument("--run-pipeline", action="store_true", help="Run the programmatic fail-closed pipeline runner.")
    parser.add_argument("--structure", default=None, help="Path to structure.json")
    parser.add_argument("--out-dir", default=None, help="Output directory for Sculta pre-flight")
    args = parser.parse_args(argv)

    root = find_repo_root()

    if args.check_session:
        return cmd_check_session(root)
    if args.validate_intake:
        s_args = [args.structure] if args.structure else []
        rc = cmd_run_script(root, "validate_intent.py", s_args)
        if rc != 0:
            return rc
        return cmd_run_script(root, "validate_topology_intent.py", s_args)
    if args.preflight_sculta:
        p_args = [args.structure] if args.structure else []
        if args.out_dir:
            if not p_args:
                import os
                stg = os.environ.get("GSD_STAGING_DIR") or str(root / "context" / "staging")
                p_args = [str(Path(stg) / "structure.json")]
            p_args.append(args.out_dir)
        return cmd_run_script(root, "sculta_generator.py", p_args)
    if args.run_pipeline:
        return cmd_run_script(root, "pipeline_runner.py", [])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
