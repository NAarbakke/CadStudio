"""Import CadStudio STEP exports into SolidCraft designs, with the models' finishes.

    .venv\\Scripts\\python integrations\\solidcraft\\solidcraft_import.py MODEL [MODEL ...] [--preview] [--force]

MODEL is a folder name in models/ or a path to a .step file. Runs solidcraft-cli headless (the app need
not be open) and saves models/<MODEL>/SolidCraft/<MODEL>.sc: sub-assemblies become nested components and
each body keeps its part label. SolidCraft reads no finishes from STEP, so colour, metalness and roughness
come from the GLB of the same build. The design is then exported back to
STEP and each part's volume and centroid compared with the original (skip with --no-verify). Set
SOLIDCRAFT_CLI if solidcraft-cli is not on PATH or in its default place.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "models"
# Centroid offset allowed, as a share of the part's size. OCC's adaptive integration, the reference here, is
# itself 0.1 % off on large revolved parts (SS-27 nose fairing: 3 mm in 4.2 m).
CENTROID_TOLERANCE = 0.002
# Integration tolerance for the original STEP when a part seems to differ: at 1e-5 the turbofan spinner, symmetric
# about its axis, still comes out 3.9 mm off it, at 1e-8 0.3 mm.
FINE = 1e-8


def solidcraft_executable():
    explicit = os.environ.get("SOLIDCRAFT_CLI")
    if explicit:
        return explicit
    found = shutil.which("solidcraft-cli")
    if found or sys.platform != "win32":
        return found or "solidcraft-cli"
    return str(Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "SolidCraft/solidcraft-cli.exe")


def paths(model, out=None):
    """(STEP, GLB or None, design to write) for a model name or a STEP path. Makes no directories."""
    source = Path(model)
    if source.suffix.lower() not in (".step", ".stp"):
        if source.name != model or source.suffix or model in ("", ".."):
            raise ValueError(f"Expected a model name or .step path, got {model!r}")
        source = MODELS / model / "STEP" / f"{model}.step"
    if not source.is_file():
        raise ValueError(f"No export at {source}. Build the model with cad run first.")
    source = source.resolve()
    folder = source.parent
    glb = folder / f"{source.stem}.glb"
    if folder.name.lower() == "step":
        folder = folder.parent
        glb = folder / "GLB" / f"{source.stem}.glb"
    dest = (out or folder / "SolidCraft").resolve() / f"{source.stem}.sc"
    return source, glb if glb.is_file() else None, dest


def jobs(args):
    """Check the whole batch before starting SolidCraft, including duplicate output names."""
    result, seen = [], set()
    for name in args.models:
        source, glb, dest = paths(name, args.out)
        if dest in seen:
            raise ValueError(f"Two inputs would write {dest}")
        seen.add(dest)
        for path in [dest] + ([dest.with_suffix(".png")] if args.preview else []):
            if path.exists() and not args.force:
                raise ValueError(f"{path} exists. Choose another --out or use --force to replace it.")
        result.append((source, glb, dest))
    return result


def key(name):
    """A part label as the GLB and SolidCraft both spell it: no copy number, plain characters."""
    return re.sub(r"\W", "_", re.sub(r" \(\d+\)$", "", name))


def srgb(linear):
    channels = (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in linear)
    return "#" + "".join(f"{round(255 * min(max(c, 0), 1)):02x}" for c in channels)


def looks(glb):
    """{part key: appearance.assign look} from a GLB. A label used with several materials is left out."""
    with open(glb, "rb") as file:
        magic, _, _, length, kind = struct.unpack("<4s3I4s", file.read(20))
        if magic != b"glTF" or kind != b"JSON":
            raise ValueError(f"{glb} is not a binary glTF file")
        doc = json.loads(file.read(length))
    found = {}
    for node in doc["nodes"]:
        if "mesh" in node:
            used = {p.get("material") for p in doc["meshes"][node["mesh"]]["primitives"]}
            found.setdefault(key(node["name"].rsplit("/", 1)[-1]), set()).update(used)
    result = {}
    for part, used in found.items():
        if len(used) != 1 or None in used:
            continue
        material = doc["materials"][used.pop()]
        pbr = material.get("pbrMetallicRoughness", {})
        *rgb, alpha = pbr.get("baseColorFactor", (1, 1, 1, 1))
        look = {"name": material.get("name", "Imported finish"), "color": srgb(rgb)}
        if material.get("alphaMode") == "BLEND" and alpha < 1:
            look["opacity"] = alpha  # SolidCraft takes metalness and roughness on opaque looks only
        else:
            look["pbr"] = {"metallic": pbr.get("metallicFactor", 1),
                           "roughness": max(pbr.get("roughnessFactor", 1), 0.045),
                           "dielectric_ior": 1.5}  # what glTF assumes
        result[part] = look
    return result


def assignments(bodies, finishes):
    """(appearance.assign steps, one per look; bodies that have none)."""
    grouped, bare = {}, []
    for body in bodies:
        look = finishes.get(key(body))
        if look is None:
            bare.append(body)
        else:
            grouped.setdefault(json.dumps(look, sort_keys=True), []).append(body)
    return [{"command": "appearance.assign", "params": {"bodies": names, **json.loads(look)}}
            for look, names in grouped.items()], bare


def cli(*args):
    """Run solidcraft-cli; its messages pass through and a failure stops the import."""
    command = [solidcraft_executable(), *map(str, args)]
    try:
        run = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    except FileNotFoundError:
        raise SystemExit(f"SolidCraft not found at {command[0]}. Set SOLIDCRAFT_CLI to solidcraft-cli's path.")
    if run.returncode:
        raise SystemExit(f"solidcraft-cli {args[0]} failed (exit {run.returncode})")


def script(path, steps):
    path.write_text(json.dumps(steps), encoding="utf-8")
    return path


def import_step(source, glb, dest):
    """Write the design and return its number of bodies. `dest` is replaced only once everything worked."""
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        design, report = temp / "import.sc", temp / "import.json"
        # names: product is the part label; the default can pick the sub-assembly's name instead
        insert = [{"command": "file.insert_step", "params": {"path": str(source), "names": "product"}}]
        cli("run", script(temp / "insert.json", insert), "--save", design, "--results", "--json-out", report)
        result = json.loads(report.read_text(encoding="utf-8"))[0]
        for warning in result["warnings"]:
            print(f"  SolidCraft: {warning}")
        bodies = result["created_bodies"]
        steps, bare = assignments(bodies, looks(glb) if glb else {})
        if steps:
            finished = temp / "finished.sc"
            cli("run", script(temp / "finishes.json", steps), "--in", design, "--save", finished, "--quiet")
            design = finished
        if not glb:
            print("  no GLB beside this STEP: imported without finishes")
        elif bare:
            print(f"  no finish found for {len(bare)} bodies: {', '.join(bare[:8])}{' ...' if len(bare) > 8 else ''}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(design, dest)
    return len(bodies)


def step_parts(path):
    """{part key: [placed shapes]} of a STEP file."""
    import build123d as bd  # its reader keeps the labels and is several times faster here than cad's
    parts = {}

    def walk(shape, parent):
        if shape.children:
            for child in shape.children:
                walk(child, parent * shape.location)
        else:
            parts.setdefault(key(shape.label), []).append(shape.wrapped.Moved(parent.wrapped))
    walk(bd.import_step(path), bd.Location())
    return parts


def measure(shapes, eps):
    """(volume, centroid, size) of the shapes together, by adaptive integration to `eps`."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    total, box = GProp_GProps(), Bnd_Box()
    for shape in shapes:
        own = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape, own, eps, False)
        total.Add(own)
        BRepBndLib.Add_s(shape, box, False)
    centre = total.CentreOfMass()
    return total.Mass(), (centre.X(), centre.Y(), centre.Z()), box.SquareExtent() ** 0.5


