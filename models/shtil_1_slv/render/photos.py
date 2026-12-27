"""Studio pictures of the Shtil-1 model, using Blender 5.2. The light, floor and metal finish are those of tsirkon_debris/render/clean.py.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/shtil_1_slv/render/photos.py -- NAME [NAME ...]
This writes renders/NAME.png under the model folder, for each name in SHOTS. With --draft it writes NAME_draft.png at half size with few samples. Pictures
are drawn on the processor, as a picture of the whole vehicle may not fit in a 2 GB graphics card's memory; each file is loaded once for all its pictures.
"""
from math import cos, pi, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

MODEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODEL.parent / "tsirkon_debris/render"))
from clean import polish, studio
from weathered import load

VEHICLE, LOADED, CUTAWAY = "GLB/shtil_1_slv.glb", "GLB/shtil_1_slv_loaded.glb", "GLB/shtil_1_slv_cutaway.glb"
PAYLOAD = "upper_composite/payload/GLB/payload.glb"
TURNS = {                                               # how a file is turned before it is drawn; the others lie as modelled
    LOADED: Matrix.Rotation(pi / 2, 4, "Y"),            # nose up; axis IV still faces the camera
    PAYLOAD: Matrix.Rotation(radians(-75), 4, "Z") @ Matrix.Rotation(-pi / 2, 4, "Y") @ Matrix.Rotation(radians(-4.5), 4, "Z"),   # capsule upright
}
COVER = ("capsule_skin", "capsule_nose", "capsule_tip", "seam_ring", "inner_frames", "lettering", "vent_plugs")
COVER_BESIDE = Vector((0.62, 0.62, -0.014))             # the capsule's cover lifted off and set down behind, on the same floor, metres
BRIGHTER = {"standing": 0.6, "satellites": 0.5}         # exposure in stops, where the lamps stand further off or the parts are grey
# name: (file, direction from the vehicle to the camera, framed stations x0..x1 and radius in metres or None for all, size in pixels)
SHOTS = {
    "vehicle": (VEHICLE, (-0.62, -1.0, 0.36), (0.0, 14.8, 1.0), (2400, 1100)),
    "nose": (VEHICLE, (-0.75, -1.0, 0.34), (0.0, 5.6, 0.95), (2100, 1300)),
    "tail": (VEHICLE, (0.95, -1.0, 0.34), (11.6, 14.8, 0.95), (1920, 1300)),
    "standing": (LOADED, (0.40, -1.0, 0.10), (0.0, 15.3, 1.0), (1200, 2200)),
    "cutaway": (CUTAWAY, (-0.40, -1.0, 0.78), (0.0, 14.8, 1.0), (2400, 1100)),
    "cutaway_upper": (CUTAWAY, (-0.35, -1.0, 0.80), (0.0, 5.4, 0.95), (2100, 1300)),
    "cutaway_middle": (CUTAWAY, (-0.35, -1.0, 0.80), (4.9, 9.4, 0.95), (2100, 1300)),
    "cutaway_aft": (CUTAWAY, (0.45, -1.0, 0.75), (10.6, 14.8, 0.95), (2100, 1300)),
    "fuel_tank": (CUTAWAY, (0.16, -1.0, 0.92), (10.8, 13.25, 0.95), (2100, 1500)),           # the stretch known from a recovered piece
    "stencils": (VEHICLE, (0.10, 1.0, 0.22), (10.7, 13.2, 0.95), (2100, 1300)),
    "satellites": (PAYLOAD, (-0.25, -1.0, 0.42), None, (1700, 1500)),
}


def open_capsule(parts):
    """Leave only the satellite capsule of the payload, its cover beside the satellites."""
    kept = []
    for obj in parts:
        path = obj.name.split("/")
        if path[0] == "telemetry_container" or "release_gear" in path:
            obj.hide_render = True
            continue
        if path[-1] in COVER:
            obj.matrix_world = Matrix.Translation(COVER_BESIDE) @ obj.matrix_world
        kept.append(obj)
    assert sum(obj.name.split("/")[-1] in COVER for obj in kept) == len(COVER), "the capsule's parts have other names now"
    return kept


