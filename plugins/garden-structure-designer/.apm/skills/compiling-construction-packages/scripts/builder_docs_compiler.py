#!/usr/bin/env python3
"""
builder_docs_compiler.py
========================

Purpose:
    Produces builder-facing construction documents (budget-estimate.md,
    lumber-purchase-list.md, assembly-guide.md) from the deterministic staging
    artifacts ``structure.json`` and ``outputs/fabrication/cut-list.json`` (written
    by fabrication_builder.py). Quantities and lengths come from the cut list, section
    sizes from structure.json, and board feet are derived as (width x depth / 12) x length.
    Every structural input is required: missing data fails closed (no silent defaults).

Layer: Execution / Document Generation

Key Input Dependencies:
    - context/staging/structure.json (intent.jurisdiction, structure.sides, members, roof, bracing, footings, geometry angles)
    - outputs/fabrication/cut-list.json (fabrication-cut-list/1.0 members with stock lengths)
    - path_utils.py (default staging/outputs directories), strict_access.py (fail-closed required inputs)

Key Functions:
    generate_builder_docs(staging_dir=None, outputs_dir=None) -> dict
    generate_lumber_purchase_list(structure, cut_list) -> str
    generate_budget_estimate(structure, cut_list) -> str
    generate_assembly_guide(structure, cut_list) -> str
    build_schedule_groups(structure, cut_list) -> list[dict]
    build_schedule_row(group) -> str
    total_board_feet(groups) -> float
    math_ceil(val) -> float
    main() -> None
    _hub_phase_lines(sides, rafters) -> list[str]
    _revision_lines; _foundation_quantities; _roof_procurement_lines;
    _site_phase_lines; _backing_lines; _roof_phase_lines

Usage Examples:
    python3 scripts/builder_docs_compiler.py [staging_dir] [outputs_dir]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.append(str(Path(__file__).parent))
from path_utils import outputs_dir as default_outputs_dir
from path_utils import staging_dir as default_staging_dir
from strict_access import MissingInputError as BuilderDocsInputError
from strict_access import require as _need

CUT_LIST_RELPATH = Path("fabrication") / "cut-list.json"
BOARD_FEET_DIVISOR = 12.0  # (width_in x depth_in / 12) x length_ft

# A tripod is an erection sequence, not a structural quantity assumption.
TRIPOD_RAFTERS = 3

# cut-list role -> (table label, structure.json section path holding the nominal/actual section)
SCHEDULE_ROLES: Dict[str, tuple] = {
    "post": ("Posts", ("members", "posts")),
    "beam": ("Beams", ("members", "beams")),
    "rafter_primary": ("Primary Rafters", ("roof", "primary_rafters")),
    "brace": ("Knee Braces", ("bracing", "brace")),
}


def math_ceil(val: float) -> float:
    """Returns the ceiling of a float value as a float."""
    return float(math.ceil(val))


def _section(structure: Dict[str, Any], path: tuple) -> Dict[str, Any]:
    """Resolves a required structure.json section such as ('members', 'posts')."""
    node: Any = structure
    for depth, key in enumerate(path):
        node = _need(node, key, ".".join(path[:depth]) or "structure")
    return node


def _region(structure: Dict[str, Any]) -> str:
    """Returns the canonical schema jurisdiction from intent.jurisdiction."""
    return str(_need(_need(structure, "intent", "structure"), "jurisdiction", "intent"))


def build_schedule_groups(structure: Dict[str, Any], cut_list: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Groups cut-list members by role and derives quantity, lengths and net board feet per group."""
    members = _need(cut_list, "members", "cut-list")
    groups: List[Dict[str, Any]] = []
    for role, (label, path) in SCHEDULE_ROLES.items():
        pieces = [m for m in members if m.get("role") == role]
        if not pieces:
            if role == "brace" and _need(structure, "bracing", "structure").get("enabled"):
                raise BuilderDocsInputError("MISSING_INPUT: cut-list has no brace members while bracing.enabled")
            if role == "brace":
                continue
            raise BuilderDocsInputError(f"MISSING_INPUT: cut-list has no {role} members")
        section = _section(structure, path)
        site = ".".join(path)
        width = float(_need(section, "actual_width_in", site))
        depth = float(_need(section, "actual_depth_in", site))
        cuts = [float(_need(_need(m, "stock", f"cut-list {m.get('id')}"), "cut_length_ft", f"cut-list {m.get('id')}.stock")) for m in pieces]
        orders = [float(m["stock"]["order_length_ft"]) for m in pieces]
        groups.append({
            "role": role, "label": label, "nominal": _need(section, "nominal_size", site), "qty": len(pieces),
            "cut_ft": max(cuts), "order_ft": max(orders),
            "bf": sum(width * depth / BOARD_FEET_DIVISOR * c for c in cuts),
            "order_bf": sum(width * depth / BOARD_FEET_DIVISOR * c for c in orders),
        })
    hub_pieces = [m for m in members if m.get("role") == "hub"]
    for member in hub_pieces:
        stock = _need(member,"stock",f"cut-list {member['id']}")
        width = float(_need(stock,"blank_width_in",f"cut-list {member['id']}.stock"))
        depth = float(_need(stock,"blank_depth_in",f"cut-list {member['id']}.stock"))
        length = float(stock["cut_length_ft"])
        groups.append({"role":"hub","label":member["id"] + " Crown Hub", "nominal":f"{width:g}x{depth:g} blank",
                       "qty":1,"cut_ft":length,"order_ft":stock["order_length_ft"],
                       "bf":width*depth/BOARD_FEET_DIVISOR*length,
                       "order_bf":width*depth/BOARD_FEET_DIVISOR*stock["order_length_ft"]})
    return groups


