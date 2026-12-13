"""
path_utils.py
=============

Purpose:
    Single resolver for the repository layout used by every script: the repo root, the plugin
    root, the staging bus directory (context/staging, home of structure.json), the outputs
    directory, schemas, scripts and the agent workspace. Resolution walks up from the start path
    (or cwd) to a repo marker, so scripts are cwd-agnostic.

Layer: Core / Shared Utility

Key Input Dependencies:
    - a repo marker above the start path: .git, pyproject.toml or apm.yml

Key Functions:
    find_repo_root(start=None) -> Path
    plugin_root(start=None) -> Path          schemas_dir(start=None) -> Path        scripts_dir(start=None) -> Path
    staging_dir(start=None) -> Path          outputs_dir(start=None) -> Path        agent_workspace_dir(start=None) -> Path
    ensure_dirs() -> None

Usage Examples:
    python3 path_utils.py          # creates the standard directories and prints them
"""
from pathlib import Path
import os

def find_repo_root(start: str | Path | None = None) -> Path:
    """Walk upward from start/cwd until a repo marker is found."""
    current = Path(start).resolve() if start else Path.cwd().resolve()
    for parent in [current] + list(current.parents):
        if (parent / ".git").exists() or (parent / "pyproject.toml").exists() or (parent / "plugins" / "garden-structure-designer").exists():
            return parent
    return Path.cwd().resolve()

def plugin_root(start: str | Path | None = None) -> Path:
    """Plugin root: <repo>/<plugin-root>."""
    return find_repo_root(start) / "plugins" / "garden-structure-designer"

def staging_dir(start: str | Path | None = None) -> Path:
    """Staging bus directory: GSD_STAGING_DIR env override or <repo>/context/staging."""
    env_dir = os.environ.get("GSD_STAGING_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return find_repo_root(start) / "context" / "staging"

def get_project_name(structure_dict: dict | None = None, start: str | Path | None = None) -> str:
    """Infers the project subfolder name from structure data, environment, or staging structure.json."""
    env_sub = os.environ.get("GSD_OUTPUT_SUBDIR")
    if env_sub:
        return env_sub.strip()
    
    data = structure_dict
    if data is None:
        try:
            stg = staging_dir(start) / "structure.json"
            if stg.exists():
                import json
                with open(stg, encoding="utf-8") as f:
                    data = json.load(f)
        except Exception:
            data = None

    if isinstance(data, dict):
        # 1. Explicit project_name in meta
        meta = data.get("meta", {})
        if meta.get("project_name"):
            return str(meta["project_name"]).strip()
        # 2. Derive from source_hash (e.g. intent_10ft_hex_pergola_yellow_cedar_20261011 -> 10ft-hex-pergola)
        src_hash = meta.get("source_hash", "")
        if "10ft_hex" in src_hash:
            return "10ft-hex-pergola"
        # 3. Derive from structure layout & type
        struct_info = data.get("structure", {})
        layout_info = data.get("layout", {})
        stype = struct_info.get("type", "pergola")
        sshape = struct_info.get("shape", layout_info.get("shape", "structure"))
        radius = layout_info.get("inscribed_radius_ft")
        if radius:
            size_str = f"{int(round(radius * 2))}ft"
            return f"{size_str}-{sshape[:3]}-{stype}".lower()
        if sshape:
            return f"{sshape}-{stype}".lower()

    return "10ft-hex-pergola"


def outputs_dir(start: str | Path | None = None, subdir: str | Path | None = None) -> Path:
    """Outputs directory: GSD_OUTPUT_DIR env override or <repo>/outputs/<project-subdir>."""
    if subdir is None:
        env_dir = os.environ.get("GSD_OUTPUT_DIR")
        if env_dir:
            return Path(env_dir).expanduser().resolve()
    base = find_repo_root(start) / "outputs"
    sub = subdir or get_project_name(start=start)
    return base / str(sub).strip()


def all_schema_dirs(start: str | Path | None = None) -> list[Path]:
    """Return every skill-owned schema directory plus legacy plugin-root schemas if present."""
    root = plugin_root(start)
    dirs = sorted((root / ".apm" / "skills").glob("*/assets/schemas"))
    legacy = root / "assets" / "schemas"
    if legacy.is_dir():
        dirs.append(legacy)
    return [d for d in dirs if d.is_dir()]


def find_schema(filename: str, start: str | Path | None = None) -> Path:
    """Locate a schema file across the owning skill hubs."""
    for d in all_schema_dirs(start):
        cand = d / filename
        if cand.is_file():
            return cand
    return schemas_dir(start) / filename


def schemas_dir(start: str | Path | None = None) -> Path:
    """Primary schemas directory (orchestrating-garden-designs or legacy fallback)."""
    root = plugin_root(start)
    hub = root / ".apm" / "skills" / "orchestrating-garden-designs" / "assets" / "schemas"
    if hub.is_dir():
        return hub
    return root / "assets" / "schemas"


def all_scripts_dirs(start: str | Path | None = None) -> list[Path]:
    """Return every skill-owned scripts directory plus legacy plugin-root scripts if present."""
    root = plugin_root(start)
    dirs = sorted((root / ".apm" / "skills").glob("*/scripts"))
    legacy = root / "scripts"
    if legacy.is_dir():
        dirs.append(legacy)
    return [d for d in dirs if d.is_dir()]


def find_script(script_name: str, start: str | Path | None = None) -> Path:
    """Locate a script file across the owning skill hubs."""
    for d in all_scripts_dirs(start):
        cand = d / script_name
        if cand.is_file():
            return cand
    return scripts_dir(start) / script_name


def subprocess_env(start: str | Path | None = None) -> dict[str, str]:
    """Environment with PYTHONPATH including all skill scripts directories."""
    env = os.environ.copy()
    paths = [str(d) for d in all_scripts_dirs(start)]
    existing = env.get("PYTHONPATH")
    if existing:
        paths.append(existing)
    env["PYTHONPATH"] = os.pathsep.join(paths)
    return env


def scripts_dir(start: str | Path | None = None) -> Path:
    """Primary scripts directory (orchestrating-garden-designs or legacy fallback)."""
    root = plugin_root(start)
    hub = root / ".apm" / "skills" / "orchestrating-garden-designs" / "scripts"
    if hub.is_dir():
        return hub
    return root / "scripts"

def agent_workspace_dir(start: str | Path | None = None) -> Path:
    """Agent workspace: <repo>/temp/agent-workspace/garden-structure-designer."""
    return find_repo_root(start) / "temp" / "agent-workspace" / "garden-structure-designer"

def ensure_dirs() -> None:
    """Creates the standard working directories (staging, outputs, schemas, scripts, agent workspace)."""
    for d in [staging_dir(), outputs_dir(), schemas_dir(), scripts_dir(), 
              agent_workspace_dir(), agent_workspace_dir() / "learned-patterns", 
              agent_workspace_dir() / "generated-tests", agent_workspace_dir() / ".backups"]:
        d.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    ensure_dirs()
    print(f"Repo Root:       {find_repo_root()}")
    print(f"Plugin Root:     {plugin_root()}")
    print(f"Staging Dir:     {staging_dir()}")
    print(f"Outputs Dir:     {outputs_dir()}")
    print(f"Schemas Dir:     {schemas_dir()}")
    print(f"Scripts Dir:     {scripts_dir()}")
    print(f"Agent Workspace: {agent_workspace_dir()}")
