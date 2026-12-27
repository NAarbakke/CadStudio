r"""Generate an engineering PDF from saved CAD and a YAML report manifest.

    .venv\Scripts\python reports\engineering_report.py models\naca_lewis_16in_ramjet\reports\naca_lewis_16in_ramjet.yaml

Paths in the manifest resolve from the project root. --build regenerates the
Python model first. Report data does not override the model's geometry.
"""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import importlib.util
from importlib import metadata as package_metadata
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from xml.sax.saxutils import escape

import pymupdf as fitz
import yaml
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "integrations")]
from cadcli import cad_exe, part_labels, row_members, snapshot as cad_snapshot  # noqa: E402

NAVY = colors.HexColor("#142C42")
BLUE = colors.HexColor("#087F9B")
MUTED = colors.HexColor("#526778")
PALE = colors.HexColor("#EDF4F7")
WIDTH, HEIGHT = A4
MARGIN = 42
BODY_WIDTH = WIDTH - 2 * MARGIN
UNIT_MM = {"mm": 1.0, "in": 25.4, "m": 1000.0}


class UniqueLoader(yaml.SafeLoader):
    """Safe YAML with duplicate-key rejection, including merged mappings."""


def unique_mapping(loader, node, deep=False):
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ValueError(f"Duplicate YAML key: {key!r}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_config(path, require_step=True):
    cfg = yaml.load(Path(path).read_text(encoding="utf-8"), Loader=UniqueLoader)
    if not isinstance(cfg, dict) or cfg.get("schema_version") != 1:
        raise ValueError("Report requires schema_version: 1")
    for key in ("title", "model", "renders", "drawings"):
        if not cfg.get(key):
            raise ValueError(f"Missing report field: {key}")
    for key in ("source", "step"):
        path_value = ROOT / cfg["model"][key]
        if (key == "source" or require_step) and not path_value.is_file():
            raise ValueError(f"Missing {key}: {path_value}")
    names = [item["id"] for item in cfg["renders"]]
    if len(set(names)) != len(names) or any(Path(n).name != n for n in names):
        raise ValueError("Render IDs must be unique simple filenames")
    for item in cfg["renders"]:
        if item.get("image") and not (ROOT / item["image"]).is_file():
            raise ValueError(f"Missing picture, draw it first: {ROOT / item['image']}")
    source_ids = {item["id"] for item in cfg.get("sources", [])}
    for item in cfg.get("specifications", []):
        if item.get("source") and item["source"] not in source_ids:
            raise ValueError(f"Unknown specification source: {item['source']}")
    return cfg


def load_model(path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def scalar(value, module):
    """A literal mm coordinate or a named model constant with explicit units."""
    if isinstance(value, dict):
        parameter, unit = value["parameter"], value.get("unit", "mm")
        if parameter.startswith("_") or unit not in UNIT_MM:
            raise ValueError(f"Invalid parameter/unit: {parameter}, {unit}")
        value = getattr(module, parameter) * UNIT_MM[unit]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"Expected a finite numeric coordinate, got {value!r}")
    return float(value)


def point(values, module):
    if len(values) != 3:
        raise ValueError("Drawing points require three coordinates")
    return tuple(scalar(value, module) for value in values)


def run(args, **kwargs):
    print("Running " + " ".join(str(a) for a in args[1:3]), flush=True)
    result = subprocess.run(args, cwd=ROOT, text=True, encoding="utf-8", errors="replace",
                            capture_output=True, **kwargs)
    if result.returncode:
        raise RuntimeError((result.stdout + result.stderr)[-6000:])
    return result.stdout


def picture_path(view, work):
    """Where a manifest render's picture is: the finished file named by `image`, or the one drawn for this report."""
    return ROOT / view["image"] if view.get("image") else work / (view["id"] + ".png")


def render_views(cfg, step, work):
    """One PNG per manifest render. `source: glb` renders the model's GLB (fast, copes with the big engines; no
    hiding or sections); `image` names a finished picture, which is used as it is; the default renders the STEP."""
    labels = set(part_labels(step)) if any(view.get("hide") for view in cfg["renders"]) else set()
    outputs = {}
    for view in cfg["renders"]:
        target = picture_path(view, work)
        if view.get("image"):
            outputs[view["id"]] = target
            continue
        if view.get("source") == "glb":
            default = Path(cfg["model"]["step"]).parents[1] / "GLB" / (Path(cfg["model"]["step"]).stem + ".glb")
            glb = ROOT / cfg["model"].get("glb", default)
            cad_snapshot(glb, target, width=2400, height=1400, camera=view.get("camera", "210:20"),
                         display=view.get("display", "render"))
            outputs[view["id"]] = target
            print(f"Rendered {view['id']} (GLB)", flush=True)
            continue
        missing = [name for name in view.get("hide", []) if not row_members([name], labels)]
        if missing:
            raise ValueError(f"Unknown render parts: {missing}")
        cad_snapshot(step, target, width=2400, height=1400, camera=view.get("camera", "210:20"),
                     display=view.get("display", "render"), hide=row_members(view.get("hide", []), labels),
                     section=view.get("section", "XY") if view.get("mode") == "section" else None)
        outputs[view["id"]] = target
        print(f"Rendered {view['id']}", flush=True)
    return outputs


def dimensions(view, entries, module):
    for dim in entries:
        kind = dim["type"]
        if kind == "overall":
            view.overall()
        elif kind == "linear":
            view.dim(point(dim["p1"], module), point(dim["p2"], module),
                     orientation=dim.get("orientation"), offset=dim.get("offset"))
        elif kind in ("diameter", "radius"):
            getattr(view, kind)(point(dim["center"], module), scalar(dim["radius"], module),
                               angle=dim.get("angle", 45))
        elif kind == "note":
            view.note(dim["text"], point(dim["at"], module), offset=tuple(dim.get("offset", [10, 10])))
        else:
            raise ValueError(f"Unknown dimension type: {kind}")


SCALES = [1, 1 / 2, 1 / 2.5, 1 / 5, 1 / 10, 1 / 15, 1 / 20, 1 / 25, 1 / 30, 1 / 40, 1 / 50, 1 / 75, 1 / 100,
          1 / 150, 1 / 200]


def fit_scale(size):
    """Largest standard scale at which the three views of a model along +X fit an A3 sheet."""
    length, dia = size.X, max(size.Y, size.Z)
    for scale in SCALES:
        if (length + dia) * scale + 60 <= 380 and 2 * dia * scale + 60 <= 220:
            return scale
    return SCALES[-1]


def tolerate_degenerate_edges():
    """Projected edges shorter than the kernel tolerance come out as zero-length entities, which cad's drawing check
    rejects. They draw nothing, so they are ignored; every other error still stops the report."""
    from cad.engine.export import dxf as drawing_checks
    original = drawing_checks.raise_on_error_findings
    if getattr(original, "tolerant", False):
        return

    def tolerant(findings, *, label=""):
        original([f for f in findings if f.code != "zero_length_entity"], label=label)
    tolerant.tolerant = True
    drawing_checks.raise_on_error_findings = tolerant


def make_drawings(cfg, shape, parts, module, output):
    """Write the drawing sheets. The kernel's hidden-line projection fails on a few spline faces (a revolved seam in the
    wrong place), and it runs when the sheets are rendered. On a failure each part is projected alone; a failing part
    is turned about the engine axis (+X) to move its seam, if that leaves its volume and centre of mass unchanged, or
    else left out. Both are named on the sheet."""
    tolerate_degenerate_edges()
    try:
        return draw_sheets(cfg, shape, parts, module, output)
    except Exception as error:
        print(f"Projection failed ({str(error)[:80]}); probing the parts one by one", flush=True)
    import build123d as bd
    from cad.eng_drawing import Sheet, eng_drawing

    def projects(part):
        @eng_drawing(out=str(output.with_name("probe.pdf")))
        def probe():
            sheet = Sheet("A3", scale=fit_scale(part.bounding_box().size), title="probe")
            sheet.three_views(part, hidden=False, centre_marks=False)
            return [sheet]
        try:
            probe()
            return True
        except Exception:
            return False

    turned, omitted, replaced = [], [], {}
    for part in parts:
        if projects(part):
            continue
        for angle in (0.5, 5.0, 37.0, 90.0):
            copy = part.rotate(bd.Axis.X, angle)
            same = (abs(copy.volume - part.volume) < 1e-6 * part.volume
                    and (copy.center() - part.center()).length < 1e-3)
            if same and projects(copy):
                copy.label = part.label
                replaced[part.label] = copy
                turned.append(part.label)
                break
        else:
            omitted.append(part.label)
    if not (turned or omitted):
        raise RuntimeError("Drawing projection failed and no single part is to blame")
    print(f"Turned about the axis for the drawings: {turned}; left out: {omitted}", flush=True)
    return draw_sheets(cfg, shape, [replaced.get(p.label, p) for p in parts], module, output, omitted, turned)


def draw_sheets(cfg, shape, parts, module, output, omitted=(), turned=()):
    import build123d as bd
    from cad.eng_drawing import Sheet, eng_drawing
    by_label = {part.label: part for part in parts}
    shown = [part for part in parts if part.label not in omitted]

    @eng_drawing(out=str(output))
    def engineering_drawings():
        sheets = []
        for definition in cfg["drawings"]:
            selected = bd.Compound(children=shown) if omitted or turned else shape
            if definition.get("parts"):
                missing = {name for name in definition["parts"] if not row_members([name], by_label)}
                if missing:
                    raise ValueError(f"Unknown drawing parts: {sorted(missing)}")
                selected = bd.Compound(children=[by_label[name] for name in row_members(definition["parts"], by_label) if name not in omitted])
            scale = definition["scale"]
            if scale == "auto":
                scale = fit_scale(selected.bounding_box().size)

            def draw(subject):
                notes = list(definition.get("notes", []))
                if turned:
                    notes.append("TURNED ABOUT THE AXIS FOR PROJECTION: " + ", ".join(sorted(turned)).upper())
                if omitted:
                    notes.append("NOT PROJECTED (HIDDEN-LINE FAILURE): " + ", ".join(sorted(omitted)).upper())
                sheet = Sheet(definition.get("size", "A3"), scale=scale,
                              title=definition["title"], part_number=cfg.get("document_id", ""),
                              revision=cfg.get("revision", "A"), author="CadStudio", units="mm",
                              material="See report", text_height=2.8, notes=notes)
                if definition.get("views"):
                    views = {item["name"]: sheet.view(subject, item["name"], at=tuple(item["at"]),
                                                     hidden=item.get("hidden", False), centre_marks=False,
                                                     label=item.get("label")) for item in definition["views"]}
                else:
                    top, front, right = sheet.three_views(subject, hidden=False, centre_marks=False)
                    views = {"top": top, "front": front, "right": right}
                return sheet, views

            sheet, views = draw(selected)
            for name, entries in definition.get("dimensions", {}).items():
                if name not in views:
                    raise ValueError(f"Dimension refers to absent view: {name}")
                dimensions(views[name], entries, module)
            sheets.append(sheet)
        return sheets

    engineering_drawings()


class Report:
    def __init__(self, output, cfg):
        self.pdf = canvas.Canvas(str(output), pagesize=A4, pageCompression=1)
        self.cfg, self.page, self.heading = cfg, 0, ("", "")
        self.pdf.setTitle(cfg["title"] + " - Engineering report")
        self.pdf.setAuthor("CadStudio")
        self.style = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=15, textColor=NAVY)

    def paragraph(self, text, x, y, width=BODY_WIDTH, size=10, colour=NAVY):
        style = ParagraphStyle("block", parent=self.style, fontSize=size, leading=size * 1.5, textColor=colour)
        paragraph = Paragraph(escape(str(text)).replace("\n", "<br/>"), style)
        _, height = paragraph.wrap(width, HEIGHT)
        if y - height < 55:
            y = self.next_page(y, height)
        paragraph.drawOn(self.pdf, x, y - height)
        return y - height - 9

    def next_page(self, y, height):
        """Continue on a new page with the same heading when `height` does not fit above the footer."""
        if height > HEIGHT - 190:
            raise ValueError("Report block is taller than a page")
        self.end()
        return self.start(self.heading[0] + " (continued)", "Continued" if self.heading[1] else "")

    def start(self, title, subtitle=""):
        if not title.endswith(" (continued)"):
            self.heading = (title, subtitle)
        self.page += 1
        pdf = self.pdf
        pdf.setFillColor(BLUE)
        pdf.rect(MARGIN, HEIGHT - 43, 32, 4, fill=1, stroke=0)
        pdf.setFont("Helvetica-Bold", 8)
        pdf.drawString(MARGIN + 43, HEIGHT - 43, "CADSTUDIO / ENGINEERING REPORT")
        y = self.paragraph(title, MARGIN, HEIGHT - 73, size=22)
        if subtitle:
            y = self.paragraph(subtitle, MARGIN, y, size=10, colour=MUTED)
        pdf.setStrokeColor(colors.HexColor("#D7E3EA"))
        pdf.line(MARGIN, 42, WIDTH - MARGIN, 42)
        pdf.setFont("Helvetica", 8)
        pdf.setFillColor(MUTED)
        pdf.drawString(MARGIN, 27, f"{self.cfg.get('document_id', '')} / REV {self.cfg.get('revision', 'A')}")
        pdf.drawRightString(WIDTH - MARGIN, 27, f"{self.page:02d}")
        return y - 10

    def image(self, path, y, height):
        self.pdf.drawImage(ImageReader(str(path)), MARGIN, y - height, BODY_WIDTH, height,
                           preserveAspectRatio=True, anchor="c", mask="auto")
        return y - height - 8

    def table(self, rows, widths, y):
        cells = [[Paragraph(escape(str(cell)), ParagraphStyle("cell", parent=self.style,
                  fontSize=8, leading=11)) for cell in row] for row in rows]
        table = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), PALE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LINEBELOW", (0, 0), (-1, 0), 0.7, BLUE),
            ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#D7E3EA")),
            ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        while True:
            _, height = table.wrap(BODY_WIDTH, HEIGHT)
            if y - height >= 55:
                break
            pieces = table.split(BODY_WIDTH, y - 55)
            if len(pieces) < 2:  # not even the header and one row fit: start a new page
                y = self.next_page(y, 0)
                continue
            head, table = pieces[0], pieces[1]
            _, h = head.wrap(BODY_WIDTH, HEIGHT)
            head.drawOn(self.pdf, MARGIN, y - h)
            y = self.next_page(y, h)
        table.drawOn(self.pdf, MARGIN, y - height)
        return y - height - 18

    def end(self):
        self.pdf.showPage()