def build_schedule_row(group: Dict[str, Any]) -> str:
    """Formats the markdown timber-schedule row for one role group."""
    return (
        f"| {group['label']} | {group['nominal']} | {group['qty']} | {group['cut_ft']:.2f}' "
        f"| {group['order_ft']:.1f}' | {group['bf']:.2f} |"
    )


def total_board_feet(groups: List[Dict[str, Any]]) -> float:
    """Sums net board feet over all role groups."""
    return sum(g["bf"] for g in groups)


def _group_qty(groups: List[Dict[str, Any]], role: str) -> int:
    """Returns the piece count of ``role`` (the schedule always contains posts and rafters)."""
    return next(g["qty"] for g in groups if g["role"] == role)


# Read identity binding separately so standalone text generation is also traceable.
def _revision_lines(structure: dict, cut_list: dict) -> list[str]:
    """Require a current cut-list revision and return document identity lines."""
    meta = _need(structure,"meta","structure")
    for key in ("revision_id","revision_hash","source_hash"):
        value = _need(meta,key,"meta")
        if _need(cut_list,key,"cut-list") != value:
            raise BuilderDocsInputError(f"STALE_REVISION: cut-list {key} differs from structure.json")
    return [f"**Revision:** {meta['revision_id']}", f"**Revision hash:** {meta['revision_hash']}",
            f"**Source hash:** {meta['source_hash']}"]


# Concrete volume follows actual cast member lengths, including exposed pier tops.
def _foundation_quantities(structure: dict, cut_list: dict) -> dict:
    """Derive count, diameter, depth and concrete volume without assuming soil capacity."""
    footings = _need(structure,"footings","structure")
    diameter = float(_need(footings,"diameter_in","footings"))
    depth = float(_need(footings,"depth_in","footings"))
    grade = _need(footings,"concrete_grade","footings")
    pieces = [m for m in cut_list["members"] if m["role"] == "footing"]
    posts = sum(m["role"] == "post" for m in cut_list["members"])
    if pieces and len(pieces) != posts:
        raise BuilderDocsInputError("MISSING_INPUT: footing count differs from post count")
    length_sum = sum(m["stock"]["cut_length_ft"] for m in pieces) if pieces else posts*depth/12
    volume = math.pi*(diameter/12/2)**2*length_sum*.028316846592
    return {"count":posts,"diameter_in":diameter,"depth_in":depth,"concrete_grade":grade,
            "concrete_m3":volume,"ids":[m["id"] for m in pieces]}


