"""Deterministic Sculta-Pipe generator and runner for garden-structure-designer.

Reads a sealed `structure.json` (`geometry.joints.resolved_model.members`) using
fail-closed `strict_access` checks, emits a parameterized `.sculta` script in
feet, and invokes `npx -y sculta-3d` to verify watertight manifold geometry and
export `.glb`, `.step`, `.svg`, and quad `.png` artifacts.
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Any

from strict_access import require, require_path

ROLE_COLORS: dict[str, tuple[float, float, float]] = {
    "footing": (0.58, 0.58, 0.56),
    "post": (0.76, 0.58, 0.36),
    "beam": (0.68, 0.49, 0.28),
    "brace": (0.72, 0.52, 0.30),
    "rafter": (0.62, 0.42, 0.22),
    "hub": (0.55, 0.36, 0.18),
    "roof_deck": (0.82, 0.71, 0.53),
    "roof_covering": (0.35, 0.38, 0.42),
}


def _vsub(a: list[float], b: list[float]) -> tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _vdot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _vcross(
    a: tuple[float, float, float], b: tuple[float, float, float]
) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _vnorm(a: tuple[float, float, float]) -> tuple[float, float, float]:
    mag = math.sqrt(_vdot(a, a))
    if mag < 1e-12:
        raise ValueError("Zero-length vector encountered while building Sculta frame")
    return (a[0] / mag, a[1] / mag, a[2] / mag)


def _euler_xyz_deg(
    ex: tuple[float, float, float],
    ey: tuple[float, float, float],
    ez: tuple[float, float, float],
) -> tuple[float, float, float]:
    """Recover (rx, ry, rz) in degrees matching Sculta's Rz * Ry * Rx order."""
    sy = max(-1.0, min(1.0, -ex[2]))
    ry = math.asin(sy)
    if abs(math.cos(ry)) > 1e-6:
        rz = math.atan2(ex[1], ex[0])
        rx = math.atan2(ey[2], ez[2])
    else:
        rz = math.atan2(-ey[0], ey[1])
        rx = 0.0
    return (math.degrees(rx), math.degrees(ry), math.degrees(rz))


def _signed_area_2d(pts: list[tuple[float, float]]) -> float:
    area = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area += x0 * y1 - x1 * y0
    return 0.5 * area