def assembly_of(module):
    """{part label: sub-assembly} from the model's GROUPS, empty when it has none."""
    return {label: group for group, labels in getattr(module, "GROUPS", {}).items() for label in labels}


def component_of(label, module):
    """The component a part belongs to: the row of copies (blade_003 -> blade), or the part itself."""
    name = re.sub(r"_\d{3,}$", "", label)
    return name if name in getattr(module, "REPEATS", {}) else label


def exact_volumes(parts):
    """volume(part) by adaptive integration (build123d's quick `.volume` is off on spline skins, and can even have the wrong
    sign), measured once for the copies that share a geometry."""
    from compare import volume
    from model_check import geometry
    known = {}

    def measure(part):
        key = geometry(part)
        if key not in known:
            known[key] = volume(part)
        return known[key]
    return measure


def component_rows(cfg, parts, module, volume_of=lambda part: part.volume):
    owner = assembly_of(module)
    has_material = bool(cfg.get("part_materials"))
    rows = [["Component", "Sub-assembly", "Length / mm", "Volume / L"] + (["Material", "Mass / kg"] if has_material else [])]
    assigned = cfg.get("part_materials", {})
    materials = cfg.get("materials", {})
    components = {}
    for part in parts:                                        # copies in a row share one geometry: one line for the row
        components.setdefault(component_of(part.label, module), []).append(part)
    known_labels = components.keys()
    if set(assigned) - known_labels:
        raise ValueError("Material assignment names a missing component")
    for label, copies in components.items():
        part, material_id = copies[0], assigned.get(label)
        material = materials.get(material_id) if material_id else None
        if material_id and material is None:
            raise ValueError(f"Unknown material ID: {material_id}")
        density = material.get("density_kg_m3") if material else None
        if density is not None and (isinstance(density, bool) or not isinstance(density, (int, float))
                                    or not math.isfinite(density) or density <= 0):
            raise ValueError("Material density must be finite and positive in kg/m3")
        volume = volume_of(part) * len(copies)
        row = [label.replace("_", " ") + (f" x {len(copies)}" if len(copies) > 1 else ""), owner.get(label, "").replace("_", " "),
               f"{part.bounding_box().size.X:.1f}", f"{volume / 1e6:.3f}"]
        if has_material:
            row += [material.get("name", material_id) if material else "Unknown",
                    f"{volume * density * 1e-9:.3f}" if density else "Unknown"]
        rows.append(row)
    return rows


