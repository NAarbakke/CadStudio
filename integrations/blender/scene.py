"""Background Blender worker for blender_build.py. All coordinates after import are metres."""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


# Original CadStudio assemblies use SolidWorks' Y-up convention. The newer
# metres.py exports already use Z up, as does a regular text-to-cad file.
Y_UP = {
    "ge_e3_turbofan", "lyulka_nuclear_turbojet", "naca_lewis_16in_ramjet",
    "nasa_lewis_small_turbojet", "rocketdyne_f1", "spacex_raptor_1",
    "spacex_raptor_2", "spacex_raptor_3", "oreshnik", "ss_27", "tsirkon",
}


def placed_model(source, up):
    from cad.blender import load

    model = load(source)
    if up == "auto":
        up = "Y" if source.stem in Y_UP else "Z"
    stand = bpy.data.objects.new("CAD orientation", None)
    bpy.context.scene.collection.objects.link(stand)
    stand["source"] = source.name
    stand["cad_up"] = up
    if up == "Y":
        stand.rotation_euler.x = math.pi / 2
    for root in model.roots:
        root.parent = stand
    bpy.context.view_layer.update()
    meshes = [obj for obj in model.nodes.values() if obj.type == "MESH"]
    if not meshes:
        raise ValueError(f"No meshes in {source}")
    corners = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
    low, high = model.bounds()
    center, size = (low + high) / 2, (high - low).length
    if not math.isfinite(size) or size <= 0:
        raise ValueError(f"Invalid model bounds in {source}")
    stand.empty_display_size = size * 0.06
    print(f"{source.name} | {up} up | {len(meshes)} meshes | {len(bpy.data.materials)} materials", flush=True)
    return center, size, low.z, corners


def studio_camera(scene, studio, center, size, corners, view):
    direction = {"studio": (-0.92, -1, 0.54), "quarter": (-1, -0.32, 0.16),
                 "side": (0, -1, 0), "front": (-1, 0, 0)}[view]
    rotation = (-Vector(direction)).to_track_quat("-Z", "Y")
    # Bound the assembly in the image plane. A sphere fit wastes most of the
    # frame on long, narrow subjects, particularly when viewed end on.
    local = [rotation.inverted() @ (point - center) for point in corners]
    left, right = min(v.x for v in local), max(v.x for v in local)
    bottom, top = min(v.y for v in local), max(v.y for v in local)
    width, height = right - left, top - bottom
    if height > 1.35 * width:
        resolution = (1080, 1920)
    elif height > 0.85 * width:
        resolution = (1440, 1440)
    else:
        resolution = (1920, 1080)
    scene.render.resolution_x, scene.render.resolution_y = resolution
    data = bpy.data.cameras.new(view.title())
    data.type = "ORTHO"
    data.sensor_fit = "HORIZONTAL"
    data.ortho_scale = max(width, height * resolution[0] / resolution[1]) * 1.12
    data.clip_start, data.clip_end = size * 0.001, size * 20
    camera = bpy.data.objects.new(data.name, data)
    studio.objects.link(camera)
    camera.rotation_euler = rotation.to_euler()
    camera.location = center + rotation @ Vector(((left + right) / 2, (bottom + top) / 2, size * 3))
    return camera


def light_stage(scene, studio, center, size, floor):
    scene.world = bpy.data.worlds.new("Soft daylight")
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.68, 0.77, 0.95, 1)
    background.inputs["Strength"].default_value = 0.32

    def panel(name, offset, watts, width, height, color):
        light = bpy.data.lights.new(name, "AREA")
        light.shape = "RECTANGLE"
        light.size, light.size_y = size * width, size * height
        light.energy, light.color = watts * size ** 2, color
        obj = bpy.data.objects.new(name, light)
        studio.objects.link(obj)
        obj.location = center + size * Vector(offset)
        obj.rotation_euler = (center - obj.location).to_track_quat("-Z", "Y").to_euler()

    panel("Overhead strip", (0.05, -0.65, 1.05), 9, 1.65, 0.36, (1, 0.94, 0.83))
    panel("Softbox", (-1.05, -0.42, 0.3), 5, 0.9, 0.85, (0.83, 0.9, 1))
    panel("Edge strip", (0.45, 0.82, 0.6), 11, 1.4, 0.22, (0.68, 0.82, 1))
    if scene.render.resolution_y > scene.render.resolution_x:
        panel("Vertical strip", (-0.62, 0.15, 0.05), 6, 0.16, 1.5, (0.92, 0.96, 1))

    bpy.ops.mesh.primitive_plane_add(size=30 * size, location=(center.x, center.y, floor - size * 0.0001))
    plane = bpy.context.object
    plane.name = "Backdrop"
    for collection in list(plane.users_collection):
        collection.objects.unlink(plane)
    studio.objects.link(plane)
    plane.hide_set(True)  # Keep the viewport clear while retaining the shadow in the render.
    material = bpy.data.materials.new("Slate")
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.025, 0.036, 0.055, 1)
    shader.inputs["Roughness"].default_value = 0.78
    plane.data.materials.append(material)


def build(source, dest, view, up, mode, finish="clean"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    center, size, floor, corners = placed_model(source, up)
    if finish == "weathered":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import weathering
        total = weathering.apply(bpy.data.objects["CAD orientation"], size)
        print(f"Applied procedural wear to {total} finishes", flush=True)
    studio = bpy.data.collections.new("Studio")
    scene.collection.children.link(studio)
    scene.render.resolution_percentage = 100
    scene.camera = studio_camera(scene, studio, center, size, corners, view)
    light_stage(scene, studio, center, size, floor)
    scene.render.engine = "CYCLES"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.compositor_device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//" + dest.stem + ".png"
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

    dest.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)
    if mode != "save":
        if mode == "draft":
            scene.render.resolution_percentage = 50
            scene.cycles.samples = 8
        scene.render.filepath = str(dest.with_suffix(".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    packages, source, dest, view, up, mode, finish = sys.argv[sys.argv.index("--") + 1:]
    sys.path.append(packages)
    build(Path(source), Path(dest), view, up, mode, finish)