def backdrop(stage, center, size, floor, view):
    """A floor that curves up into a wall behind the standing vehicle, square to the camera, in place of the flat floor."""
    away = -Vector((view[0], view[1], 0)).normalized()
    side = Vector((-away.y, away.x, 0))
    bend = [(1.2 + 0.6 * sin(a * pi / 48), 0.6 - 0.6 * cos(a * pi / 48)) for a in range(25)]
    profile = [(-6.0, 0.0), *bend, (1.8, 5.0)]          # distance behind the vehicle and height, in vehicle lengths
    points = [Vector((center.x, center.y, floor - size * 0.0001)) + size * (away * d + side * w + Vector((0, 0, h))) for d, h in profile for w in (-6, 6)]
    mesh = bpy.data.meshes.new("Curved backdrop")
    mesh.from_pydata(points, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(profile) - 1)])
    mesh.shade_smooth()
    flat = stage.objects["Backdrop"]
    mesh.materials.append(flat.active_material)
    flat.hide_render = True
    stage.objects.link(bpy.data.objects.new("Curved backdrop", mesh))


def open_file(file):
    """An empty scene with the file's model in the studio; the corners of its parts' boxes."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    model = load(MODEL / file)
    for root in model.roots:
        root.matrix_world = TURNS.get(file, Matrix()) @ root.matrix_world
    for material in bpy.data.materials:
        if material.users and material.node_tree:
            polish(material)
    bpy.context.view_layer.update()
    parts = [obj for obj in model.nodes.values() if obj.type == "MESH"]
    if file == PAYLOAD:
        parts = open_capsule(parts)
        bpy.context.view_layer.update()
    corners = [obj.matrix_world @ Vector(c) for obj in parts for c in obj.bound_box]
    low, high = (Vector([pick(p[i] for p in corners) for i in range(3)]) for pick in (min, max))
    stage = bpy.data.collections.new("Studio")
    scene.collection.children.link(stage)
    center, size = (low + high) / 2, (high - low).length
    studio(scene, stage, center, size, low.z)
    if file == LOADED:
        backdrop(stage, center, size, low.z, SHOTS["standing"][1])
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.lens, camera.data.clip_start, camera.data.clip_end = 85, 0.01, 500
    stage.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.max_bounces = "CPU", 5
    scene.cycles.use_denoising, scene.render.compositor_device = True, "CPU"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    return corners


def shoot(name, corners, draft):
    file, view, frame, (width, height) = SHOTS[name]
    scene = bpy.context.scene
    camera = scene.camera
    camera.rotation_euler = Vector(view).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.resolution_percentage = 50 if draft else 100
    bpy.context.view_layer.update()
    if frame:
        x0, x1, r = frame
        corners = [TURNS.get(file, Matrix()) @ Vector((x, r * cos(a * pi / 12), r * sin(a * pi / 12))) for x in (x0, x1) for a in range(24)]
    place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in corners for c in p])
    camera.location = place + (place - sum(corners, Vector()) / len(corners)) * 0.06          # a margin round the parts
    scene.view_settings.exposure = BRIGHTER.get(name, 0)
    scene.cycles.samples = 8 if draft else 16           # denoised: 32 look the same at twice the time
    scene.render.filepath = str(MODEL / "renders" / (name + ("_draft" if draft else "") + ".png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if not a.startswith("--")]
    if not names or set(names) - set(SHOTS):
        sys.exit("give one or more of: " + ", ".join(SHOTS))
    for file in dict.fromkeys(SHOTS[n][0] for n in names):
        corners = open_file(file)
        for name in (n for n in names if SHOTS[n][0] == file):
            shoot(name, corners, "--draft" in args)