def assembly_rows(parts, module, volume_of=lambda part: part.volume):
    owner = assembly_of(module)
    totals = {}
    for part in parts:
        name = owner.get(component_of(part.label, module), "(ungrouped)")
        count, volume = totals.get(name, (0, 0.0))
        totals[name] = (count + 1, volume + volume_of(part))
    return [["Sub-assembly", "Parts", "Volume / L"]] + [[name.replace("_", " "), str(c), f"{v / 1e6:.2f}"]
                                                     for name, (c, v) in totals.items()]


def write_report(cfg, shape, parts, module, renders, output, fingerprints, volume_of):
    report = Report(output, cfg)
    y = report.start(cfg["title"], cfg.get("subtitle", ""))
    y = report.paragraph(cfg.get("summary", ""), MARGIN, y)
    y = report.image(renders[cfg["renders"][0]["id"]], y, 275)
    bbox = shape.bounding_box().size
    y = report.table([["MODEL LENGTH", "MAXIMUM ENVELOPE", "COMPONENTS"],
                      [f"{bbox.X:,.1f} mm", f"{bbox.Y:,.1f} x {bbox.Z:,.1f} mm", str(len(parts))]],
                     [BODY_WIDTH / 3] * 3, y)
    y = report.paragraph(cfg.get("status", "Study reconstruction"), MARGIN, y, colour=BLUE)
    report.paragraph("Prepared " + date.today().isoformat() + ". Dimensions are in millimetres unless stated. "
                     "The appended A3 sheets retain their native drawing scale.", MARGIN, y, size=9, colour=MUTED)
    report.end()

    extra = cfg["renders"][1:]
    for index in range(0, len(extra), 2):
        y = report.start("Visual inspection", "Views generated from the saved STEP geometry")
        for view in extra[index:index + 2]:
            y = report.paragraph(view.get("title", view["id"]), MARGIN, y, size=12, colour=BLUE)
            y = report.image(renders[view["id"]], y, 205)
            y = report.paragraph(view.get("caption", ""), MARGIN, y, size=9, colour=MUTED)
        report.end()

    y = report.start("Dimensions and components", "Model measurements and reference values")
    rows = [["Specification", "Value", "Basis"]]
    for item in cfg.get("specifications", []):
        value = item.get("value", "Unknown")
        if isinstance(value, dict):
            mm_value = scalar(value, module)
            unit = item.get("unit", "mm")
            if unit not in UNIT_MM:
                raise ValueError(f"Unknown specification unit: {unit}")
            value = f"{mm_value / UNIT_MM[unit]:g} {unit}"
        rows.append([item["label"], value, item.get("basis", "")])
    if len(rows) > 1:
        y = report.table(rows, [BODY_WIDTH * .39, BODY_WIDTH * .22, BODY_WIDTH * .39], y)
    if getattr(module, "GROUPS", None):
        y = report.paragraph("Sub-assemblies", MARGIN, y, size=12, colour=BLUE)
        y = report.table(assembly_rows(parts, module, volume_of), [BODY_WIDTH * .6, BODY_WIDTH * .15, BODY_WIDTH * .25], y)
    y = report.paragraph("Component inventory", MARGIN, y, size=12, colour=BLUE)
    widths = (.30, .22, .12, .12, .14, .10) if cfg.get("part_materials") else (.38, .28, .17, .17)
    y = report.table(component_rows(cfg, parts, module, volume_of), [BODY_WIDTH * w for w in widths], y)
    report.paragraph("Volumes describe the simplified CAD solids. Mass is calculated only when a component has "
                     "an explicit material density; no material or mass is assigned to these display models.", MARGIN, y, size=9, colour=MUTED)
    report.end()

    y = report.start("Sources and modelling notes", "Traceable inputs, assumptions and saved revision")
    for source in cfg.get("sources", []):
        y = report.paragraph(f"[{source['id']}] {source['title']}", MARGIN, y, size=10)
        if source.get("locator"):
            y = report.paragraph(source["locator"], MARGIN, y, size=9, colour=MUTED)
    y = report.paragraph("Modelling assumptions", MARGIN, y - 6, size=12, colour=BLUE)
    for note in cfg.get("assumptions", []):
        y = report.paragraph("- " + note, MARGIN, y, size=9)
    y = report.paragraph("Document traceability", MARGIN, y - 6, size=12, colour=BLUE)
    for key, value in fingerprints.items():
        y = report.paragraph(f"{key}: {value[:24]}...", MARGIN, y, size=8, colour=MUTED)
    report.paragraph("Full hashes, geometry checks and drawing-sheet sizes are recorded in the report's adjacent JSON file.",
                     MARGIN, y, size=9, colour=MUTED)
    report.end()
    report.pdf.save()