def _pick_cap_faces(faces: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    by_key: dict[str, list[dict[str, Any]]] = {}
    for f in faces:
        key = str(f["color_key"])
        by_key.setdefault(key, []).append(f)
    for k0, k1 in (("left", "right"), ("bottom", "top")):
        if k0 in by_key and k1 in by_key:
            return by_key[k0][0], by_key[k1][0]
    raise ValueError(f"Cannot identify cap faces from keys: {sorted(by_key.keys())}")


def _emit_prism_member(member: dict[str, Any]) -> str:
    mid = str(require(member, "id", "resolved_model.member"))
    role = str(require(member, "role", f"member[{mid}]"))
    verts: list[list[float]] = require(member, "vertices", f"member[{mid}]")
    faces: list[dict[str, Any]] = require(member, "faces", f"member[{mid}]")
    color = ROLE_COLORS[role]

    f0, f1 = _pick_cap_faces(faces)
    n0 = tuple(float(c) for c in require(f0, "normal", f"member[{mid}].face"))
    ez = _vnorm((-n0[0], -n0[1], -n0[2]))

    idx0: list[int] = f0["verts"]
    idx1: list[int] = f1["verts"]
    p0 = verts[idx0[0]]

    # Exact extrusion thickness along ez
    h = max(_vdot(_vsub(verts[j], p0), ez) for j in idx1)
    if h <= 1e-6:
        raise ValueError(f"Non-positive extrusion height for member {mid}: {h}")

    # Orthonormal basis on cap face
    raw_edge = _vsub(verts[idx0[1]], p0)
    proj = _vdot(raw_edge, ez)
    ex = _vnorm((raw_edge[0] - proj * ez[0], raw_edge[1] - proj * ez[1], raw_edge[2] - proj * ez[2]))
    ey = _vnorm(_vcross(ez, ex))

    pts_2d: list[tuple[float, float]] = []
    for vi in idx0:
        d = _vsub(verts[vi], p0)
        pts_2d.append((_vdot(d, ex), _vdot(d, ey)))
    if _signed_area_2d(pts_2d) < 0:
        pts_2d.reverse()

    pts_str = ", ".join(f"({x:.5f}, {y:.5f})" for x, y in pts_2d)
    rx, ry, rz = _euler_xyz_deg(ex, ey, ez)

    return (
        f"{mid} = extrude2d([{pts_str}], z0=0.0, z1={h:.5f}) "
        f"| rot({rx:.4f}, {ry:.4f}, {rz:.4f}) "
        f"| move({p0[0]:.5f}, {p0[1]:.5f}, {p0[2]:.5f}) "
        f'| group("{role}") | color({color[0]:.2f}, {color[1]:.2f}, {color[2]:.2f})'
    )


def _emit_footing_member(member: dict[str, Any], footings: dict[str, Any]) -> str:
    mid = str(require(member, "id", "resolved_model.member"))
    ftype = str(require(footings, "type", "footings"))
    if ftype != "sonotube":
        return _emit_prism_member(member)

    diameter_in = float(require(footings, "diameter_in", "footings"))
    p0 = require(member, "p0", f"member[{mid}]")
    p1 = require(member, "p1", f"member[{mid}]")
    h = float(p1[2]) - float(p0[2])
    r_ft = diameter_in / 24.0
    color = ROLE_COLORS["footing"]
    return (
        f"{mid} = cyl({r_ft:.5f}, {h:.5f}, segs=24, z0={float(p0[2]):.5f}) "
        f"| move({float(p0[0]):.5f}, {float(p0[1]):.5f}, 0) "
        f'| group("footing") | color({color[0]:.2f}, {color[1]:.2f}, {color[2]:.2f})'
    )


def generate_sculta_script(data: dict[str, Any]) -> str:
    """Generate a deterministic Sculta-Pipe script from a sealed structure.json."""
    members: list[dict[str, Any]] = require_path(
        data, "geometry", "joints", "resolved_model", "members"
    )
    footings: dict[str, Any] = require(data, "footings", "structure.json")

    lines: list[str] = [
        'units("ft")',
        "# Auto-generated from geometry.joints.resolved_model.members",
        "",
    ]

    for member in members:
        role = str(require(member, "role", "resolved_model.member"))
        if role not in ROLE_COLORS:
            raise ValueError(f"Unsupported member role in Sculta generator: {role}")
        if role == "footing":
            lines.append(_emit_footing_member(member, footings))
        else:
            lines.append(_emit_prism_member(member))

    return "\n".join(lines) + "\n"


def run_sculta(
    structure_json: Path,
    out_dir: Path,
    export_step: bool = False,
) -> dict[str, Any]:
    """Generate `.sculta` from `structure_json` and run `sculta eval`."""
    data = json.loads(structure_json.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    sculta_path = out_dir / "assembly.sculta"
    sculta_path.write_text(generate_sculta_script(data), encoding="utf-8")

    cmd = [
        "npx",
        "-y",
        "sculta-3d",
        "eval",
        "--scene",
        "--critique",
        "--strict",
        "--out",
        str(out_dir / "assembly.glb"),
        "--render",
        str(out_dir / "preview.png"),
        "--view",
        "quad",
        "--draw",
        str(out_dir / "blueprint.svg"),
        "--json",
        str(sculta_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode not in (0, 3):
        raise RuntimeError(f"sculta eval failed ({res.returncode}): {res.stderr or res.stdout}")

    if export_step:
        step_cmd = [
            "npx",
            "-y",
            "sculta-3d",
            "eval",
            "--scene",
            "--out",
            str(out_dir / "assembly.step"),
            str(sculta_path),
        ]
        subprocess.run(step_cmd, capture_output=True, text=True, check=False)

    obs = json.loads(res.stdout)
    (out_dir / "sculta-critique.json").write_text(json.dumps(obs, indent=2), encoding="utf-8")
    return obs


if __name__ == "__main__":
    import sys

    _orch_scripts = Path(__file__).resolve().parents[2] / "orchestrating-garden-designs" / "scripts"
    if str(_orch_scripts) not in sys.path:
        sys.path.insert(0, str(_orch_scripts))
    from path_utils import outputs_dir, staging_dir

    src = Path(sys.argv[1]) if len(sys.argv) > 1 else staging_dir() / "structure.json"
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else outputs_dir() / "sculta-preview"
    obs = run_sculta(src, dst, export_step=True)
    print(f"ok={obs.get('ok')} elapsed_ms={obs.get('elapsed_ms')} parts={len(obs.get('parts', {}))}")
    if not obs.get("ok"):
        sys.exit(1)