def difference(source, design, tolerance):
    """What differs between two measure() results of one part, or None."""
    (v_source, c_source, size), (v_design, c_design, _) = source, design
    if not math.isclose(v_source, v_design, rel_tol=tolerance):
        return f"volume {v_design:.1f} mm3, STEP {v_source:.1f} mm3"
    off = math.dist(c_source, c_design)
    return f"centroid {off:.3f} mm away from the STEP's" if off > max(CENTROID_TOLERANCE * size, 0.1) else None


def compare_parts(source, design, tolerance):
    """{part key: what differs} between two step_parts() results.

    SolidCraft writes some surfaces as splines, on which a fine integration takes minutes. Most parts agree
    at a coarse one, so only those that do not are measured again more finely before they count as different.
    """
    problems = {name: "missing in SolidCraft" for name in source if name not in design}
    problems |= {name: "not in the STEP" for name in design if name not in source}
    for name in source.keys() & design.keys():
        for eps, eps_design in ((1e-3, 1e-3), (1e-4, 1e-4), (1e-5, 1e-5), (FINE, 1e-5)):
            found = difference(measure(source[name], eps), measure(design[name], eps_design), tolerance)
            if not found:
                break
        else:
            problems[name] = found
    return problems


def own_difference(shapes, bodies, tolerance):
    """As difference(), against the bodies of one part as SolidCraft itself measures them."""
    if not bodies:
        return "missing in SolidCraft"
    if any(b["volume_mm3"] is None for b in bodies):
        return "open in SolidCraft, so it has no volume"
    volume = sum(b["volume_mm3"] for b in bodies)
    if len(shapes) > 1:  # a repeated part is one body with several occurrences, so only volume compares
        each = [measure([shape], FINE)[0] for shape in shapes]
        distinct = [v for i, v in enumerate(each) if not any(math.isclose(v, o, rel_tol=1e-6) for o in each[:i])]
        expected = min(sum(each), sum(distinct), key=lambda v: abs(v - volume))
        return None if math.isclose(volume, expected, rel_tol=tolerance) else \
            f"volume {volume:.1f} mm3, STEP {expected:.1f} mm3"
    centre = [sum(b["volume_mm3"] * b["center_of_mass"][i] for b in bodies) / volume for i in range(3)] if volume else (0, 0, 0)
    return difference(measure(shapes, FINE), (volume, centre, None), tolerance)