# Roof envelopes become face area and board schedules, not triangular timber purchases.
def _roof_procurement_lines(structure: dict, cut_list: dict) -> list[str]:
    """List the six roof-face identities, site-cut boards and explicit planning waste."""
    decks = [m for m in cut_list["members"] if m["role"] == "roof_deck"]
    covers = [m for m in cut_list["members"] if m["role"] == "roof_covering"]
    if not decks and not covers:
        return []
    assembly = _section(structure,("roof","assembly"))
    covering = _need(_need(structure,"roof","structure"),"covering","roof")
    lines = ["\n## Roof Face & Board Procurement", "Deck faces are site-assembled tongue-and-groove boards; the triangular CAD envelopes are not solid triangular timber orders.",
             "| Face ID | Slope area (sq ft) | Board rows | Deck thickness (in) |", "|---|---:|---:|---:|"]
    for member in decks:
        face = member["roof_face"]
        lines.append(f"| {member['id']} | {face['area_sqft']:.3f} | {len(face['board_rows'])} | {face['normal_thickness_in']:g} |")
    deck_area = sum(m["roof_face"]["area_sqft"] for m in decks)
    cover_area = sum(m["roof_face"]["area_sqft"] for m in covers)
    dw = float(_need(assembly,"deck_waste_allowance_pct","roof.assembly"))
    cw = float(_need(assembly,"covering_waste_allowance_pct","roof.assembly"))
    lines.extend([f"- Decking net slope area: {deck_area:.3f} sq ft; planning allowance {dw:g}% → {deck_area*(1+dw/100):.2f} sq ft procurement basis.",
                  f"- {covering} net area: {cover_area:.3f} sq ft; planning allowance {cw:g}% → {cover_area*(1+cw/100):.2f} sq ft procurement basis.",
                  "- Covering face IDs: " + ", ".join(m["id"] for m in covers),
                  "\n### Per-face cut-board rows (parallel to each eave)",
                  "| Board ID | Offset from eave (ft) | Coverage width (in) | Long edge / blank (ft) | Short edge (ft) | Stock order length (ft) |",
                  "|---|---:|---:|---:|---:|---:|"])
    for member in decks:
        for row in member["roof_face"]["board_rows"]:
            lines.append(f"| {row['row_id']} | {row['offset_from_eave_ft']:.3f} | {row['coverage_width_in']:.3f} | {row['blank_length_ft']:.3f} | {row['upper_edge_length_ft']:.3f} | {row['order_length_ft']:g} |")
    lines.append("Board widths must match usable installed T&G coverage. Verify field templates before trimming hip edges; short final strips may be ripped from a full board. Stock rounding and waste overlap: optimize offcuts before ordering.")
    return lines


