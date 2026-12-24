"""Render the complete missile as new, using Blender 5.2. The light, floor and metal finish are those of tsirkon_debris/render/clean.py.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/tsirkon_complete/render/complete.py
This writes Blender/complete.blend and Blender/complete.png under the model folder: the missile with its launch cap standing
beside the nose. After --,
    --nose      is a close view of the nose, the band and the cap: nose.png
    --capped    is the front section with the cap in place: capped.png
    --flat      is a flat side view with no perspective, 10 mm to a pixel, for laying beside Luftlage's fig. 3: flat.png and flat_capped.png
    --draft     renders at half size with few samples, and saves no .blend: *_draft.png
"""
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

MODEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODEL.parent / "tsirkon_debris/render"))
from clean import polish, studio
from weathered import cycles, load, save

VIEWS = {"complete": Vector((-0.62, -1.0, 0.36)), "nose": Vector((-0.80, -1.0, 0.40)), "capped": Vector((-0.75, -1.0, 0.42))}
CAP_BESIDE = {"complete": Vector((2.0, -1.65, 0.0)), "nose": Vector((0.95, -1.45, 0.0))}   # the cap set down in front, metres


def wind(material):
    """Fine glass-fibre winding on the casing: threads running round it, and slight changes of tone from ring to ring."""
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    where, apart, combine, stretch = (tree.nodes.new("ShaderNode" + k) for k in ("NewGeometry", "SeparateXYZ", "CombineXYZ", "VectorMath"))
    threads, rings, tone, bump = (tree.nodes.new("ShaderNode" + k) for k in ("TexNoise", "TexNoise", "MixRGB", "Bump"))
    link = tree.links.new
    link(where.outputs["Position"], stretch.inputs[0])
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (420, 6, 6)          # per metre: threads about 2 mm wide, drawn out round the casing
    link(stretch.outputs[0], threads.inputs["Vector"])
    threads.inputs["Scale"].default_value, threads.inputs["Detail"].default_value = 1, 4
    link(where.outputs["Position"], apart.inputs[0])
    link(apart.outputs["X"], combine.inputs["X"])          # one tone all the way round
    link(combine.outputs[0], rings.inputs["Vector"])
    rings.inputs["Scale"].default_value, rings.inputs["Detail"].default_value = 28, 3
    base = shader.inputs["Base Color"].default_value[:]
    tone.inputs[1].default_value = [c * 0.78 for c in base[:3]] + [1]
    tone.inputs[2].default_value = [min(c * 1.22, 1) for c in base[:3]] + [1]
    link(rings.outputs["Fac"], tone.inputs[0])
    link(tone.outputs[0], shader.inputs["Base Color"])
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.35, 0.0006
    link(threads.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])
    shader.inputs["Roughness"].default_value = 0.52


def meshes(model):
    return [obj for obj in model.nodes.values() if obj.type == "MESH"]


def render(name, draft):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    flat = name.startswith("flat")
    whole = name in ("complete", "flat", "flat_capped")
    models = [load(MODEL / "GLB" / ("tsirkon_complete.glb" if whole else "tsirkon_front_section.glb"))]
    if name != "flat":
        cap = load(MODEL / "GLB/tsirkon_launch_cap.glb")
        models.append(cap)
        if name in ("complete", "nose"):
            for root in cap.roots:
                root.matrix_world = Matrix.Translation(CAP_BESIDE[name]) @ root.matrix_world
    casing = {slot.material for m in models for obj in meshes(m) if obj.name.split("/")[-1] == "casing" for slot in obj.material_slots}
    assert casing, "no part named casing"
    for material in bpy.data.materials:
        if material.users and material.node_tree:
            wind(material) if material in casing else polish(material)
    bpy.context.view_layer.update()
    points = [obj.matrix_world @ v.co for m in models for obj in meshes(m) for v in obj.data.vertices]
    low, high = (Vector([pick(p[i] for p in points) for i in range(3)]) for pick in (min, max))
    if name in ("complete", "nose"):                          # the cap lies on the same floor as the missile
        bottom = min((obj.matrix_world @ v.co).z for obj in meshes(models[1]) for v in obj.data.vertices)
        for root in models[1].roots:
            root.matrix_world = Matrix.Translation((0, 0, low.z - bottom)) @ root.matrix_world
        bpy.context.view_layer.update()
    center, size = (low + high) / 2, (high - low).length
    stage = bpy.data.collections.new("Studio")
    scene.collection.children.link(stage)
    studio(scene, stage, center, size, low.z)

    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    stage.objects.link(camera)
    scene.camera = camera
    camera.data.clip_start, camera.data.clip_end = 0.01, 300
    if flat:
        scene.render.resolution_x, scene.render.resolution_y = 1100, 160
        camera.data.type, camera.data.ortho_scale = "ORTHO", 11.0      # 10 mm to a pixel
        camera.rotation_euler = Vector((0, -1, 0)).to_track_quat("Z", "Y").to_euler()
        camera.location = (0, -20, 0)
        scene.render.resolution_percentage = 200
    else:
        scene.render.resolution_x, scene.render.resolution_y = (2400, 1100) if name == "complete" else (1920, 1200)
        camera.rotation_euler = VIEWS[name].to_track_quat("Z", "Y").to_euler()
        camera.data.lens = 85
        bpy.context.view_layer.update()
        aim = points if name == "complete" else [p for p in points if p.x < -1.9]
        middle = sum(aim, Vector()) / len(aim)
        place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in aim for c in p])
        camera.location = place + (place - middle) * 0.05               # a margin round the parts
        scene.render.resolution_percentage = 50 if draft else 100
    cycles(scene, 8 if draft or flat else 32)
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    out = MODEL / "Blender"
    out.mkdir(exist_ok=True)
    if name == "complete" and not draft:
        save(scene, out / "complete.blend", center, size)
    scene.render.filepath = str(out / (name + ("_draft" if draft else "") + ".png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    wanted = ["flat", "flat_capped"] if "--flat" in args else ["nose"] if "--nose" in args else ["capped"] if "--capped" in args else ["complete"]
    for each in wanted:
        render(each, "--draft" in args)
