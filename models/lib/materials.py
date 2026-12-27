"""Display finishes shared by the models: one palette, assigned per part.

These are visual finishes for the viewer's Render display and for GLB export (base colour, roughness,
metalness). Metalness is kept moderate: near 1 the default Render lighting turns large surfaces almost
black. They are not physical material assignments: no alloy, density or mass is implied
(documentation/model-specs.md). Colours are kept mid to light so shape stays readable with plain shading too.

`look(finish)` gives a finish as the native material build123d parts carry (cad 0.11): a bd_materials
`FinishedMaterial` whose physics is an empty `SolidMaterial` (no density, so no part gets a mass) and whose
appearance is a scalar PBR look, as cad itself upgrades a 0.7 document's appearance-only materials.
"""
from dataclasses import MISSING, fields

FINISHES = {
    "machined_steel": {"name": "Machined steel", "baseColor": "#C3C7CC", "roughness": 0.38, "metalness": 0.55},
    "cast_alloy": {"name": "Cast alloy", "baseColor": "#CACDD1", "roughness": 0.60, "metalness": 0.35},
    "dark_steel": {"name": "Dark oxide steel", "baseColor": "#5C6068", "roughness": 0.50, "metalness": 0.50},
    "fastener": {"name": "Plated fastener", "baseColor": "#DCDFE2", "roughness": 0.30, "metalness": 0.60},
    "polished_alloy": {"name": "Polished alloy skin", "baseColor": "#E2E5E8", "roughness": 0.20, "metalness": 0.60},
    "polished_steel": {"name": "Polished steel", "baseColor": "#D2D4D6", "roughness": 0.20, "metalness": 0.60},
    "copper": {"name": "Copper", "baseColor": "#C77B3B", "roughness": 0.35, "metalness": 0.60},
    "tube_bundle": {"name": "Brazed tube bundle", "baseColor": "#ABA398", "roughness": 0.46, "metalness": 0.50},
    "nozzle_alloy": {"name": "Nozzle sheet alloy", "baseColor": "#B9B5AF", "roughness": 0.36, "metalness": 0.60},
    "nozzle_oxide": {"name": "Oxidised nozzle alloy", "baseColor": "#8A9A84", "roughness": 0.50, "metalness": 0.40},
    "hot_alloy": {"name": "Hot-section alloy", "baseColor": "#9E968E", "roughness": 0.52, "metalness": 0.45},
    "brass": {"name": "Brass", "baseColor": "#C4A55C", "roughness": 0.36, "metalness": 0.60},
    "graphite": {"name": "Graphite", "baseColor": "#5F6269", "roughness": 0.70, "metalness": 0.10},
    "composite": {"name": "Wound composite", "baseColor": "#8E8A7E", "roughness": 0.60, "metalness": 0.05},
    "paint_grey": {"name": "Grey paint", "baseColor": "#CDD1D6", "roughness": 0.55, "metalness": 0.05},
    "paint_olive": {"name": "Olive paint", "baseColor": "#8C9A78", "roughness": 0.60, "metalness": 0.05},
    "radome": {"name": "Radome ceramic", "baseColor": "#E6E8EA", "roughness": 0.70, "metalness": 0.0},
    "ablative": {"name": "Ablative tip", "baseColor": "#C8603F", "roughness": 0.75, "metalness": 0.0},
    "propellant": {"name": "Propellant grain", "baseColor": "#BDA070", "roughness": 0.90, "metalness": 0.0},
    "inert": {"name": "Inert placeholder", "baseColor": "#A07474", "roughness": 0.75, "metalness": 0.0},
    "electronics": {"name": "Electronics housing", "baseColor": "#6F8A78", "roughness": 0.60, "metalness": 0.10},
    # boats (Goldfish X12): black parts kept charcoal so their shape stays readable
    "gelcoat_white": {"name": "White gelcoat", "baseColor": "#E8EBED", "roughness": 0.22, "metalness": 0.05},
    "hypalon_black": {"name": "Black Hypalon/Neoprene tube fabric", "baseColor": "#3C3F44", "roughness": 0.78, "metalness": 0.0},
    "grip_pad_grey": {"name": "Grey tube grip pad", "baseColor": "#6A6E74", "roughness": 0.92, "metalness": 0.0},
    "grip_foam_black": {"name": "Black grip-foam decking", "baseColor": "#47494D", "roughness": 0.92, "metalness": 0.0},
    "cowl_black": {"name": "Gloss black engine cowl", "baseColor": "#36393E", "roughness": 0.28, "metalness": 0.30},
    "satin_black": {"name": "Satin black paint", "baseColor": "#404349", "roughness": 0.55, "metalness": 0.20},
    "vinyl_black": {"name": "Black marine vinyl", "baseColor": "#414348", "roughness": 0.62, "metalness": 0.05},
    "smoked_glass": {"name": "Smoked toughened glass", "baseColor": "#5E7080", "roughness": 0.06, "metalness": 0.25},
    "display_glass": {"name": "Display glass", "baseColor": "#2F3741", "roughness": 0.08, "metalness": 0.30},
    "anodised_alu": {"name": "Natural anodised aluminium", "baseColor": "#C9CDD2", "roughness": 0.34, "metalness": 0.55},
    "lens_red": {"name": "Red navigation lens", "baseColor": "#C8423C", "roughness": 0.20, "metalness": 0.05},
    "lens_green": {"name": "Green navigation lens", "baseColor": "#3C9A55", "roughness": 0.20, "metalness": 0.05},
    "lens_white": {"name": "White lens", "baseColor": "#F2F2EC", "roughness": 0.20, "metalness": 0.05},
    # models ported from SystemsAnalysisTool (SS-27, Burevestnik, Goldfish X12, Razorbill)
    "launch_olive": {"name": "Launch olive paint", "baseColor": "#5B6648", "roughness": 0.55, "metalness": 0.10},
    "launch_olive_dark": {"name": "Darker olive paint", "baseColor": "#4C553C", "roughness": 0.60, "metalness": 0.10},
    "joint_ring": {"name": "Joint ring", "baseColor": "#A9A891", "roughness": 0.38, "metalness": 0.55},
    "interstage_bronze": {"name": "Interstage metal", "baseColor": "#9A8A5C", "roughness": 0.34, "metalness": 0.60},
    "airframe_red": {"name": "Red paint", "baseColor": "#9A2F2F", "roughness": 0.42, "metalness": 0.05},
    "gloss_red": {"name": "Gloss red paint", "baseColor": "#B81A16", "roughness": 0.26, "metalness": 0.05},
    "primer_pink": {"name": "Pink primer", "baseColor": "#D8A99C", "roughness": 0.65, "metalness": 0.0},
    "seam_red": {"name": "Seam", "baseColor": "#5A1A1A", "roughness": 0.60, "metalness": 0.05},
    "marking_pale": {"name": "Pale marking", "baseColor": "#D6D1C0", "roughness": 0.50, "metalness": 0.0},
    "booster_grey": {"name": "Booster grey", "baseColor": "#B7BCC0", "roughness": 0.38, "metalness": 0.35},
    "intake_shadow": {"name": "Intake shadow", "baseColor": "#1E2024", "roughness": 0.80, "metalness": 0.0},
    "teak": {"name": "Laid teak", "baseColor": "#C08A55", "roughness": 0.68, "metalness": 0.0},
    "deck_non_skid": {"name": "Non-skid deck coating", "baseColor": "#4E5451", "roughness": 0.95, "metalness": 0.0},
    "cowl_white": {"name": "Gloss white engine cowl", "baseColor": "#F4F5F6", "roughness": 0.25, "metalness": 0.05},
    "stripe_red": {"name": "Engine red", "baseColor": "#B3121F", "roughness": 0.30, "metalness": 0.05},
    "stripe_signal": {"name": "Signal red paint", "baseColor": "#D6432F", "roughness": 0.45, "metalness": 0.05},
    "stripe_graphite": {"name": "Engine graphite trim", "baseColor": "#585E65", "roughness": 0.45, "metalness": 0.20},
    "solar_cell": {"name": "Solar cells", "baseColor": "#24365C", "roughness": 0.10, "metalness": 0.20},
    "haze_grey": {"name": "Haze grey paint", "baseColor": "#8B9298", "roughness": 0.55, "metalness": 0.05},
    "canister_olive": {"name": "Canister composite", "baseColor": "#636B59", "roughness": 0.60, "metalness": 0.05},
    # Oreshnik, after the Luftlage drawing; the case is kept charcoal so its shape stays readable
    "case_black": {"name": "Black wound case", "baseColor": "#454340", "roughness": 0.52, "metalness": 0.08},
    "tile_black": {"name": "Black fairing tile", "baseColor": "#262524", "roughness": 0.62, "metalness": 0.05},
    "band_ivory": {"name": "Ivory paint", "baseColor": "#E2DEC6", "roughness": 0.50, "metalness": 0.05},
    "marking_white": {"name": "White marking", "baseColor": "#EFEFEA", "roughness": 0.55, "metalness": 0.0},
    "sensor_window": {"name": "Sensor window", "baseColor": "#1B2733", "roughness": 0.05, "metalness": 0.30},
    # F-16: the three greys are after FS 36118, 36270 and 36375
    "gunship_grey": {"name": "Gunship grey paint", "baseColor": "#666D74", "roughness": 0.58, "metalness": 0.05},
    "medium_grey": {"name": "Medium grey paint", "baseColor": "#8F969C", "roughness": 0.58, "metalness": 0.05},
    "ghost_grey": {"name": "Light ghost grey paint", "baseColor": "#AEB5BB", "roughness": 0.58, "metalness": 0.05},
    "radome_grey": {"name": "Radome grey", "baseColor": "#7F868C", "roughness": 0.66, "metalness": 0.0},
    "cockpit_grey": {"name": "Cockpit grey", "baseColor": "#5A6066", "roughness": 0.70, "metalness": 0.05},
    "seam_grey": {"name": "Panel line", "baseColor": "#474D53", "roughness": 0.75, "metalness": 0.0},
    "canopy_glass": {"name": "Tinted canopy", "baseColor": "#5B5A4C", "roughness": 0.05, "metalness": 0.10, "opacity": 0.38},
    # Shtil-1, after the photograph of the vehicle in its assembly hall
    "shtil_teal": {"name": "Teal body paint", "baseColor": "#3F7C86", "roughness": 0.45, "metalness": 0.08},
    "shtil_teal_dark": {"name": "Dark teal paint", "baseColor": "#2C5560", "roughness": 0.50, "metalness": 0.08},
    "cover_orange": {"name": "Orange-yellow cover", "baseColor": "#E2A12E", "roughness": 0.60, "metalness": 0.0},
    "glass_wrap": {"name": "White glass-cloth wrapping", "baseColor": "#DCDCD4", "roughness": 0.85, "metalness": 0.0},
    "tank_alloy": {"name": "Bare tank alloy", "baseColor": "#C6CBCE", "roughness": 0.45, "metalness": 0.25},
    # Dnepr: skins after launch photographs, propellants in the colours of the user's guide cutaway
    "launcher_green": {"name": "Launcher green paint", "baseColor": "#2F6B4F", "roughness": 0.52, "metalness": 0.05},
    "tank_silver": {"name": "Silver-white tank skin", "baseColor": "#DADDDD", "roughness": 0.34, "metalness": 0.35},
    "conduit_tan": {"name": "Tan conduit cover", "baseColor": "#B98A4E", "roughness": 0.60, "metalness": 0.05},
    "oxidizer_red": {"name": "Oxidizer volume", "baseColor": "#C04C4C", "roughness": 0.60, "metalness": 0.0},
    "fuel_yellow": {"name": "Fuel volume", "baseColor": "#C8BE48", "roughness": 0.60, "metalness": 0.0},
    "foil_gold": {"name": "Gold foil blanket", "baseColor": "#D2A046", "roughness": 0.32, "metalness": 0.50},
    # Sarmat, after frames of the launch of 20 April 2022; the fairing is lighter than in the film so its shape stays readable
    "body_white": {"name": "White body paint", "baseColor": "#DDDEDB", "roughness": 0.50, "metalness": 0.05},
    "fairing_bronze": {"name": "Bronze-brown fairing coating", "baseColor": "#6E4B3D", "roughness": 0.34, "metalness": 0.30},
    "section_grey": {"name": "Grey-green section paint", "baseColor": "#6B706A", "roughness": 0.55, "metalness": 0.05},
    # Sarmat, after the ministry's film of the launch of 12 May 2026: greys measured against the white belts in the same frames, on film and model alike
    "ring_grey": {"name": "Light neutral grey section paint", "baseColor": "#807D7B", "roughness": 0.55, "metalness": 0.05},
    "upper_grey": {"name": "Neutral grey upper-stage paint", "baseColor": "#767371", "roughness": 0.55, "metalness": 0.05},
    "launch_grey": {"name": "Neutral grey body paint", "baseColor": "#6E6B69", "roughness": 0.55, "metalness": 0.05},
    "lid_grey": {"name": "Darker grey lids", "baseColor": "#595654", "roughness": 0.60, "metalness": 0.05},
    "fairing_copper": {"name": "Copper-brown fairing", "baseColor": "#8C5D4E", "roughness": 0.30, "metalness": 0.55},
    "tip_metal": {"name": "Pale metal of the nose tip", "baseColor": "#D6C6B4", "roughness": 0.30, "metalness": 0.55},
    # heat tint, in the order the oxide colours appear with rising temperature
    "tint_straw": {"name": "Heat tint, straw", "baseColor": "#CDAA5A", "roughness": 0.36, "metalness": 0.55},
    "tint_bronze": {"name": "Heat tint, bronze", "baseColor": "#B0764A", "roughness": 0.36, "metalness": 0.55},
    "tint_purple": {"name": "Heat tint, purple", "baseColor": "#7E5A96", "roughness": 0.36, "metalness": 0.55},
    "tint_blue": {"name": "Heat tint, blue", "baseColor": "#5580B4", "roughness": 0.36, "metalness": 0.55},
}


