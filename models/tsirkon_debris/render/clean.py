"""Render the rear section as new, with its four fins deployed, using Blender 5.2: polished steel, no wear.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/tsirkon_debris/render/clean.py
This writes Blender/clean.blend and Blender/clean.png under the model folder. The view is from the side of the
photograph's camera, further back. After --, --draft writes only Blender/clean_draft.png at half resolution, and
--side writes only Blender/clean_side.png, a flat view with no perspective for reading sizes off.
"""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from weathered import MODEL, cycles, load, light_stage, save

VIEW = Vector((0.80, -1.0, 0.44))      # from the part towards the camera


def polish(material):
    """Satin-polished steel with a fine grain along the part, as on the bare plates in the photograph.

    The CAD finishes are only part metallic, for the viewer's sake; here the metal reflects as metal does."""
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    if shader.inputs["Metallic"].default_value < 0.3:
        return                                          # paint and the dark bore
    shader.inputs["Metallic"].default_value = 1
    rough = shader.inputs["Roughness"].default_value
    where, stretch, grain = (tree.nodes.new("ShaderNode" + k) for k in ("NewGeometry", "VectorMath", "TexNoise"))
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (6, 900, 900)     # per metre: scratches about 1 mm wide, drawn out along x
    grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value = 1, 3
    part, spread, bump = (tree.nodes.new("ShaderNode" + k) for k in ("ObjectInfo", "MapRange", "Bump"))
    spread.inputs["To Min"].default_value, spread.inputs["To Max"].default_value = rough * 0.85, rough * 1.25
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.12, 0.0002
    link = tree.links.new
    link(where.outputs["Position"], stretch.inputs[0])
    link(stretch.outputs[0], grain.inputs["Vector"])
    link(part.outputs["Random"], spread.inputs["Value"])          # no two plates polished quite alike
    link(spread.outputs[0], shader.inputs["Roughness"])
    link(grain.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])


def studio(scene, stage, center, size, floor):
    """The shared light stage on a mid-grey floor. Polished metal shows its surroundings, so the sky is banded: dark at
    the horizon, a bright belt above it, a dimmer one, then bright overhead."""
    light_stage(scene, stage, center, size, floor)
    tree = scene.world.node_tree
    sky = tree.nodes["Background"]
    sky.inputs["Strength"].default_value = 0.8
    where, axes, ramp = (tree.nodes.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0.02, (0.06, 0.065, 0.08, 1)
    stops[1].position, stops[1].color = 0.95, (1.0, 1.0, 1.0, 1)
    for height, grey in ((0.24, 0.14), (0.44, 0.95), (0.66, 0.30)):
        stops.new(height).color = (grey * 0.95, grey * 0.98, grey * 1.04, 1)
    tree.links.new(where.outputs["Generated"], axes.inputs[0])
    tree.links.new(axes.outputs["Z"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], sky.inputs["Color"])
    ground = stage.objects["Backdrop"].active_material.node_tree.nodes["Principled BSDF"]
    ground.inputs["Base Color"].default_value = (0.135, 0.142, 0.152, 1)
    ground.inputs["Roughness"].default_value = 0.6
    stage.objects["Overhead strip"].data.size_y *= 2.2
    stage.objects["Overhead strip"].data.color = (1, 0.97, 0.92)
    stage.objects["Softbox"].data.energy *= 1.3


def render(draft, side):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    model = load(MODEL / "GLB/tsirkon_rear_section.glb")
    for material in bpy.data.materials:
        if material.users and material.node_tree:
            polish(material)
    bpy.context.view_layer.update()
    low, high = model.bounds()
    center, size = (low + high) / 2, (high - low).length
    stage = bpy.data.collections.new("Studio")
    scene.collection.children.link(stage)
    studio(scene, stage, center, size, low.z)          # it stands on the tips of the two lower fins

    camera = bpy.data.objects.new("Side" if side else "Three-quarter", bpy.data.cameras.new("Camera"))
    stage.objects.link(camera)
    scene.camera = camera
    camera.data.clip_start, camera.data.clip_end = 0.01, 100
    view = Vector((0, -1, 0)) if side else VIEW
    camera.rotation_euler = view.to_track_quat("Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = (1400, 1700) if side else (1920, 1440)
    if side:
        camera.data.type, camera.data.ortho_scale = "ORTHO", 1.4
        camera.location = center + view * 3
    else:
        camera.data.lens = 70
        points = [obj.matrix_world @ v.co for obj in model.nodes.values() if obj.type == "MESH" for v in obj.data.vertices]
        bpy.context.view_layer.update()
        place, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in points for c in p])
        camera.location = place + (place - center) * 0.07       # a margin round the part
    cycles(scene, 8 if draft or side else 32)
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_percentage = 50 if draft else 100
    scene.render.image_settings.file_format = "PNG"
    out = MODEL / "Blender"
    out.mkdir(exist_ok=True)
    name = "clean_side" if side else "clean_draft" if draft else "clean"
    if name == "clean":
        save(scene, out / "clean.blend", center, size)
    scene.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render("--draft" in sys.argv, "--side" in sys.argv)
