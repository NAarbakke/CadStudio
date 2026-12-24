"""Render the wreck's GLB with procedural wear using Blender 5.2. render/clean.py shows the part as new.

From the project root, run
    blender --background --factory-startup --python-exit-code 1 --python models/tsirkon_debris/render/weathered.py
This writes Blender/weathered.blend and Blender/weathered.png under the model folder.
Append -- --draft to write only Blender/weathered_draft.png at half resolution.
The camera is the one solved from profile/pravda_debris.jpg, so the picture can be laid over the photograph.
The saved scene needs no external textures.
"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

MODEL = Path(__file__).resolve().parents[1]
ROOT = MODEL.parents[1]
sys.path.insert(0, str(ROOT / "integrations/blender"))
sys.path.append(str(ROOT / ".venv/Lib/site-packages"))
sys.path.extend(str(path) for path in (ROOT / ".venv/lib").glob("python*/site-packages"))
from cad.blender import load
from scene import light_stage


# camera of the photograph in the model's frame (metres; right, up and back are its axes), 690 x 526 px
PHOTO = {"at": (1.2446, -1.0711, 0.4551), "right": (0.84257, 0.52853, -0.10362), "up": (-0.129, 0.38483, 0.91393),
         "back": (0.52292, -0.75668, 0.39242), "lens": 39.2}
# up from the ground: assumed, so that the section's aft end and the loose fin both touch it; the camera looks down 33°
GROUND = Vector((-0.157, -0.35, 0.923)).normalized()


def weather(material, stand):
    """Layer broad rub marks and fine grain across the model in its own coordinates."""
    tree = material.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    colour = shader.inputs["Base Color"]
    base = tuple(colour.default_value[:3])
    dark = max(base) < 0.17
    black = max(base) < 0.03

    def node(kind, x, y, label):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = (shader.location.x + x, shader.location.y + y)
        n.label = label
        return n

    link = tree.links.new
    coords = node("TexCoord", -2090, 0, "Model coordinates")
    coords.object = stand
    position = coords.outputs["Object"]

    def noise(name, vector, scale, detail, x, y):
        n = node("TexNoise", x, y, name)
        link(vector, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.68
        return n.outputs["Fac"]

    def stretch(vector, factors, x, y):
        n = node("VectorMath", x, y, "Draw out grain")
        n.operation = "MULTIPLY"
        n.inputs[1].default_value = factors
        link(vector, n.inputs[0])
        return n.outputs[0]

    def remap(name, source, bounds, values, x, y):
        n = node("MapRange", x, y, name)
        link(source, n.inputs["Value"])
        for key, value in zip(("From Min", "From Max", "To Min", "To Max"), (*bounds, *values)):
            n.inputs[key].default_value = value
        return n.outputs[0]

    soot = noise("Oxide blooms", position, 4, 5, -1260, 460)
    grit = noise("Scoured patches", position, 143, 3, -1260, 40)
    grain = noise("Fine grain", stretch(position, (0.26, 6, 6), -1510, -410),
                  95, 2, -1260, -410)
    # Two scales on the same slant give the scuffs feathered, broken edges.
    slant = node("VectorRotate", -1610, 870, "Scuff direction")
    slant.rotation_type = "Y_AXIS"
    slant.inputs["Angle"].default_value = math.radians(-19 if dark else 32)
    link(position, slant.inputs["Vector"])
    axis = stretch(slant.outputs[0], (0.075, 1, 1), -1400, 870)
    rub = noise("Broad rubs", axis, 20, 4, -1160, 890)
    lines = noise("Hairline scratches", axis, 380, 2, -1160, 1310)

    def layers(a, b, weight, x, y):
        n = node("MixRGB", x, y, "Wear")
        n.inputs[0].default_value = weight
        link(a, n.inputs[1])
        link(b, n.inputs[2])
        return n.outputs[0]

    wear = layers(soot, grit, 0.24, -960, 370)
    worn = layers(wear, grain, 0.19, -730, 370)
    ramp = node("ValToRGB", -390, 280, "Soot to exposed metal")
    link(worn, ramp.inputs[0])
    stops = ramp.color_ramp.elements
    stops[0].position = 0.32
    stops[0].color = (0.006, 0.005, 0.005, 1) if dark else (0.071, 0.064, 0.058, 1)
    stops[1].position = 0.68
    stops[1].color = (0.22, 0.215, 0.20, 1) if dark else (0.79, 0.77, 0.72, 1)
    if black:
        stops[1].color = (0.037, 0.034, 0.032, 1)
    elif dark:
        mean = sum(base) / 3
        base = tuple(0.62 * mean + 0.38 * v for v in base)
    for pos, gain in ((0.44, 0.64 if dark else 0.68), (0.50, 0.96), (0.57, 1.27 if dark else 1.18)):
        stops.new(pos).color = (*[v * gain for v in base], 1)

    scratches = layers(rub, lines, 0.44, -910, 940)
    if black:
        intensity, metalness, limits = 0.025, 0.12, (0.96, 0.70)
    elif dark:
        intensity, metalness, limits = 0.26, 0.30, (0.85, 0.45)
    else:
        intensity, metalness, limits = 0.44, 0.68, (0.58, 0.21)
    mask = remap("Broken scuffs", scratches, (0.535, 0.68), (0, intensity), -670, 940)
    # Isolated long hairlines cut across the softer bands at a second angle.
    cross = node("VectorRotate", -1840, 1450, "Cross grain")
    cross.rotation_type = "Y_AXIS"
    cross.inputs["Angle"].default_value = math.radians(28 if dark else -22)
    link(position, cross.inputs["Vector"])
    fine_axis = stretch(cross.outputs[0], (0.018, 1, 1), -1570, 1450)
    score = noise("Scratches", fine_axis, 256, 1, -1160, 1730)
    flecks = remap("Narrow highlights", score, (0.69, 0.79), (0, intensity), -910, 1730)
    combined = node("Math", -660, 1370, "Scuffs and scratches")
    combined.operation = "MAXIMUM"
    link(mask, combined.inputs[0])
    link(flecks, combined.inputs[1])
    exposed = node("MixRGB", -370, 720, "Silver streaks")
    link(combined.outputs[0], exposed.inputs[0])
    link(ramp.outputs[0], exposed.inputs[1])
    exposed.inputs[2].default_value = (0.76, 0.75, 0.72, 1)
    last = exposed.outputs[0]

    def tint(source, amount, rgb, x):
        n = node("MixRGB", x, 1040, "Stain")
        link(amount, n.inputs[0])
        link(source, n.inputs[1])
        n.inputs[2].default_value = (*rgb, 1)
        return n.outputs[0]

    if dark and not black:       # chalky ash left on the scorched parts
        ash = noise("Ash", position, 7, 12, -1260, 2100)
        last = tint(last, remap("Ash patches", ash, (0.55, 0.67), (0, 0.42), -910, 2100), (0.50, 0.51, 0.49), -200)
    elif base[0] - base[2] > 0.08:   # heat tint wandering over the strip plates: brown, then blue-grey
        for scale, bounds, rgb, x in ((6, (0.50, 0.68), (0.20, 0.115, 0.06), -200), (8.5, (0.55, 0.70), (0.17, 0.18, 0.20), -30)):
            heat = noise("Heat tint", position, scale, 6, -1260, 2100 + 40 * scale)
            last = tint(last, remap("Tint patches", heat, bounds, (0, 0.62), -910, 2100 + 40 * scale), rgb, x)
    link(last, colour)
    shader.inputs["Metallic"].default_value = metalness
    variation = layers(wear, rub, 0.46, -640, -80)
    roughness = remap("Patchy reflections", variation, (0.38, 0.62), limits, -370, -70)
    link(roughness, shader.inputs["Roughness"])
    undulation = noise("Uneven reflections", position, 9, 2, -1260, -875)
    broad = node("Bump", -700, -860, "Worn metal")
    broad.inputs["Strength"].default_value = 0.6 if dark else 0.34
    broad.inputs["Distance"].default_value = 0.024
    link(undulation, broad.inputs["Height"])
    bump = node("Bump", -360, -460, "Pitted surface")
    link(broad.outputs["Normal"], bump.inputs["Normal"])
    bump.inputs["Strength"].default_value = 0.42 if dark else 0.22
    bump.inputs["Distance"].default_value = 0.00085 if dark else 0.00036
    relief = layers(grit, grain, 0.34, -950, -430)
    link(layers(relief, scratches, 0.4, -620, -430), bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])


def earth(plane):
    """Dry trampled soil under the wreck."""
    tree = plane.active_material.node_tree
    shader = tree.nodes["Principled BSDF"]
    coords = tree.nodes.new("ShaderNodeTexCoord")
    coarse, fine = tree.nodes.new("ShaderNodeTexNoise"), tree.nodes.new("ShaderNodeTexNoise")
    for n, scale in ((coarse, 9), (fine, 70)):
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, 8
        n.inputs["Roughness"].default_value = 0.7
        tree.links.new(coords.outputs["Object"], n.inputs["Vector"])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.72
    ramp.color_ramp.elements[0].color = (0.035, 0.028, 0.018, 1)
    ramp.color_ramp.elements[1].color = (0.23, 0.19, 0.13, 1)
    tree.links.new(coarse.outputs["Fac"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.95
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.02
    tree.links.new(fine.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs[0], shader.inputs["Normal"])


def cycles(scene, samples):
    """Cycles on the first GPU backend this machine has, else on the CPU."""
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            break
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.compositor_device = "CPU"


def save(scene, path, center, size):
    """Save the scene, opening on its camera; its own render goes beside it."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = None
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                space.region_3d.view_location = center
                space.region_3d.view_distance = size
                space.region_3d.view_perspective = "CAMERA"
    scene.render.filepath = "//" + path.stem + ".png"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=False)