def assemble_pdf(body, drawings, output):
    with fitz.open(body) as document, fitz.open(drawings) as sheets:
        document.insert_pdf(sheets)
        document.set_toc([[1, "Model overview", 1], [1, "Engineering drawings", document.page_count - sheets.page_count + 1]])
        temporary = output.with_suffix(".partial.pdf")
        document.save(temporary, garbage=4, deflate=True)
    temporary.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--build", action="store_true", help="Regenerate the declared Python model before reporting")
    parser.add_argument("--reuse-renders", action="store_true", help="Reuse only renders matching the STEP and manifest hashes")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest = args.manifest.resolve()
    cfg = load_config(manifest, require_step=not args.build)
    source, step = (ROOT / cfg["model"][key] for key in ("source", "step"))
    if args.build:
        run([cad_exe(), "run", str(source)])
    module = load_model(source)
    from cad import step as cad_step
    from cad.build123d import leaves
    shape = cad_step.read(step)
    parts = leaves(shape)
    volume_of = exact_volumes(parts)
    if not parts or not shape.is_valid or any(volume_of(p) <= 0 for p in parts):
        raise ValueError("The saved STEP must contain valid, positive-volume components")
    fingerprints = {"STEP SHA256": digest(step), "SOURCE SHA256": digest(source), "MANIFEST SHA256": digest(manifest)}
    key = hashlib.sha256(json.dumps(fingerprints, sort_keys=True).encode()).hexdigest()[:16]
    work = ROOT / "tmp" / "reports" / source.stem / key
    work.mkdir(parents=True, exist_ok=True)
    renders = {item["id"]: picture_path(item, work) for item in cfg["renders"]}
    if not args.reuse_renders or not all(p.is_file() for p in renders.values()):
        renders = render_views(cfg, step, work)
    drawing_pdf, body_pdf = work / "drawings.pdf", work / "body.pdf"
    make_drawings(cfg, shape, parts, module, drawing_pdf)
    output = args.output.resolve() if args.output else ROOT / "models" / source.stem / "reports" / (source.stem + "_engineering_report.pdf")
    if output.suffix.lower() != ".pdf":
        raise ValueError("Report output must have a .pdf extension")
    output.parent.mkdir(parents=True, exist_ok=True)
    write_report(cfg, shape, parts, module, renders, body_pdf, fingerprints, volume_of)
    assemble_pdf(body_pdf, drawing_pdf, output)
    with fitz.open(output) as document:
        metadata = {"schema_version": 1, "model": source.stem, "cad_version": package_metadata.version("cad"),
                    "hashes": fingerprints, "component_count": len(parts), "valid_geometry": True,
                    "volume_mm3": sum(volume_of(p) for p in parts), "page_count": document.page_count,
                    "pages_mm": [[round(p.rect.width * 25.4 / 72, 2), round(p.rect.height * 25.4 / 72, 2)] for p in document]}
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Report: {output} ({metadata['page_count']} pages)", flush=True)


if __name__ == "__main__":
    main()
