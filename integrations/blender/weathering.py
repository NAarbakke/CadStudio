"""Editable, procedural surface finishes on the materials of a CadStudio display scene."""
import bpy


def finish_group(stand, span):
    """One shared texture space anchored to the assembly, independent of the part origins."""
    group = bpy.data.node_groups.new("CadStudio | Surface wear", "ShaderNodeTree")
    for name, kind in [("Paint", "Color"), ("Roughness", "Float"), ("Grain", "Float"),
                       ("Tint", "Color"), ("Wear", "Float")]:
        sock = group.interface.new_socket(name=name, in_out="INPUT", socket_type="NodeSocket" + kind)
        if kind == "Float":
            sock.min_value, sock.max_value = 0, 1
    for name, kind in [("Color", "Color"), ("Roughness", "Float"), ("Normal", "Vector")]:
        group.interface.new_socket(name=name, in_out="OUTPUT", socket_type="NodeSocket" + kind)

    def node(kind, name, x, y):
        n = group.nodes.new(kind)
        n.label, n.location = name, (x, y)
        return n

    def plug(dst, src):
        if isinstance(src, bpy.types.NodeSocket):
            group.links.new(src, dst)
        else:
            dst.default_value = src

    def math(op, a, b, name, x, y, clamp=False):
        n = node("ShaderNodeMath", name, x, y)
        n.operation, n.use_clamp = op, clamp
        plug(n.inputs[0], a)
        plug(n.inputs[1], b)
        return n.outputs[0]

    def noise(vector, scale, detail, label, x, y):
        n = node("ShaderNodeTexNoise", label, x, y)
        plug(n.inputs["Vector"], vector)
        n.inputs["Scale"].default_value = scale / span
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = .62
        return n.outputs["Fac"]

    inputs = node("NodeGroupInput", "Material", -630, 760).outputs
    outputs = node("NodeGroupOutput", "Surface", 1020, 220).inputs
    coords = node("ShaderNodeTexCoord", "Assembly coordinates", -1480, 270)
    coords.object = stand
    xyz = coords.outputs["Object"]
    stretch = node("ShaderNodeVectorMath", "Directional grain", -1250, -120)
    stretch.operation = "MULTIPLY"
    plug(stretch.inputs[0], xyz)
    stretch.inputs[1].default_value = (.16, 1, 1)
    patina = noise(xyz, 13, 5, "Uneven oxidation", -990, 750)
    grain = noise(stretch.outputs[0], 190, 2.5, "Brushed streaks", -990, 360)
    pores = noise(xyz, 510, 2, "Fine surface", -990, -40)
    dust = math("SUBTRACT", patina, .36, "Wear threshold", -620, 400, True)
    flakes = math("SUBTRACT", pores, .61, "Specks", -620, 170, True)
    mask = math("MULTIPLY", dust, 2.1, "Faded patches", -400, 400, True)
    mask = math("ADD", mask, flakes, "Mottling", -200, 400, True)
    mask = math("MULTIPLY", mask, inputs["Wear"], "Wear amount", 15, 400)
    tint = node("ShaderNodeMixRGB", "Base colour and patina", 545, 600)
    plug(tint.inputs[0], mask)
    plug(tint.inputs[1], inputs["Paint"])
    plug(tint.inputs[2], inputs["Tint"])
    plug(outputs["Color"], tint.outputs[0])

    grains = math("SUBTRACT", grain, .5, "Machining marks", -620, -70)
    rough = math("MULTIPLY", grains, .54, "Streak contrast", -395, -70)
    rough = math("MULTIPLY", rough, inputs["Wear"], "Surface variation", -185, -70)
    aged = math("MULTIPLY", mask, .26, "Dulling", 245, 220)
    contrast = math("ADD", rough, aged, "Scattered highlights", 450, 200)
    plug(outputs["Roughness"], math("ADD", inputs["Roughness"], contrast, "Final roughness", 700, 230, True))
    height = math("ADD", pores, grains, "Fine relief", 10, -100)
    depth = math("MULTIPLY", inputs["Grain"], inputs["Wear"], "Relief amount", 220, -300)
    bump = node("ShaderNodeBump", "Microscopic grain", 660, -110)
    bump.inputs["Distance"].default_value = span * .00013
    plug(bump.inputs["Height"], height)
    plug(bump.inputs["Strength"], depth)
    plug(outputs["Normal"], bump.outputs["Normal"])
    return group


def apply(stand, span):
    """Only touch plain CAD materials. Leave custom art direction and the studio intact."""
    materials = {s.material for obj in stand.children_recursive for s in obj.material_slots if s.material}
    group = finish_group(stand, span)
    count = 0
    for mat in sorted(materials, key=lambda m: m.name):
        tree = mat.node_tree
        shader = tree.nodes.get("Principled BSDF") if tree else None
        channels = ("Base Color", "Roughness", "Normal")
        if shader is None or any(shader.inputs[k].is_linked for k in channels):
            continue
        base = tuple(shader.inputs["Base Color"].default_value)
        metal = shader.inputs["Metallic"].default_value
        rough = shader.inputs["Roughness"].default_value
        if base[3] < .99 or shader.inputs["Transmission Weight"].default_value > 0:
            continue
        name = mat.name.lower()
        if "copper" in name:
            tint, strength, wear = (.11, .21, .14, 1), .24, .61
        elif "cast" in name:
            tint, strength, wear = (.19, .16, .12, 1), .58, .69
        elif metal > .30:
            tint = (.21, .12, .063, 1) if "hot" in name else (.15, .14, .125, 1)
            strength, wear = (.12, .42) if rough < .28 else (.24, .72)
        else:
            tint = tuple(.62 * c + b for c, b in zip(base, (.065, .055, .04))) + (1,)
            strength, wear = .22, .64
        finish = tree.nodes.new("ShaderNodeGroup")
        finish.node_tree = group
        finish.label = "CadStudio | Wear (0 = pristine)"
        finish.location = shader.location.x - 370, shader.location.y
        finish.width = 265
        for k, value in [("Paint", base), ("Tint", tint), ("Roughness", rough),
                         ("Grain", strength), ("Wear", wear)]:
            finish.inputs[k].default_value = value
        for k, out in zip(channels, ("Color", "Roughness", "Normal")):
            tree.links.new(finish.outputs[out], shader.inputs[k])
        count += 1
    if not count:
        bpy.data.node_groups.remove(group)
    return count
