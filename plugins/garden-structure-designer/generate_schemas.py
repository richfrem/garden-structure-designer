from pathlib import Path
import json

schemas_dir = Path(__file__).resolve().parent / ".apm" / "skills" / "engineering-timber-structures" / "assets" / "schemas"
schemas_dir.mkdir(parents=True, exist_ok=True)

names = [
    "design-spec", "structural-model", "geometry-calculations",
    "bracing-model", "joinery-model", "building-code",
    "cut-list", "manifest"
]

for name in names:
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": name,
        "type": "object",
        "properties": {
            "schema": {"type": "string"},
            "source_hash": {"type": "string"}
        },
        "additionalProperties": True
    }
    (schemas_dir / f"{name}.schema.json").write_text(json.dumps(schema, indent=2), encoding="utf-8")

print("Schemas generated.")