def render(draft):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    model = load(MODEL / "GLB/tsirkon_debris.glb")
    studio = bpy.data.collections.new("Studio")
    scene.collection.children.link(studio)
    center, size = model.center, model.size.length
    stand = bpy.data.objects.new("Resting angle", None)
    scene.collection.objects.link(stand)
    for root in model.roots:
        root.parent = stand
    for mat in bpy.data.materials:
        if mat.users and mat.node_tree:
            weather(mat, stand)
    bpy.context.view_layer.update()
    # stand everything on level ground: turn the model and the photograph's camera together
    level = GROUND.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
    stand.matrix_world = level
    bpy.context.view_layer.update()
    center = level @ center
    floor = min((obj.matrix_world @ v.co).z for name, obj in model.nodes.items()
                if obj.type == "MESH" and not obj.name.startswith("fin_") for v in obj.data.vertices)
    light_stage(scene, studio, center, size, floor)
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = (0.90, 0.94, 1.0, 1)
    sky.inputs["Strength"].default_value = 0.55
    earth(studio.objects["Backdrop"])
    studio.objects["Overhead strip"].data.size_y *= 2.4
    studio.objects["Overhead strip"].data.energy *= 1.3
    studio.objects["Edge strip"].data.color = (0.90, 0.95, 1)
    studio.objects["Softbox"].data.energy *= 1.5
    camera = bpy.data.objects.new("Photo angle", bpy.data.cameras.new("Photo angle"))
    studio.objects.link(camera)
    axes = Matrix((PHOTO["right"], PHOTO["up"], PHOTO["back"])).transposed()
    camera.matrix_world = level @ Matrix.Translation(PHOTO["at"]) @ axes.to_4x4()
    camera.data.lens, camera.data.sensor_width, camera.data.clip_start = PHOTO["lens"], 36, 0.01
    scene.camera = camera
    cycles(scene, 8 if draft else 32)
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1464
    scene.render.resolution_percentage = 50 if draft else 100
    scene.render.image_settings.file_format = "PNG"
    out = MODEL / "Blender"
    out.mkdir(exist_ok=True)
    name = "weathered_draft" if draft else "weathered"
    scene.render.filepath = str(out / (name + ".png"))
    if not draft:
        save(scene, out / "weathered.blend", center, size)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render("--draft" in sys.argv)
