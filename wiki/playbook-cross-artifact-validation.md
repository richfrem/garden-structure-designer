# Cross-artifact numeric validation

Status: CONFIRMED by current CAD/SVG package checks (2026-10-12).

Metadata angle values are JSON numbers. Compare them numerically to geometry-derived values instead of comparing their string representations: JSON `0.0`, formatted SVG `0`, and rounded document `0.00` express the same angle. Use an explicit tolerance matched to the displayed precision; do not use a broad relative tolerance for near-zero values. Missing or nonnumeric settings should fail closed.

Verification: `tests/test_cross_artifact_validator_saw_settings.py`; both current cedar-shingle and standing-seam gazebo packages pass `cross_artifact_validator.py`.