def colour(finish):
    f = FINISHES[finish]
    return f["baseColor"] + (f"{round(f['opacity'] * 255):02X}" if "opacity" in f else "")


def look(finish):
    """The finish as a native material: a scalar PBR look on physics with no values (no density, no mass)."""
    from bd_materials import FinishedMaterial
    from bd_materials.core import SolidMaterial
    from threejs_materials import PbrProperties

    f = FINISHES[finish]
    values = {field.name: field.default if field.default is not MISSING else "" if field.name == "hardness_scale" else None
              for field in fields(SolidMaterial)}
    values.update(name=f["name"], density=None)
    pbr = PbrProperties.create(f["name"], color=f["baseColor"], metalness=f["metalness"], roughness=f["roughness"])
    if "opacity" in f:
        pbr = pbr.override(opacity=f["opacity"], transparent=True)
    return FinishedMaterial(SolidMaterial(**values), pbr=pbr)


# A model lists its parts as [(sub-assembly or None, part label, finish, ops)]; these turn that list into
# what assemble() and the native CAD builders take.
def recipes(spec):
    """[(label, colour, ops)]"""
    return [(label, colour(finish), ops) for _, label, finish, ops in spec]


def groups(spec):
    """{sub-assembly: [part labels]} in the order the parts are listed."""
    out = {}
    for group, label, _, _ in spec:
        if group:
            out.setdefault(group, []).append(label)
    return out


def finishes(spec):
    """{part label: finish id}, for assemble()."""
    return {label: finish for _, label, finish, _ in spec}
