"""Pytest configuration adding skill-owned script directories to sys.path."""

from __future__ import annotations

import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
for d in sorted((PLUGIN_ROOT / ".apm" / "skills").glob("*/scripts")):
    if d.is_dir() and str(d) not in sys.path:
        sys.path.insert(0, str(d))

legacy_scripts = PLUGIN_ROOT / "scripts"
if legacy_scripts.is_dir() and str(legacy_scripts) not in sys.path:
    sys.path.append(str(legacy_scripts))