# Generate the whole procurement schedule from member identities and stock blanks.
def generate_lumber_purchase_list(structure: Dict[str, Any], cut_list: Dict[str, Any]) -> str:
    """Generate timber, hub, roof board and concrete schedules with revision binding."""
    identity = _revision_lines(structure,cut_list)
    groups = build_schedule_groups(structure,cut_list)
    foundation = _foundation_quantities(structure,cut_list)
    post_nominal = next(g["nominal"] for g in groups if g["role"] == "post")
    lines = ["# Lumber Purchase & Hardware Procurement List", *identity,
             f"**Jurisdiction / Region:** {_region(structure)}",
             f"**Total Board Feet (Net Fabrication):** {total_board_feet(groups):.2f} BF\n",
             f"**Rounded stock purchase quantity:** {sum(g['order_bf'] for g in groups):.2f} BF before additional planning contingency.",
             "## Timber Schedule (Long-point Blanks; Rounded Stock Order Lengths)",
             "| Member Role | Nominal Size | Quantity | Cut Length (ft) | Recommended Stock Order Length | Subtotal (BF) |",
             "|---|---|---|---|---|---|", *[build_schedule_row(g) for g in groups],
             "Timber IDs: " + ", ".join(m["id"] for m in cut_list["members"] if m["role"] not in ("footing","roof_deck","roof_covering")),
             "Blank lengths enclose actual solid vertices including beam miter long points. Net BF describes enclosing fabrication blanks; supplier minimum lengths and trims can add waste.",
             "\n## Foundation & Connection Procurement",
             f"- Post Standoff Bases: {post_nominal} raised anchored metal shoes (Qty: {foundation['count']}); timber remains above concrete. Connector selection/capacity and fastener schedule require engineering and manufacturer confirmation.",
             f"- Concrete Footings: {foundation['diameter_in']:g}\" diameter x {foundation['depth_in']:g}\" below grade; {foundation['concrete_grade']} concrete (Qty: {foundation['count']}).",
             f"- Net pier concrete, including modelled exposed tops: {foundation['concrete_m3']:.3f} m³ before delivery/spillage allowance.",
             "- Pier IDs: " + ", ".join(foundation["ids"]),
             "- Pier dimensions are provisional; hard ground observed by the owner does not establish verified soil bearing, uplift resistance or foundation capacity.",
             *_roof_procurement_lines(structure,cut_list)]
    return "\n".join(lines)


# Price only explicitly sourced planning inputs; unresolved lines remain quotation items.
def generate_budget_estimate(structure: Dict[str, Any], cut_list: Dict[str, Any]) -> str:
    """Generate a quantity-based planning budget without invented allowances or totals."""
    identity = _revision_lines(structure,cut_list)
    groups = build_schedule_groups(structure,cut_list)
    foundation = _foundation_quantities(structure,cut_list)
    procurement = structure.get("materials",{}).get("procurement",{})
    rates = procurement.get("planning_prices",{})
    roof_assembly = structure.get("roof",{}).get("assembly",{})
    deck_area = sum(m["roof_face"]["area_sqft"] for m in cut_list["members"] if m["role"] == "roof_deck")
    cover_area = sum(m["roof_face"]["area_sqft"] for m in cut_list["members"] if m["role"] == "roof_covering")
    covering = structure.get("roof",{}).get("covering")
    timber_waste = float(_need(procurement,"waste_allowance_pct","materials.procurement")) if procurement else None
    order_bf = sum(g["order_bf"] for g in groups)
    timber_quantity = order_bf*(1+timber_waste/100) if timber_waste is not None else order_bf
    rows = [("Rounded timber stock" + (f" + {timber_waste:g}% planning contingency" if timber_waste is not None else ""),timber_quantity,"BF","timber_cad_per_bf"),
            ("Concrete",foundation["concrete_m3"],"m³","concrete_cad_per_m3")]
    if "hardware_cad" in rates:
        rows.append(("Connection hardware planning allowance",1,"lot","hardware_cad"))
    if deck_area:
        dw = float(_need(roof_assembly,"deck_waste_allowance_pct","roof.assembly"))
        rows.append(("Roof T&G boards",deck_area*(1+dw/100),"sq ft","decking_cad_per_sqft"))
    if cover_area:
        cw = float(_need(roof_assembly,"covering_waste_allowance_pct","roof.assembly"))
        key = "cedar_shingles_cad_per_sqft" if covering == "cedar_shingles" else "metal_roof_cad_per_sqft"
        rows.append((str(covering),cover_area*(1+cw/100),"sq ft",key))
    lines = ["# Budget Estimate & Material Cost Breakdown", *identity,
             f"**Pricing Region:** {_region(structure)}",
             "**Default Rate Basis:** none. Explicit planning assumptions below include supplier comparators and disclosed unsourced allowances; these are not project quotations.",
             "| Item | Quantity | Planning rate (CAD) | Known line cost (CAD) | Basis/source |",
             "|---|---:|---:|---:|---|"]
    subtotal = 0.0
    for label,quantity,unit,key in rows:
        rate_record = rates.get(key)
        if not rate_record:
            lines.append(f"| {label} | {quantity:.3f} {unit} | Quote required | — | No supplier rate supplied |")
            continue
        rate = float(_need(rate_record,"rate",f"planning_prices.{key}"))
        if "source_url" not in rate_record:
            _need(rate_record,"source_url",f"planning_prices.{key}")
        source = rate_record["source_url"]
        basis = _need(rate_record,"basis",f"planning_prices.{key}")
        cost = quantity*rate
        subtotal += cost
        reference = f"[reference]({source})" if source else "no published supplier price; quote required"
        lines.append(f"| {label} | {quantity:.3f} {unit} | ${rate:.2f}/{unit} | ${cost:,.2f} | {basis}; {reference} |")
    lines.extend(["| Anchors, post shoes, straps/pegs, engineered fasteners, rebar, flashing and underlayment | To be specified | Quote required | — | Selected products and connection design pending |",
                  f"\n**Known priced lines only:** ${subtotal:,.2f} CAD. This is not a complete project total.",
                  "## Disclosures & Exclusions",
                  "- **LABOR EXCLUSION:** Labour, excavation, paver cutting/reinstatement, lifting equipment and professional engineering are excluded; obtain project-specific quotations.",
                  "- **TAX EXCLUSION:** GST/PST and delivery charges are excluded.",
                  f"- Planning comparison rates are not quotations for structural-grade {str((structure.get('materials') or {}).get('primary') or 'timber').lower()} or this roof specification; confirm species, grade, availability and minimum stock lengths.",
                  "- Site soil and all load/connection capacities remain unverified; budget quantities do not certify structural adequacy."])
    return "\n".join(lines)


