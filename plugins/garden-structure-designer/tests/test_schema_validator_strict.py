
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "scripts"))

def test_schema_strict():
    from path_utils import find_script
    content = find_script("schema_validator.py").read_text(encoding="utf-8")
    assert "--strict" in content
