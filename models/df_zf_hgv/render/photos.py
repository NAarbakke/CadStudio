"""Studio pictures of the DF-ZF's outside, using Blender 5.2. The light, floor and metal finish are those of tsirkon_debris/render/clean.py.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/df_zf_hgv/render/photos.py -- NAME [NAME ...]
This writes renders/NAME.png under the model folder, for each name in SHOTS. With --draft it writes NAME_draft.png at half size with few samples.
Pictures are drawn on the processor. All names in one call have to show the same model, and `underside` needs a call of its own.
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

LIVE, PARADE = "df_zf_hgv", "df_zf_hgv_parade"
# name: (model, direction from the vehicle to the camera, framed box in metres: stations, half width, height, size in pixels); +Y is starboard, +Z up
SHOTS = {
    "vehicle": (LIVE, (-0.70, 1.0, 0.42), ((0.0, 4.55), 0.72, (-0.42, 0.50)), (2400, 1200)),
    "front": (LIVE, (-1.0, 0.36, 0.20), ((0.0, 4.55), 0.60, (-0.50, 0.52)), (2000, 1400)),
    "tail": (LIVE, (0.62, 1.0, 0.50), ((3.1, 4.55), 0.66, (-0.48, 0.52)), (2100, 1400)),
    "underside": (LIVE, (-0.70, 1.0, 0.55), ((0.0, 4.55), 0.76, (-0.50, 0.50)), (2400, 1200)),        # turned over on its back
    "parade": (PARADE, (-0.70, 1.0, 0.42), ((0.0, 5.39), 0.72, (-0.45, 0.50)), (2400, 1200)),
}


def open_model(name, over=False):
    """The model in the studio, with a camera; `over` turns it on its back."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    model = load(MODEL / f"GLB/{name}.glb")
    for material in bpy.data.materials:
        if material.users and material.node_tree:
            polish(material)
    if over:
        for obj in [o for o in scene.objects if o.parent is None]:
            obj.matrix_world = Matrix.Rotation(pi, 4, "X") @ obj.matrix_world
    bpy.context.view_layer.update()
    corners = [obj.matrix_world @ Vector(c) for obj in model.nodes.values() if obj.type == "MESH" for c in obj.bound_box]
    low, high = (Vector([pick(p[i] for p in corners) for i in range(3)]) for pick in (min, max))
    stage = bpy.data.collections.new("Studio")
    scene.collection.children.link(stage)
    studio(scene, stage, (low + high) / 2, (high - low).length, low.z)
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.lens, camera.data.clip_start, camera.data.clip_end = 85, 0.05, 1000
    stage.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.max_bounces = "CPU", 5
    scene.cycles.use_denoising, scene.render.compositor_device = True, "CPU"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"


def shoot(name, draft):
    _, view, ((x0, x1), half, heights), (width, height) = SHOTS[name]
    scene = bpy.context.scene
    camera = scene.camera
    camera.rotation_euler = Vector(view).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.resolution_percentage = 50 if draft else 100
    bpy.context.view_layer.update()
    frame = [Vector((x, y, z)) for x in (x0, x1) for y in ((-half, half) if x > 2 else (-0.05, 0.05)) for z in heights]
    place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in frame for c in p])
    camera.location = place + (place - sum(frame, Vector()) / len(frame)) * 0.06          # a margin round the vehicle
    scene.cycles.samples = 8 if draft else 16           # denoised: 32 look the same at twice the time
    scene.render.filepath = str(MODEL / "renders" / (name + ("_draft" if draft else "") + ".png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if not a.startswith("--")]
    if not names or set(names) - set(SHOTS) or len({(SHOTS[n][0], n == "underside") for n in names}) > 1:
        sys.exit("give one or more of these, all of one model and underside by itself: " + ", ".join(f"{n} ({s[0]})" for n, s in SHOTS.items()))
    open_model(SHOTS[names[0]][0], names == ["underside"])
    for name in names:
        shoot(name, "--draft" in args)