def _hub_phase_lines(sides: int, rafters: int) -> List[str]:
    """Hub/rafter hoisting steps; the tripod method applies only when the rafters divide into three equal sets."""
    if sides % TRIPOD_RAFTERS == 0:
        step = sides // TRIPOD_RAFTERS
        spacing = "alternating " if step == 2 else f"every {step}th "
        return [
            "### Phase 4.3 — Tripod-First Hub and Rafter Hoisting",
            f"1. Install three {spacing}rafters into the central hub on ground level.",
            f"2. Hoist this tripod assembly onto three {spacing}beam seats on the beam ring.",
            "3. Temporarily brace and support the tripod to the beam ring; maintain lifting/support control until the erection supervisor confirms stability.",
            f"4. Install the remaining {rafters - TRIPOD_RAFTERS} rafters one at a time into the open hub slots.",
            "5. Confirm hub is centred over the layout stake with plumb bob.",
            f"6. Secure structural fasteners and pegs only after all {rafters} rafters are seated and verified.\n",
        ]
    return [
        "### Phase 4.3 — Balanced Hub and Rafter Hoisting",
        "1. Seat the hub on temporary support at its design elevation, centred over the layout stake.",
        "2. Install rafters in opposing pairs around the beam ring to keep the hub balanced.",
        f"3. Confirm hub plumb after each pair until all {rafters} rafters are seated.",
        f"4. Secure structural fasteners and pegs only after all {rafters} rafters are seated and verified.\n",
    ]