def verify(source, dest):
    """Export the saved design back to STEP and compare it part by part with the one that was imported.

    SolidCraft 0.27.1 exports some correctly imported solids wrongly, so a part that differs is checked again
    against SolidCraft's own measurement (solidcraft-cli eval; slow, 40 s on Raptor 3 where the export takes 5 s).
    """
    sys.path.insert(0, str(ROOT / "integrations"))
    from compare import TOLERANCE
    with tempfile.TemporaryDirectory() as temp:
        back = Path(temp) / "back.step"
        cli("run", "--in", dest, "--out", back, "--quiet")
        parts = step_parts(source)
        problems = compare_parts(parts, step_parts(back), TOLERANCE)
        exported = []
        if problems:
            report = Path(temp) / "measured.json"
            cli("eval", dest, "--json-out", report)
            bodies = json.loads(report.read_text(encoding="utf-8"))["bodies"]
            exported = [name for name in problems if name in parts and not own_difference(
                parts[name], [b for b in bodies if key(b["name"]) == name], TOLERANCE)]
    for name, problem in sorted(problems.items()):
        if name in exported:
            print(f"  note: {name} is right in the design, but SolidCraft exports it to STEP wrongly ({problem})")
        else:
            print(f"  DIFFERS {name}: {problem}")
    if len(exported) == len(problems):
        print(f"  verified: {len(parts)} parts match the STEP")
        return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("models", nargs="+", help="model names or STEP paths")
    parser.add_argument("--out", type=Path, help="override each model's SolidCraft/ folder")
    parser.add_argument("--preview", action="store_true", help="also save a PNG of the design")
    parser.add_argument("--no-verify", action="store_true", help="skip the comparison with the STEP")
    parser.add_argument("--force", action="store_true", help="allow replacing generated files")
    args = parser.parse_args()
    try:
        batch = jobs(args)
    except ValueError as error:
        parser.error(str(error))
    good = True
    for source, glb, dest in batch:
        print(f"{source.name}", flush=True)
        count = import_step(source, glb, dest)
        print(f"  design: {dest} ({count} bodies)", flush=True)
        if args.preview:
            cli("snapshot", dest, "--out", dest.with_suffix(".png"), "--width", 1600, "--height", 1000,
                "--no-grid", "--no-axes")
            print(f"  preview: {dest.with_suffix('.png')}", flush=True)
        if not args.no_verify:
            good &= verify(source, dest)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
