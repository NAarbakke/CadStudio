r"""Check a saved STEP assembly: every part a valid solid, and no two parts intersect.

    .venv\Scripts\python tools\model_check.py models\rocketdyne_f1\STEP\rocketdyne_f1.step

Prints each failure and exits nonzero if there is one. Parts that only touch (a flange on a face,
a nut on a flange) pass. Copies of one part are measured once, and of the pairs a part makes with a row of copies only
--copies are tested, spread over the row. A pair fails when the common volume exceeds --tolerance mm3. The boolean
can report a false overlap against a part with hundreds of fused spline blades (the turbojet rotor), so a
hit is confirmed geometrically: it is cleared when no face of one part comes near a face of the other
(their bounding boxes stay apart) and neither part contains a vertex of the other, or when the overlap does not
show at two of three fuzzy values of the boolean. The result is
also written to tmp/check/<model>_check.json, which reports/model_fidelity.py reads.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import pathlib
import sys
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "integrations"))


def boxes_overlap(a, b, gap=1e-6):
    return all(getattr(a.min, k) < getattr(b.max, k) - gap and getattr(b.min, k) < getattr(a.max, k) - gap for k in "XYZ")


RAYS = [(0.267, 0.535, 0.802), (-0.631, 0.742, 0.226), (0.811, -0.324, 0.487), (-0.172, -0.413, 0.894), (0.557, 0.371, -0.743)]


def holds(shape, vertex):
    """Is the vertex inside the shape? Majority of the ray-crossing parities in five directions."""
    from OCP.gp import gp_Dir, gp_Lin, gp_Pnt
    from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
    caster, votes = IntCurvesFace_ShapeIntersector(), 0
    caster.Load(shape.wrapped, 1e-6)
    for direction in RAYS:
        caster.Perform(gp_Lin(gp_Pnt(vertex.X, vertex.Y, vertex.Z), gp_Dir(*direction)), 0.0, 1e9)
        votes += caster.NbPnt() % 2
    return votes > len(RAYS) / 2


def separate(a, b):
    """True when the two parts cannot share volume: no faces near each other and neither inside the other."""
    near = [f.bounding_box() for f in b.faces()]
    if any(boxes_overlap(box, other, gap=-0.01) for box in (f.bounding_box() for f in a.faces()) for other in near):
        return False
    return not any(holds(b, s.vertices()[0]) for s in a.solids()) and not any(holds(a, s.vertices()[0]) for s in b.solids())


def confirmed(a, b):
    """The common volume again, as the middle one of three fuzzy values. At a single value the kernel can take the whole
    of a part that only rests on another for shared; a real overlap shows at all three."""
    from compare import common_volume
    return sorted(common_volume(a, b, fuzz) for fuzz in (0.0, 1e-4, 1e-3))[1]


def geometry(leaf):
    """A key that copies of one shape share, wherever they stand."""
    from OCP.TopLoc import TopLoc_Location
    return hash(leaf.wrapped.Located(TopLoc_Location()))


def close_pairs(leaves, boxes):
    """Index pairs of the leaves whose bounding boxes overlap, found by a sweep along X."""
    order, active, found = sorted(range(len(leaves)), key=lambda i: boxes[i].min.X), [], []
    for i in order:
        active = [j for j in active if boxes[j].max.X > boxes[i].min.X + 1e-6]
        found += [(min(i, j), max(i, j)) for j in active if boxes_overlap(boxes[i], boxes[j])]
        active.append(i)
    return sorted(found)


def distinct(pairs, leaves, copies):
    """Leaves out pairs that repeat another one: two copies of the same shapes in the same position to each other. Of
    the pairs one shape makes with the copies in a row (a disk and its blades) it keeps `copies`, spread over the row."""
    kinds = {}
    for i, leaf in enumerate(leaves):
        kinds.setdefault(geometry(leaf), []).append(i)
    kind = {i: k for k, members in kinds.items() for i in members}
    groups = {}
    for i, j in pairs:
        t = (leaves[i].wrapped.Location().Transformation().Inverted() * leaves[j].wrapped.Location().Transformation())
        place = tuple(round(t.Value(r, c), 4) + 0.0 for r in (1, 2, 3) for c in (1, 2, 3, 4))
        groups.setdefault((kind[i], kind[j]), {}).setdefault(place, (i, j))
    kept = []
    for members in groups.values():
        members = sorted(members.values())
        step = max(len(members) / copies, 1)
        kept += [members[int(k * step)] for k in range(min(copies, len(members)))]
    return sorted(kept), [members[0] for members in kinds.values()]


def envelope(leaves, boxes):
    """Exact bounds [low, high] of the assembly. Only the parts whose loose box reaches past the exact bound found so far
    are measured: an exact box takes a good part of a second on a spline blade."""
    exact, low, high = {}, [], []
    for k in "XYZ":
        for side, sign, out in (("min", 1, low), ("max", -1, high)):
            reach = lambda box: sign * getattr(getattr(box, side), k)
            best = float("inf")
            for i in sorted(range(len(leaves)), key=lambda i: reach(boxes[i])):
                if reach(boxes[i]) >= best:
                    break
                exact[i] = exact.get(i) or leaves[i].bounding_box()
                best = min(best, reach(exact[i]))
            out.append(round(sign * best, 2))
    return [low, high]


SHAPES = {}                                                  # in a worker process: {part number: shape at the origin}


def receive(shapes):
    SHAPES.update(shapes)


def common(job):
    """Common volume of two placed parts, (number, location) each."""
    from compare import common_volume
    return common_volume(*(SimpleNamespace(wrapped=SHAPES[i].Located(place)) for i, place in job), fuzz=1e-4)


def common_volumes(leaves, owner, pairs, jobs):
    """The common volume of each pair, worked out by `jobs` processes."""
    from OCP.TopLoc import TopLoc_Location
    import build123d.persistence  # noqa: F401  (lets shapes and locations travel to the workers)
    shapes = {i: leaves[i].wrapped.Located(TopLoc_Location()) for i in {owner[i] for pair in pairs for i in pair}}
    work = [tuple((owner[i], leaves[i].wrapped.Location()) for i in pair) for pair in pairs]
    if jobs < 2 or len(pairs) < 2:
        receive(shapes)
        return [common(job) for job in work]
    with ProcessPoolExecutor(jobs, initializer=receive, initargs=(shapes,)) as pool:
        return list(pool.map(common, work, chunksize=4))


def check(step, tolerance=1.0, copies=6, jobs=1):
    """{"parts", "faces", "volume_l", "envelope_mm", "invalid", "pairs_tested", "intersecting", "cleared"} for a STEP file."""
    from cad import step as cad_step
    from cad.build123d import leaves as placed_leaves
    from compare import volume
    leaves = placed_leaves(cad_step.read(step))
    boxes = [c.bounding_box(optimal=False) for c in leaves]   # loose, which is enough to find neighbours
    near = close_pairs(leaves, boxes)
    pairs, shapes = distinct(near, leaves, copies)
    # each distinct shape is measured once; its copies share the result
    first = {geometry(leaves[i]): i for i in shapes}
    owner = [first[geometry(c)] for c in leaves]
    volumes = {i: volume(leaves[i]) for i in shapes}
    invalid = [leaves[i].label for i in shapes if not leaves[i].is_valid or volumes[i] <= 0]
    faces = {i: len(leaves[i].faces()) for i in shapes}
    shared = common_volumes(leaves, owner, pairs, jobs)
    found = [(leaves[i], leaves[j], round(v, 1)) for (i, j), v in zip(pairs, shared) if v > tolerance]
    cleared = [(a.label, b.label, v) for a, b, v in found if confirmed(a, b) <= tolerance or separate(a, b)]
    hits = [(a.label, b.label, v) for a, b, v in found if (a.label, b.label, v) not in cleared]
    return {
        "step": str(pathlib.Path(step).resolve().relative_to(ROOT).as_posix()), "parts": len(leaves), "distinct_parts": len(shapes),
        "faces": sum(faces[i] for i in owner), "volume_l": sum(volumes[i] for i in owner) / 1e6,
        "envelope_mm": envelope(leaves, boxes),
        "invalid": invalid, "pairs_near": len(near),
        "pairs_tested": len(pairs), "intersecting": hits, "cleared": cleared, "tolerance_mm3": tolerance,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", type=pathlib.Path)
    parser.add_argument("--tolerance", type=float, default=1.0, help="Common volume in mm3 above which a pair fails")
    parser.add_argument("--copies", type=int, default=6, help="Of the copies in a row, how many are tested against each other part")
    parser.add_argument("--jobs", type=int, default=1, help="Processes that share the pair tests (each takes about 1 GB on a large engine)")
    args = parser.parse_args()
    result = check(args.step, args.tolerance, args.copies, args.jobs)
    out = ROOT / "tmp" / "check" / f"{args.step.stem}_check.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    low, high = result["envelope_mm"]
    print(f"{result['parts']} parts, {result['faces']} faces, {result['volume_l']:.1f} L, "
          f"envelope {low} to {high} mm, {result['pairs_tested']} of {result['pairs_near']} neighbouring pairs tested"
          + (f" ({result['distinct_parts']} distinct shapes; repeated pairs left out)" if result["distinct_parts"] < result["parts"] else ""))
    for label in result["invalid"]:
        print(f"INVALID   {label}")
    for a, b, v in result["cleared"]:
        print(f"CLEARED   {a} / {b}: the boolean reported {v} mm3 once, but a second look found no overlap")
    for a, b, v in result["intersecting"]:
        print(f"INTERSECT {a} / {b}: {v} mm3")
    ok = not result["invalid"] and not result["intersecting"]
    print("ALL OK" if ok else "PROBLEMS FOUND")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