# Site placement follows the confirmed paving circle and two fence clearances.
def _site_phase_lines(structure: dict, cut_list: dict) -> list[str]:
    """Describe site preparation and provisional piers from the recorded site inputs."""
    foundation = _foundation_quantities(structure,cut_list)
    site = structure.get("intent",{}).get("site")
    lines = ["## Phase 1 — Site Layout & Foundation",
             "1. Establish the centre benchmark and stake the CAD post centres; confirm property boundaries and setbacks before excavation."]
    if site:
        off = _need(site,"planned_posts_off_paving","intent.site")
        paved = _need(site,"planned_posts_through_main_patio","intent.site")
        diameter = _need(site,"circle_outer_diameter_in","intent.site")
        left = _need(site,"left_fence_to_nearest_paving_in","intent.site")
        top = _need(site,"top_fence_to_nearest_paving_in","intent.site")
        lines.extend([f"2. Centre the roof over the {diameter:g}-inch circular paving. The shortest fence-to-paving gaps are {left:g} inches left and {top:g} inches at the top/south-facing side; these are not roof/property-line setbacks.",
                      f"3. Prepare {off} posts in the beds and {paved} posts through the main patio. Lift or cut pavers locally for the patio piers; retain sound pieces and reinstate compacted bedding and pavers around each independent pier."])
    lines.extend([f"- Provisional foundation quantity: {foundation['count']} piers, {foundation['diameter_in']:g} inches diameter and {foundation['depth_in']:g} inches below grade; {foundation['concrete_m3']:.3f} m³ net concrete including modelled exposed tops.",
                  f"- Proposed concrete: {foundation['concrete_grade']}. Do not pour to provisional dimensions until engineered footing/anchor release confirms frost depth, bearing, uplift and exposure requirements.",
                  f"- Use raised anchored post shoes; {str((structure.get('materials') or {}).get('primary') or 'timber').lower()} must remain above the concrete and paving. Anchor embedment, reinforcement and concrete curing follow the approved connection/foundation specification."])
    return lines


# Read backing settings from the cut list rather than recalculating roof angles in prose.
def _backing_lines(cut_list: dict) -> list[str]:
    """Emit every primary hip rafter backing angle and actual centre-to-arris drop."""
    rows = [m for m in cut_list["members"] if "backing" in m]
    if not rows:
        return []
    return ["### Primary Hip Rafter Backing",
            "Back both upper arrises to the adjacent deck planes; retain the centre ridge. Confirm with scrap and full-size roof-face templates before final cutting.",
            "| Rafter ID | Backing angle (deg) | Centre-to-arris drop (in) |", "|---|---:|---:|"] + [
            f"| {m['id']} | {m['backing']['angle_deg']:.2f} | {m['backing']['drop_in']:.3f} |" for m in rows]


# Roof instructions depend on the selected covering, not a generic shingles sentence.
def _roof_phase_lines(structure: dict, cut_list: dict) -> list[str]:
    """Specify site-assembled decking followed by the selected covering installation."""
    covering = structure.get("roof",{}).get("covering")
    lines = ["## Phase 4 — Roof Decking & Finishing",
             "1. Install the site-cut tongue-and-groove board rows parallel to each eave, supported by the backed hip rafters. Deck1–DeckN are face envelopes, not solid triangular boards; use the per-face cut-board schedule and field templates."]
    if covering == "cedar_shingles":
        lines.append("2. Install compatible underlayment, drainage/ventilation layer, graded cedar shingles and hip caps according to the selected exposure and Cedar Shake & Shingle Bureau installation guidance. Confirm the deck ventilation arrangement with the roofer.")
    elif covering and "metal" in covering:
        lines.append("2. Install the selected metal roof system with compatible underlayment, custom hip/ridge flashings, clips/fasteners, ventilation and thermal-movement clearances per its manufacturer. Obtain a six-face panel shop layout; the CAD covering faces represent an envelope rather than individual metal sheets.")
    else:
        lines.append("2. Install the specified underlayment and selected roof covering according to the approved manufacturer's system.")
    lines.append("3. Keep temporary bracing until the engineered permanent connection/bracing system is complete and the erection supervisor confirms release.")
    return lines


