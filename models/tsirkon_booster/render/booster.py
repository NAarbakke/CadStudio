"""Render the launch booster as new, using Blender 5.2. The light, floor and metal finish are those of tsirkon_debris/render/clean.py.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/tsirkon_booster/render/booster.py
This writes Blender/booster.blend and Blender/booster.png under the model folder. After --,
    --joined    puts the missile's rear section (models/tsirkon_debris/GLB/tsirkon_rear_section.glb) on the front: joined.png
    --luftlage  is the joined pair through the camera solved for Luftlage's fig. 1, to lay over that picture: luftlage_view.png
    --draft     renders at half size with few samples, and saves no .blend: *_draft.png
"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

MODEL = Path(__file__).resolve().parents[1]
REAR = MODEL.parent / "tsirkon_debris"
sys.path.insert(0, str(REAR / "render"))
from clean import polish, studio
from weathered import cycles, load, save

JOINT = 0.942                                    # x of the joint in the rear section's own frame, metres
VIEWS = {"booster": Vector((0.95, -1.0, 0.42)), "joined": Vector((0.62, -1.0, 0.36))}   # from the part towards the camera
# camera of Luftlage's fig. 1 (1719 x 979 px): x right, y down, z forward = TURN (p - (1240, 0, 0)) + SHIFT, in mm, for p = (aft,
# across, outward) from the raceway at 45 degrees; the focal length is in pixels (solved from edges, 1.6 px rms)
TURN, SHIFT, FOCAL = (2.4616, -0.3986, 0.6633), (2568.2, -465.9, 33513.2), 6992.3


def luftlage_camera(camera):
    vector = Vector(TURN)
    turn = Matrix.Rotation(vector.length, 3, vector.normalized())
    h = math.sqrt(0.5)
    frame = Matrix(((1, 0, 0), (0, h, -h), (0, h, h)))          # columns: aft, across, outward at 45 degrees
    place = frame @ (Vector((1240, 0, 0)) - turn.transposed() @ Vector(SHIFT)) / 1000
    right, down, ahead = (frame @ turn.row[i] for i in range(3))
    camera.matrix_world = Matrix.Translation(place) @ Matrix((right, -down, -ahead)).transposed().to_4x4()
    camera.data.sensor_width, camera.data.lens = 36, FOCAL / 1719 * 36


def render(name, draft):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    models = [load(MODEL / "GLB/tsirkon_booster.glb")]
    if name != "booster":
        models.append(load(REAR / "GLB/tsirkon_rear_section.glb"))
        for root in models[1].roots:
            root.matrix_world = Matrix.Translation((-JOINT, 0, 0)) @ root.matrix_world
    for material in bpy.data.materials:
        if material.users and material.node_tree:
            polish(material)
    bpy.context.view_layer.update()
    points = [obj.matrix_world @ v.co for m in models for obj in m.nodes.values() if obj.type == "MESH" for v in obj.data.vertices]
    low, high = (Vector([pick(p[i] for p in points) for i in range(3)]) for pick in (min, max))
    center, size = (low + high) / 2, (high - low).length
    stage = bpy.data.collections.new("Studio")
    scene.collection.children.link(stage)
    studio(scene, stage, center, size, low.z)

    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    stage.objects.link(camera)
    scene.camera = camera
    camera.data.clip_start, camera.data.clip_end = 0.01, 200
    if name == "luftlage_view":
        scene.render.resolution_x, scene.render.resolution_y = 1719, 979
        luftlage_camera(camera)
    else:
        scene.render.resolution_x, scene.render.resolution_y = 1920, 1200
        camera.rotation_euler = VIEWS[name].to_track_quat("Z", "Y").to_euler()
        camera.data.lens = 70
        bpy.context.view_layer.update()
        place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in points for c in p])
        camera.location = place + (place - center) * 0.06       # a margin round the part
    cycles(scene, 8 if draft else 32)
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_percentage = 50 if draft else 100
    scene.render.image_settings.file_format = "PNG"
    out = MODEL / "Blender"
    out.mkdir(exist_ok=True)
    if not draft and name != "luftlage_view":
        save(scene, out / (name + ".blend"), center, size)
    scene.render.filepath = str(out / (name + ("_draft" if draft else "") + ".png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    render("joined" if "--joined" in args else "luftlage_view" if "--luftlage" in args else "booster", "--draft" in args)
