# PDF SVG embedding and viewport verification

Status: CONFIRMED by regression tests and two complete package builds (2026-10-12).

When embedding generated SVG drawings in Markdown for PDF compilation, preserve them as vector image resources using a `data:image/svg+xml;base64,...` source. Never inline the raw SVG XML into the Markdown body: some converters render it as visible source text. Keep regression coverage that rejects raw `<svg>` markup in the embedded document and checks the final PDF's extracted text for SVG tags/attributes.

For visual smoke testing, render the requested SVG viewport with headless Chromium/Playwright and check the output pixel dimensions against the SVG's declared width/height. macOS Quick Look may return a square preview for a 4:3 SVG; treat that as a renderer mismatch and use the browser output, not as evidence of clipping.

Verification: `tests/test_embed_svgs.py`, `tests/test_compile_package.py`, `tests/test_visual_svg_smoke_test.py`; final package PDFs are 11-page A4 documents and contain no raw SVG source in extracted text.