def generate_assembly_guide(structure: Dict[str, Any], cut_list: Dict[str, Any]) -> str:
    """Generates the site erection and assembly sequence guide markdown."""
    identity = _revision_lines(structure,cut_list)
    sides = int(_need(_need(structure, "structure", "structure"), "sides", "structure"))
    shape = _need(_need(structure, "layout", "structure"), "shape", "layout")
    geom = _need(structure, "geometry", "structure")
    cc = _need(geom, "compound_cut", "geometry")
    miter = float(_need(cc, "miter_deg", "geometry.compound_cut"))
    bevel = float(_need(cc, "bevel_deg", "geometry.compound_cut"))
    bm = float(_need(_need(geom, "beam_ring", "geometry"), "beam_miter_deg", "geometry.beam_ring"))
    hub_type = _need(_need(structure, "hub", "structure"), "type", "hub")
    rafters = _group_qty(build_schedule_groups(structure, cut_list), "rafter_primary")

    lines = [
        "# Structural Assembly & Site Erection Guide",
        *identity,
        "**Release status:** Concept pending engineered connection/footing release; geometry and procurement quantities do not certify snow/wind/soil capacity.",
        f"**Structure Type:** {shape.title()} Timber Frame",
        f"**Saw Setting Verification:** Rafter compound/apex cut Miter: {miter:.2f}°, Bevel: {bevel:.2f}° | Beam Ring Miter: {bm:.2f}°\n",
        f"**Exact sealed angle records:** miter {cc['miter_deg']}°, bevel {cc['bevel_deg']}°, beam miter {geom['beam_ring']['beam_miter_deg']}°. Rounded display values above are for reading; use full-size templates and the cut-list planes for setup.",
        "> **TEST-CUT MANDATORY WARNING:** Always make test cuts on scrap lumber pieces before cutting expensive final timber members to confirm bevel and miter blade setups.\n",
        *_site_phase_lines(structure,cut_list),
        "## Phase 2 — Post & Beam Ring Erection",
        "1. Mount standoff post bases to anchor bolts.",
        "2. Erect posts, plumb with level, and install temporary diagonal bracing.",
        f"3. Fly beam ring members (mitered at {bm:.2f}°) and fasten beam-to-post joints.\n",
        *_backing_lines(cut_list),
        "## Phase 3 — Hub & Rafter Assembly",
    ]
    if hub_type != "none":
        lines.extend(_hub_phase_lines(sides, rafters))
    else:
        lines.append("1. Install ridge beam and primary rafters according to roof framing plan.\n")

    lines.extend(_roof_phase_lines(structure,cut_list))
    return "\n".join(lines)


def generate_builder_docs(
    staging_dir: Optional[Path] = None,
    outputs_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Loads inputs, produces all 3 markdown documents, and outputs stage results (FAIL on missing inputs)."""
    s_dir = Path(staging_dir) if staging_dir is not None else default_staging_dir()
    o_dir = Path(outputs_dir) if outputs_dir is not None else default_outputs_dir()

    struct_path = s_dir / "structure.json"
    cut_list_path = o_dir / CUT_LIST_RELPATH

    if not struct_path.exists():
        return {"status": "FAIL", "reason": f"structure.json missing at {struct_path}"}

    if not cut_list_path.exists():
        return {"status": "FAIL", "reason": f"cut-list.json missing at {cut_list_path}"}

    structure = json.loads(struct_path.read_text(encoding="utf-8"))
    cut_list = json.loads(cut_list_path.read_text(encoding="utf-8"))

    try:
        _revision_lines(structure,cut_list)
        documents = {
            "lumber-purchase-list.md": generate_lumber_purchase_list(structure, cut_list),
            "budget-estimate.md": generate_budget_estimate(structure, cut_list),
            "assembly-guide.md": generate_assembly_guide(structure, cut_list),
        }
    except BuilderDocsInputError as error:
        return {"status": "FAIL", "reason": str(error)}

    o_dir.mkdir(parents=True, exist_ok=True)
    for name, text in documents.items():
        (o_dir / name).write_text(text, encoding="utf-8")

    return {
        "stage": "builder-docs-generator",
        "status": "COMPLETE",
        "outputs": [str(o_dir / name) for name in documents],
        "regional_pricing": _region(structure),
        "next_stage": "document-compiler",
    }


def main() -> None:
    """CLI entrypoint for running builder docs compilation."""
    s_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    o_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    res = generate_builder_docs(s_dir, o_dir)
    print(json.dumps(res, indent=2))
    if res["status"] != "COMPLETE":
        sys.exit(1)


if __name__ == "__main__":
    main()
