"""Studio pictures of the jet wing and its engine, using Blender 5.2. Light, floor and metal finish are those of tsirkon_debris/render/clean.py.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/jet_wing/render/photos.py -- NAME [NAME ...]
This writes renders/NAME.png under the model folder, for each name in SHOTS. With --draft it writes NAME_draft.png at half size with few samples.
"""
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

MODEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODEL.parent / "tsirkon_debris/render"))
from clean import polish, studio
from weathered import load

WING, ENGINE, CUTAWAY = "GLB/jet_wing.glb", "engine_jetcat_p400/GLB/jetcat_p400.glb", "engine_jetcat_p400/GLB/jetcat_p400_cutaway.glb"
SKINS = ("right_upper_skin", "left_upper_skin", "centre_upper_skin", "lettering_right_wing")
OVER = Matrix.Rotation(pi, 4, "X")                      # upside down: the wing rests on its tip plates, engines on top
FILL = {"engine_cutaway": 2.5, "wing_open": 1.5}         # light from the camera into the open views, W/m2
PAIR = ((-0.60, 0.28, -0.25), (-0.12, 0.72, 0.05))      # box round the right pair of engines, metres
# name: (file, turn, direction from the model to the camera, framed box in the model's own frame or None for all, parts left out, size in pixels)
SHOTS = {
    "wing_above": (WING, Matrix(), (-0.75, 0.62, 0.75), None, (), (1900, 1200)),
    "wing_below": (WING, OVER, (-0.95, -0.62, 0.62), None, (), (1900, 1200)),
    "wing_open": (WING, Matrix(), (-0.45, 0.55, 0.95), None, SKINS, (1900, 1300)),
    "engine_pair": (WING, OVER, (-1.0, -0.55, 0.50), PAIR, (), (1800, 1250)),
    "engine_front": (ENGINE, Matrix(), (-1.0, 0.75, 0.55), None, (), (1900, 1400)),
    "engine_rear": (ENGINE, Matrix(), (0.9, 0.85, 0.50), None, (), (1900, 1400)),
    "engine_cutaway": (CUTAWAY, Matrix.Rotation(pi / 4, 4, "X"), (-0.22, 0.75, 0.85), None, (), (2300, 1300)),
}


def open_scene(file, turn, left_out):
    """An empty scene with the model in the studio; its parts."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    model = load(MODEL / file)
    for root in model.roots:
        root.matrix_world = turn @ root.matrix_world
    for material in bpy.data.materials:
        if material.users and material.node_tree:
            polish(material)
    bpy.context.view_layer.update()
    parts = [obj for obj in model.nodes.values() if obj.type == "MESH"]
    hidden = [obj for obj in parts if obj.name.split("/")[-1] in left_out]
    if len(hidden) != len(left_out):
        raise SystemExit(f"found {len(hidden)} of the {len(left_out)} parts to leave out")
    for obj in hidden:
        obj.hide_render = True
    corners = [obj.matrix_world @ Vector(c) for obj in parts for c in obj.bound_box]
    low, high = (Vector([pick(p[i] for p in corners) for i in range(3)]) for pick in (min, max))
    stage = bpy.data.collections.new("Studio")
    scene.collection.children.link(stage)
    studio(scene, stage, (low + high) / 2, (high - low).length, low.z)
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.lens, camera.data.clip_start, camera.data.clip_end = 85, 0.01, 100
    stage.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.max_bounces = "CPU", 5
    scene.cycles.use_denoising, scene.render.compositor_device = True, "CPU"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    return corners


def shoot(name, corners, draft):
    _, turn, view, box, _, (width, height) = SHOTS[name]
    scene = bpy.context.scene
    camera = scene.camera
    camera.rotation_euler = Vector(view).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.resolution_percentage = 50 if draft else 100
    bpy.context.view_layer.update()
    if name in FILL:
        fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "SUN"))
        fill.data.energy, fill.data.angle = FILL[name], 0.6
        fill.rotation_euler = camera.rotation_euler
        scene.collection.objects.link(fill)
    if box:
        corners = [turn @ Vector((x, y, z)) for x in (box[0][0], box[1][0]) for y in (box[0][1], box[1][1]) for z in (box[0][2], box[1][2])]
    place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in corners for c in p])
    camera.location = place + (place - sum(corners, Vector()) / len(corners)) * 0.06          # a margin round the parts
    scene.view_settings.exposure = 0.35
    scene.cycles.samples = 8 if draft else 16           # denoised: 32 look the same at twice the time
    scene.render.filepath = str(MODEL / "renders" / (name + ("_draft" if draft else "") + ".png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if not a.startswith("--")]
    if not names or set(names) - set(SHOTS):
        sys.exit("give one or more of: " + ", ".join(SHOTS))
    for name in names:
        file, turn, _, _, left_out, _ = SHOTS[name]
        shoot(name, open_scene(file, turn, left_out), "--draft" in args)
