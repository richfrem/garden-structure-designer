# Finished-roof geometry contract

Status: CONFIRMED by focused regression suite.

When intent supplies finished roof diameter, roof bearing and finished peak, require explicit roof assembly layer dimensions. Solve hip rise using layer thickness normal to the face; normal thickness becomes vertical offset divided by face normal Z. Keep outer xy on the requested polygon boundary. Derive actual post length from beam soffit minus raised post base, with explicit pier-top and post standoff fields.

Back flat hip top profiles into the adjacent six roof planes; emit complete backed vertices/faces and backing angle. Hub top/bottom must stay below every roof facet. Ancillary deck and roof covering envelope components carry stable Deck/Roof IDs in the same resolved-model bus. The kernel, drawings, CAD exports and fabrication schedules must consume those exact identities and geometry. Physical peak is covering maximum; virtual Z_APEX is not a peak dimension.

Missing stock widths/depths, brace run, enabled secondary counts and hub radius fail closed. Do not assign conventional numeric defaults. Legacy fixtures without finished-roof target intent retain their existing contract; future legacy cleanup requires separate regression coverage.

Verification: tests/test_finished_roof_geometry.py plus geometry, topology and constraint tests; hardcode_guard.py on geometry_engine.py and cad_language_translator.py. Geometry passing does not establish engineering approval.
