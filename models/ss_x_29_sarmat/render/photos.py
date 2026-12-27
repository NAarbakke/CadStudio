"""Studio pictures of the Sarmat's outside, using Blender 5.2. The light, floor and metal finish are those of tsirkon_debris/render/clean.py.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/ss_x_29_sarmat/render/photos.py -- NAME [NAME ...]
This writes renders/NAME.png under the model folder, for each name in SHOTS. With --draft it writes NAME_draft.png at half size with few samples.
Pictures are drawn on the processor.
"""
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

MODEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODEL.parent / "tsirkon_debris/render"))
from clean import polish, studio
from weathered import load

# name: (direction from the missile to the camera, framed stations x0..x1 and radius in metres, size in pixels); -Y is camera A's side of the launch film
SHOTS = {
    "missile": ((-0.62, -1.0, 0.36), (0.0, 35.3, 1.6), (2400, 1100)),
    "nose": ((-0.80, -1.0, 0.36), (0.0, 11.0, 1.55), (2100, 1300)),
    "ports_side": ((-0.45, 1.0, 0.42), (0.0, 24.5, 1.6), (2400, 1100)),
    "raceway": ((-0.50, -0.80, 0.95), (4.6, 15.2, 1.55), (2100, 1300)),
}


def open_model():
    """The model in the studio, with a camera."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    model = load(MODEL / "GLB/ss_x_29_sarmat.glb")
    for material in bpy.data.materials:
        if material.users and material.node_tree:
            polish(material)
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
    view, (x0, x1, r), (width, height) = SHOTS[name]
    scene = bpy.context.scene
    camera = scene.camera
    camera.rotation_euler = Vector(view).to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.resolution_percentage = 50 if draft else 100
    bpy.context.view_layer.update()
    frame = [Vector((x, r * cos(a * pi / 12), r * sin(a * pi / 12))) for x in (x0, x1) for a in range(24)]
    place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in frame for c in p])
    camera.location = place + (place - sum(frame, Vector()) / len(frame)) * 0.06          # a margin round the missile
    scene.cycles.samples = 8 if draft else 16           # denoised: 32 look the same at twice the time
    scene.render.filepath = str(MODEL / "renders" / (name + ("_draft" if draft else "") + ".png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in args if not a.startswith("--")]
    if not names or set(names) - set(SHOTS):
        sys.exit("give one or more of: " + ", ".join(SHOTS))
    open_model()
    for name in names:
        shoot(name, "--draft" in args)
