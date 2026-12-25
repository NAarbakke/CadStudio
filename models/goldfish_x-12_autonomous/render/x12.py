"""Render the X-12 Autonomous, using Blender 5.2. The light, floor and metal finish are those of tsirkon_debris/render/clean.py.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/goldfish_x-12_autonomous/render/x12.py
This writes goldfish_x-12_autonomous.blend and .png in Blender/ under the model folder. After --,
    --draft     renders at half size with few samples, and saves no .blend: *_draft.png
"""
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np

MODEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODEL.parent / "tsirkon_debris/render"))
from clean import studio
from weathered import cycles, save

VIEW = Vector((-0.80, -1.0, 0.50))      # from the boat towards the camera, the bow pointing to -X


def boat(path):
    """The boat out of its Blender file, with its own materials, leaving its lights and cameras behind."""
    with bpy.data.libraries.load(str(path), link=False) as (there, here):
        here.collections = [name for name in there.collections if not name.endswith("Studio")]
    for collection in here.collections:
        bpy.context.scene.collection.children.link(collection)
    for root in {obj.parent for obj in bpy.context.scene.objects if obj.parent}:
        if root.name not in bpy.context.scene.objects:
            bpy.context.scene.collection.objects.link(root)


def outline():
    """Every vertex of the boat as it renders, modifiers and curves included, in metres."""
    graph = bpy.context.evaluated_depsgraph_get()
    found = []
    for obj in bpy.context.scene.objects:
        if obj.type in ("MESH", "CURVE") and not obj.hide_render:
            solid = obj.evaluated_get(graph)
            mesh = solid.to_mesh()
            local = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
            mesh.vertices.foreach_get("co", local)
            turn = np.array(solid.matrix_world)
            found.append(local.reshape(-1, 3) @ turn[:3, :3].T + turn[:3, 3])
            solid.to_mesh_clear()
    return np.concatenate(found)


def render(draft):
    picture = MODEL / "Blender" / MODEL.name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    boat(MODEL / "blend" / f"{MODEL.name}.blend")
    bpy.context.view_layer.update()
    points = outline()
    low, high = Vector(points.min(axis=0)), Vector(points.max(axis=0))
    print("metres:", [round(v, 3) for v in high - low], "|", len(points), "vertices", flush=True)
    center, size = (low + high) / 2, (high - low).length
    stage = bpy.data.collections.new("Studio")
    scene.collection.children.link(stage)
    studio(scene, stage, center, size, low.z)

    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    stage.objects.link(camera)
    scene.camera = camera
    camera.data.clip_start, camera.data.clip_end = 0.1, 500
    camera.data.lens = 85
    camera.rotation_euler = VIEW.to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 2400, 1350
    bpy.context.view_layer.update()
    place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), points.ravel().tolist())
    camera.location = place + (place - center) * 0.07       # a margin round the boat
    cycles(scene, 8 if draft else 32)
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_percentage = 50 if draft else 100
    scene.render.image_settings.file_format = "PNG"
    picture.parent.mkdir(exist_ok=True)
    if not draft:
        save(scene, picture.with_suffix(".blend"), center, size)
    scene.render.filepath = f"{picture}{'_draft' if draft else ''}.png"
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render("--draft" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False)
