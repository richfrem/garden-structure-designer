
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "scripts"))

def test_registry_structure():
    from path_utils import find_script
    content = find_script("lesson_curator.py").read_text(encoding="utf-8")
    assert "active_lessons" in content
