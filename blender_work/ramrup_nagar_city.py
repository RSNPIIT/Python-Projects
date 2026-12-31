import bpy
import bmesh
import os
import math
import random
from math import radians, sin, cos, pi
from mathutils import Vector

random.seed(42)

# ==============================================================================
# 1. SCENE RESET & COLLECTION HELPERS
# ==============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 32
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = -0.85

COLLECTIONS = {}

def get_col(name):
    if name in COLLECTIONS:
        return COLLECTIONS[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    COLLECTIONS[name] = col
    return col

def link_obj(obj, col_name):
    col = get_col(col_name)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj

# ==============================================================================
# 2. MATERIALS & BENGALI FONT LOADER
# ==============================================================================
MAT_CACHE = {}

def mat(name, color, roughness=0.5, metallic=0.0, emission=0.0, emission_color=None, alpha=1.0):
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = bpy.data.materials.new(name=name)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if len(color) == 3:
        color = (*color, 1.0)
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0.0:
        ec = emission_color if emission_color is not None else color
        if len(ec) == 3:
            ec = (*ec, 1.0)
        bsdf.inputs["Emission Color"].default_value = ec
        bsdf.inputs["Emission Strength"].default_value = emission
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    MAT_CACHE[name] = m
    return m

def load_bengali_font():
    candidates = [
        "/System/Library/Fonts/KohinoorBangla.ttc",
        "/System/Library/Fonts/Supplemental/Bangla MN.ttc",
        "/System/Library/Fonts/Supplemental/Bangla Sangam MN.ttc",
        "C:/Windows/Fonts/Nirmala.ttf",
        "C:/Windows/Fonts/vrinda.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
        "/usr/share/fonts/truetype/lohit-bengali/Lohit-Bengali.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return bpy.data.fonts.load(p)
            except Exception:
                pass
    return None

def load_bold_latin_font():
    candidates = [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return bpy.data.fonts.load(p)
            except Exception:
                pass
    return None

# ==============================================================================
# 3. FAST MESH PRIMITIVE BUILDERS (BMESH-BASED, ZERO OPS OVERHEAD)
# ==============================================================================
MESH_CACHE = {}

def _unit_box_mesh():
    if "unit_box" not in MESH_CACHE:
        me = bpy.data.meshes.new("UnitBoxMesh")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        MESH_CACHE["unit_box"] = me
    return MESH_CACHE["unit_box"]

def _unit_cyl_mesh(segs=16):
    key = f"unit_cyl_{segs}"
    if key not in MESH_CACHE:
        me = bpy.data.meshes.new(f"UnitCyl_{segs}")
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segs,
            radius1=1.0, radius2=1.0, depth=1.0
        )
        bm.to_mesh(me)
        bm.free()
        MESH_CACHE[key] = me
    return MESH_CACHE[key]

def _unit_cone_mesh(segs=16):
    key = f"unit_cone_{segs}"
    if key not in MESH_CACHE:
        me = bpy.data.meshes.new(f"UnitCone_{segs}")
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segs,
            radius1=1.0, radius2=0.0, depth=1.0
        )
        bm.to_mesh(me)
        bm.free()
        MESH_CACHE[key] = me
    return MESH_CACHE[key]

def _unit_ico_mesh(subdiv=2):
    key = f"unit_ico_{subdiv}"
    if key not in MESH_CACHE:
        me = bpy.data.meshes.new(f"UnitIco_{subdiv}")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        bm.to_mesh(me)
        bm.free()
        MESH_CACHE[key] = me
    return MESH_CACHE[key]

def _unit_uvsphere_mesh(segs=16, rings=10):
    key = f"unit_uvs_{segs}_{rings}"
    if key not in MESH_CACHE:
        me = bpy.data.meshes.new(f"UnitUVS_{segs}_{rings}")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
        bm.to_mesh(me)
        bm.free()
        MESH_CACHE[key] = me
    return MESH_CACHE[key]

def _assign_obj_mat(obj, material):
    if len(obj.data.materials) == 0:
        obj.data.materials.append(None)
    obj.material_slots[0].link = 'OBJECT'
    obj.material_slots[0].material = material

def add_box(name, loc, scale, material, col_name, rot=(0, 0, 0)):
    obj = bpy.data.objects.new(name, _unit_box_mesh())
    obj.location = loc
    obj.scale = scale
    obj.rotation_euler = rot
    _assign_obj_mat(obj, material)
    return link_obj(obj, col_name)

def add_cyl(name, loc, radius, height, material, col_name, segs=16, rot=(0, 0, 0)):
    obj = bpy.data.objects.new(name, _unit_cyl_mesh(segs))
    obj.location = loc
    obj.scale = (radius, radius, height)
    obj.rotation_euler = rot
    _assign_obj_mat(obj, material)
    return link_obj(obj, col_name)

def add_cone(name, loc, radius, height, material, col_name, segs=16, rot=(0, 0, 0)):
    obj = bpy.data.objects.new(name, _unit_cone_mesh(segs))
    obj.location = loc
    obj.scale = (radius, radius, height)
    obj.rotation_euler = rot
    _assign_obj_mat(obj, material)
    return link_obj(obj, col_name)

def add_frustum(name, loc, r1, r2, height, material, col_name, segs=16, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=r1, radius2=r2, depth=height
    )
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    obj = bpy.data.objects.new(name, me)
    obj.location = loc
    obj.rotation_euler = rot
    return link_obj(obj, col_name)

def add_sphere(name, loc, radius, material, col_name, subdiv=2, scale_xyz=(1, 1, 1), rot=(0, 0, 0), smooth=False):
    mesh = _unit_uvsphere_mesh(16, 10) if smooth else _unit_ico_mesh(subdiv)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.scale = (radius * scale_xyz[0], radius * scale_xyz[1], radius * scale_xyz[2])
    obj.rotation_euler = rot
    _assign_obj_mat(obj, material)
    return link_obj(obj, col_name)

def add_torus(name, loc, major_r, minor_r, material, col_name, major_segs=32, minor_segs=10, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    verts = []
    for i in range(major_segs):
        theta = 2.0 * pi * i / major_segs
        ct, st = cos(theta), sin(theta)
        ring = []
        for j in range(minor_segs):
            phi = 2.0 * pi * j / minor_segs
            cp, sp = cos(phi), sin(phi)
            r = major_r + minor_r * cp
            v = bm.verts.new((r * ct, r * st, minor_r * sp))
            ring.append(v)
        verts.append(ring)
    for i in range(major_segs):
        ni = (i + 1) % major_segs
        for j in range(minor_segs):
            nj = (j + 1) % minor_segs
            bm.faces.new((verts[i][j], verts[ni][j], verts[ni][nj], verts[i][nj]))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    obj = bpy.data.objects.new(name, me)
    obj.location = loc
    obj.rotation_euler = rot
    return link_obj(obj, col_name)

def add_text(name, body, loc, size, material, col_name, font=None, rot=(radians(90), 0, 0),
             extrude=0.06, bevel=0.012, align_x='CENTER', align_y='CENTER'):
    curve = bpy.data.curves.new(name=name + "_Curve", type='FONT')
    curve.body = body
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.align_x = align_x
    curve.align_y = align_y
    if font is not None:
        curve.font = font
    curve.materials.append(material)
    obj = bpy.data.objects.new(name, curve)
    obj.location = loc
    obj.rotation_euler = rot
    return link_obj(obj, col_name)

def add_point_light(name, loc, energy, color, col_name, radius=0.4):
    """Compact POINT light — zero viewport cone-wire clutter!"""
    ldata = bpy.data.lights.new(name=name, type='POINT')
    ldata.energy = energy
    ldata.color = color
    ldata.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, ldata)
    obj.location = loc
    return link_obj(obj, col_name)

def add_sun_light(name, loc, energy, color, col_name, rot=(0, 0, 0)):
    ldata = bpy.data.lights.new(name=name, type='SUN')
    ldata.energy = energy
    ldata.color = color
    ldata.angle = radians(1.5)
    obj = bpy.data.objects.new(name, ldata)
    obj.location = loc
    obj.rotation_euler = rot
    return link_obj(obj, col_name)

def aim_object_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

# ==============================================================================
# 4. SHARED PALETTE OF MATERIALS
# ==============================================================================
def build_materials():
    M = {}
    # Terrain & Roads
    M["grass"]       = mat("Grass",       (0.11, 0.34, 0.11), 0.90)
    M["park_grass"]  = mat("ParkGrass",   (0.14, 0.42, 0.14), 0.88)
    M["forest_turf"] = mat("ForestTurf",  (0.07, 0.25, 0.08), 0.92)
    M["dirt_trail"]  = mat("DirtTrail",   (0.36, 0.25, 0.14), 0.92)
    M["asphalt"]     = mat("Asphalt",     (0.07, 0.075, 0.085), 0.85)
    M["sidewalk"]    = mat("Sidewalk",    (0.55, 0.54, 0.50), 0.82)
    M["white_line"]  = mat("WhiteLine",   (0.92, 0.92, 0.92), 0.55)
    M["sand"]        = mat("Sand",        (0.76, 0.64, 0.42), 0.88)
    M["ocean"]       = mat("Ocean",       (0.02, 0.26, 0.44), 0.08, metallic=0.15)
    M["foam"]        = mat("SeaFoam",     (0.88, 0.95, 0.98), 0.35, emission=0.25)
    M["pond"]        = mat("ForestPond",  (0.04, 0.32, 0.46), 0.06, metallic=0.1)
    M["rock"]        = mat("Rock",        (0.30, 0.29, 0.27), 0.88)

    # Temple & Gate Architecture
    M["sandstone"]   = mat("Sandstone",   (0.78, 0.52, 0.30), 0.72)
    M["sandstone_dk"]= mat("SandstoneDk", (0.58, 0.34, 0.18), 0.76)
    M["marble"]      = mat("Marble",      (0.92, 0.89, 0.82), 0.28)
    M["gold"]        = mat("Gold",        (0.95, 0.72, 0.18), 0.20, metallic=0.92)
    M["gold_glow"]   = mat("GoldGlow",    (1.0, 0.82, 0.24),  0.15, metallic=0.5, emission=4.2, emission_color=(1.0, 0.80, 0.24))
    M["saffron"]     = mat("Saffron",     (0.96, 0.36, 0.04), 0.55, emission=0.4)
    M["plaque_bg"]   = mat("PlaqueBG",    (0.015, 0.025, 0.065), 0.35, metallic=0.25)
    M["temple_plq"]  = mat("TemplePlqBG", (0.14, 0.015, 0.015),  0.35, metallic=0.20)
    M["warm_led"]    = mat("WarmLED",     (1.0, 0.90, 0.62),  0.12, emission=4.5, emission_color=(1.0, 0.88, 0.56))
    M["sign_white"]  = mat("SignWhite",   (0.98, 0.98, 0.96), 0.15, emission=3.0, emission_color=(0.98, 0.98, 0.96))
    M["flame"]       = mat("Flame",       (1.0, 0.55, 0.08),  0.1, emission=12.0, emission_color=(1.0, 0.50, 0.06))
    M["cyan_led"]    = mat("CyanLED",     (0.12, 0.88, 1.0),  0.1, emission=5.5, emission_color=(0.12, 0.88, 1.0))
    M["pink_led"]    = mat("PinkLED",     (1.0, 0.24, 0.68),  0.1, emission=5.5, emission_color=(1.0, 0.24, 0.68))
    M["green_led"]   = mat("GreenLED",    (0.20, 0.96, 0.48), 0.1, emission=4.8, emission_color=(0.20, 0.96, 0.48))

    # Market & Shops
    M["wood"]        = mat("Wood",        (0.32, 0.18, 0.08), 0.72)
    M["wood_light"]  = mat("WoodLight",   (0.55, 0.36, 0.19), 0.70)
    M["metal_dark"]  = mat("MetalDark",   (0.12, 0.13, 0.15), 0.32, metallic=0.85)
    M["metal_white"] = mat("MetalWhite",  (0.86, 0.88, 0.90), 0.30, metallic=0.65)
    M["neon_back"]   = mat("NeonBack",    (0.02, 0.02, 0.03), 0.30)
    M["neon_blue"]   = mat("NeonBlue",    (0.05, 0.65, 1.0),  0.10, emission=9.0, emission_color=(0.05, 0.72, 1.0))
    M["wall_cream"]  = mat("WallCream",   (0.88, 0.84, 0.74), 0.80)
    M["wall_peach"]  = mat("WallPeach",   (0.88, 0.68, 0.56), 0.78)
    M["wall_mint"]   = mat("WallMint",    (0.68, 0.88, 0.78), 0.78)
    M["wall_blue"]   = mat("WallBlue",    (0.62, 0.76, 0.88), 0.75)
    M["wall_terra"]  = mat("WallTerra",   (0.76, 0.38, 0.24), 0.80)
    M["wall_lav"]    = mat("WallLav",     (0.78, 0.70, 0.86), 0.78)
    M["awning_red"]  = mat("AwningRed",   (0.82, 0.12, 0.10), 0.60)
    M["awning_wht"]  = mat("AwningWhite", (0.94, 0.94, 0.94), 0.60)
    M["awning_grn"]  = mat("AwningGreen", (0.10, 0.56, 0.26), 0.60)
    M["awning_org"]  = mat("AwningOrange",(0.92, 0.45, 0.08), 0.60)
    M["awning_blu"]  = mat("AwningBlue",  (0.12, 0.38, 0.78), 0.60)
    M["awning_pnk"]  = mat("AwningPink",  (0.88, 0.30, 0.54), 0.60)
    M["awning_yel"]  = mat("AwningYellow",(0.95, 0.76, 0.12), 0.60)

    # Fruits & People
    M["apple"]       = mat("Apple",       (0.82, 0.06, 0.05), 0.30)
    M["orange"]      = mat("Orange",      (0.95, 0.38, 0.02), 0.40)
    M["banana"]      = mat("Banana",      (0.92, 0.82, 0.08), 0.40)
    M["grape"]       = mat("Grape",       (0.32, 0.06, 0.48), 0.30)
    M["skin"]        = mat("Skin",        (0.72, 0.52, 0.38), 0.65)
    M["pants"]       = mat("Pants",       (0.14, 0.16, 0.24), 0.75)

    # Skyscrapers
    M["glass_blue"]  = mat("GlassBlue",   (0.12, 0.28, 0.46), 0.08, metallic=0.65)
    M["glass_teal"]  = mat("GlassTeal",   (0.08, 0.34, 0.38), 0.08, metallic=0.65)
    M["glass_dark"]  = mat("GlassDark",   (0.10, 0.12, 0.18), 0.10, metallic=0.70)
    M["concrete"]    = mat("Concrete",    (0.54, 0.56, 0.58), 0.75)
    M["concrete_dk"] = mat("ConcreteDk",  (0.30, 0.32, 0.35), 0.78)
    M["win_warm"]    = mat("WinWarm",     (1.0, 0.88, 0.62),  0.15, emission=3.8, emission_color=(1.0, 0.86, 0.56))
    M["win_cool"]    = mat("WinCool",     (0.70, 0.90, 1.0),  0.15, emission=3.2, emission_color=(0.68, 0.88, 1.0))

    # Foliage & Wildlife
    M["trunk"]       = mat("Trunk",       (0.24, 0.14, 0.06), 0.88)
    M["leaf_1"]      = mat("Leaf1",       (0.08, 0.38, 0.10), 0.78)
    M["leaf_2"]      = mat("Leaf2",       (0.14, 0.48, 0.12), 0.78)
    M["leaf_3"]      = mat("Leaf3",       (0.05, 0.28, 0.09), 0.80)
    M["palm_leaf"]   = mat("PalmLeaf",    (0.14, 0.46, 0.14), 0.68)
    M["elephant"]    = mat("Elephant",    (0.34, 0.35, 0.37), 0.82)
    M["ivory"]       = mat("Ivory",       (0.95, 0.92, 0.84), 0.35)
    M["deer"]        = mat("Deer",        (0.55, 0.33, 0.16), 0.78)
    M["tiger"]       = mat("Tiger",       (0.88, 0.40, 0.06), 0.70)

    # Cars & Boats
    M["car_red"]     = mat("CarRed",      (0.80, 0.08, 0.08), 0.22, metallic=0.55)
    M["car_blue"]    = mat("CarBlue",     (0.08, 0.32, 0.78), 0.22, metallic=0.55)
    M["car_yellow"]  = mat("CarYellow",   (0.94, 0.74, 0.08), 0.22, metallic=0.45)
    M["car_white"]   = mat("CarWhite",    (0.90, 0.90, 0.92), 0.22, metallic=0.45)
    M["tire"]        = mat("Tire",        (0.05, 0.05, 0.05), 0.85)
    M["lighthouse_r"]= mat("LighthouseR", (0.82, 0.10, 0.08), 0.45)
    M["beacon"]      = mat("Beacon",      (1.0, 0.92, 0.55),  0.05, emission=20.0, emission_color=(1.0, 0.90, 0.50))

    # Indian Tricolour Flag (Tiranga)
    M["flag_saffron"]= mat("FlagSaffron", (1.0, 0.32, 0.02),  0.55, emission=0.25)
    M["flag_white"]  = mat("FlagWhite",   (0.96, 0.96, 0.96), 0.50, emission=0.18)
    M["flag_green"]  = mat("FlagGreen",   (0.015, 0.34, 0.02),0.55, emission=0.20)
    M["flag_navy"]   = mat("FlagNavy",    (0.005, 0.015, 0.35),0.40, emission=0.15)
    return M

# ==============================================================================
# 5. EXPANDED TERRAIN, BOULEVARDS, PARKS, STREETLAMPS & VEHICLES
#    Total Land Footprint: X ∈ [-142, 92] (234m), Y ∈ [-142, 142] (284m)
# ==============================================================================
def add_tree(name, x, y, scale, kind, M, col_name):
    leaf_mats = [M["leaf_1"], M["leaf_2"], M["leaf_3"]]
    lm = leaf_mats[hash(name) % 3]
    if kind == "pine":
        add_cyl(f"{name}_Trk", (x, y, 1.4 * scale), 0.26 * scale, 2.8 * scale, M["trunk"], col_name, segs=7)
        for t in range(3):
            add_cone(f"{name}_C{t}", (x, y, (2.6 + t * 1.45) * scale),
                     (1.75 - t * 0.40) * scale, 2.2 * scale, lm, col_name, segs=8)
    else:
        add_cyl(f"{name}_Trk", (x, y, 1.5 * scale), 0.30 * scale, 3.0 * scale, M["trunk"], col_name, segs=7)
        add_sphere(f"{name}_Canopy", (x, y, 3.6 * scale), 1.75 * scale, lm, col_name, subdiv=1, scale_xyz=(1.0, 1.0, 0.88))

def build_roads_and_terrain(M):
    C = "08_Roads_Infrastructure"

    # Expansive main city land platform (X: -142..92, Y: -142..142)
    add_box("City_Land_Base", (-25.0, 0.0, -0.5), (234.0, 284.0, 1.0), M["grass"], C)
    add_box("City_Border_West", (-142.8, 0.0, -0.4), (1.6, 284.0, 1.2), M["concrete_dk"], C)

    # Main North-South Grand Boulevard (X: -6.5..6.5, Y: -140..136)
    add_box("Road_NS_Main", (0.0, -2.0, 0.04), (13.0, 276.0, 0.08), M["asphalt"], C)
    for sx in (-8.3, 8.3):
        add_box(f"Sidewalk_NS_{sx}", (sx, -2.0, 0.10), (3.2, 276.0, 0.20), M["sidewalk"], C)

    # Main East-West Avenue (Y: -6.5..6.5, X: -136..92)
    add_box("Road_EW_Main", (-22.0, 0.0, 0.045), (228.0, 13.0, 0.08), M["asphalt"], C)
    for sy in (-8.3, 8.3):
        add_box(f"Sidewalk_EW_{sy}", (-22.0, sy, 0.10), (228.0, 3.2, 0.20), M["sidewalk"], C)

    # Expanded Market Boulevard (East-West at Y = -66, X: -102..86)
    add_box("Road_Market_EW", (-8.0, -66.0, 0.042), (188.0, 11.0, 0.08), M["asphalt"], C)
    for sy in (-73.2, -58.8):
        add_box(f"Sidewalk_Mkt_{sy}", (-8.0, sy, 0.10), (188.0, 3.4, 0.20), M["sidewalk"], C)

    # Downtown Avenue (North-West, X = -76, Y: 6..134) & Cross Street (Y = 78, X: -134..-6)
    add_box("Road_Downtown_NS", (-76.0, 70.0, 0.042), (10.0, 128.0, 0.08), M["asphalt"], C)
    add_box("Road_Downtown_EW", (-70.0, 78.0, 0.042), (128.0, 10.0, 0.08), M["asphalt"], C)

    # Spacious Central Temple Garden Roundabout around (0, 0)
    add_cyl("Temple_Ring_Asphalt", (0.0, 0.0, 0.05), 35.0, 0.10, M["asphalt"], C, segs=64)
    add_cyl("Temple_Outer_Curb",   (0.0, 0.0, 0.09), 28.5, 0.18, M["sidewalk"], C, segs=64)
    add_cyl("Temple_Garden_Lawn",  (0.0, 0.0, 0.15), 26.5, 0.14, M["park_grass"], C, segs=64)

    # Ornamental boulevard trees lining the entrance approach & temple roundabout
    for y in (-112, -98, -86, -42, 46, 68, 92, 114):
        add_tree(f"BlvdTree_L_{y}", -13.5, y, 1.05, "broadleaf", M, C)
        add_tree(f"BlvdTree_R_{y}",  13.5, y, 1.05, "broadleaf", M, C)
    for ang_deg in (35, 55, 125, 145, 215, 235, 305, 325):
        rad = radians(ang_deg)
        add_tree(f"TempleParkTree_{ang_deg}", 23.0 * cos(rad), 23.0 * sin(rad), 0.95, "broadleaf", M, C)

    # Road dashed center lines
    for y in range(-134, 132, 6):
        if -36 < y < 36 or (-73 < y < -59):
            continue
        add_box(f"Dash_NS_{y}", (0.0, float(y), 0.09), (0.32, 2.6, 0.02), M["white_line"], C)
    for x in range(-132, 88, 6):
        if -36 < x < 36 or (-82 < x < -70):
            continue
        add_box(f"Dash_EW_{x}", (float(x), 0.0, 0.09), (2.6, 0.32, 0.02), M["white_line"], C)
    for x in range(-98, 82, 6):
        if -9 < x < 9:
            continue
        add_box(f"Dash_Mkt_{x}", (float(x), -66.0, 0.09), (2.6, 0.28, 0.02), M["white_line"], C)

    # Zebra Crosswalks
    def add_crosswalk(cx, cy, vertical=True):
        for i in range(-3, 4):
            if vertical:
                add_box(f"Xwalk_{cx}_{cy}_{i}", (cx + i * 1.35, cy, 0.095), (0.65, 3.6, 0.02), M["white_line"], C)
            else:
                add_box(f"Xwalk_{cx}_{cy}_{i}", (cx, cy + i * 1.35, 0.095), (3.6, 0.65, 0.02), M["white_line"], C)

    add_crosswalk(0.0, -108.0, vertical=True)
    add_crosswalk(0.0, -56.0,  vertical=True)
    add_crosswalk(0.0, -76.0,  vertical=True)
    add_crosswalk(-34.0, -66.0, vertical=False)
    add_crosswalk( 34.0, -66.0, vertical=False)

    # Streetlamps along main boulevard & market street
    def add_streetlamp(x, y, arm_dir=1):
        add_cyl(f"LampPole_{x}_{y}", (x, y, 3.0), 0.12, 6.0, M["metal_dark"], C, segs=8)
        if arm_dir != 0:
            add_box(f"LampArm_{x}_{y}",  (x + arm_dir * 0.65, y, 5.85), (1.3, 0.12, 0.12), M["metal_dark"], C)
        add_sphere(f"LampBulb_{x}_{y}", (x + arm_dir * 1.20, y, 5.70), 0.26, M["warm_led"], C, subdiv=1)

    for y in (-116, -94, -46, 48, 78, 108):
        add_streetlamp(-7.8, y, arm_dir=1)
        add_streetlamp( 7.8, y, arm_dir=-1)
    for x in (-82, -56, -30, 30, 56, 82):
        add_streetlamp(x, -59.5, arm_dir=0)
        add_streetlamp(x, 7.8, arm_dir=0)

    # Stylized low-poly cars on roads
    def add_car(name, loc, rot_z, body_mat):
        add_box(f"{name}_Body", (loc[0], loc[1], 0.52), (2.0, 4.3, 0.74), body_mat, C, rot=(0, 0, rot_z))
        dx = -0.15 * sin(rot_z)
        dy =  0.15 * cos(rot_z)
        add_box(f"{name}_Cab", (loc[0] + dx, loc[1] + dy, 1.10), (1.65, 2.2, 0.58), M["glass_blue"], C, rot=(0, 0, rot_z))
        for wx in (-0.98, 0.98):
            for wy in (-1.30, 1.30):
                rx = wx * cos(rot_z) - wy * sin(rot_z)
                ry = wx * sin(rot_z) + wy * cos(rot_z)
                add_cyl(f"{name}_W_{wx}_{wy}", (loc[0] + rx, loc[1] + ry, 0.30), 0.30, 0.24,
                        M["tire"], C, segs=10, rot=(0, radians(90), rot_z))

    add_car("Car_1", (3.2, -98.0, 0), 0.0, M["car_red"])
    add_car("Car_2", (-3.2, -84.0, 0), pi, M["car_blue"])
    add_car("Car_3", (3.2, 62.0, 0), 0.0, M["car_yellow"])
    add_car("Car_4", (-52.0, -63.5, 0), radians(90), M["car_white"])
    add_car("Car_5", (52.0, 3.0, 0), radians(90), M["car_red"])
    add_car("Car_6", (-52.0, -3.0, 0), radians(-90), M["car_yellow"])
    add_car("Car_7", (46.0, -68.5, 0), radians(-90), M["car_blue"])

# ==============================================================================
# 5B. MONUMENTAL INDIAN TRICOLOUR FLAG (TIRANGA) AT MAIN INTERSECTION (0, -66)
# ==============================================================================
def build_indian_flag_monument(M):
    C = "08_Roads_Infrastructure"
    fx, fy = 0.0, -66.0

    # Circular marble roundabout island right in the center of the 2 intersecting roads
    add_cyl("Flag_Island_Curb",   (fx, fy, 0.16), 4.8, 0.32, M["marble"], C, segs=36)
    add_cyl("Flag_Island_Grass",  (fx, fy, 0.28), 4.1, 0.20, M["park_grass"], C, segs=36)
    # 3-tiered stepped marble & gold pedestal
    add_cyl("Flag_Pedestal_1",    (fx, fy, 0.62), 2.5, 0.55, M["sandstone"], C, segs=12)
    add_cyl("Flag_Pedestal_2",    (fx, fy, 1.15), 1.8, 0.55, M["marble"], C, segs=12)
    add_cyl("Flag_Pedestal_Gold", (fx, fy, 1.52), 1.3, 0.22, M["gold"], C, segs=16)

    # Decorative flower bushes around the island perimeter
    for i in range(8):
        ang = 2.0 * pi * i / 8.0
        bx = fx + 3.2 * cos(ang)
        by = fy + 3.2 * sin(ang)
        add_sphere(f"Flag_Bush_{i}", (bx, by, 0.62), 0.48, M["leaf_2"] if i % 2 == 0 else M["saffron"], C, subdiv=1)

    # Tall metallic flagpole (22m tall) with golden finial orb
    pole_h = 22.0
    add_frustum("Flag_Pole", (fx, fy, 1.5 + pole_h * 0.5), 0.24, 0.12, pole_h, M["metal_white"], C, segs=16)
    add_sphere("Flag_Finial", (fx, fy, 1.5 + pole_h + 0.35), 0.38, M["gold_glow"], C, subdiv=2, smooth=True)

    # Smooth waving UV-mapped 3D cloth flag using custom ramrup_flag.png (3:2 ratio -> 9.6m x 6.4m)
    flag_w = 9.6
    flag_h = 6.4
    z_top = 1.5 + pole_h - 0.35
    z_bot = z_top - flag_h
    nx, nz = 48, 24

    # Build Image Texture Material and pack into .blend so it works from CLI, .blend, or Blender Scripting tab!
    flag_candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "ramrup_flag.png") if "__file__" in globals() else "",
        os.path.join(bpy.path.abspath("//"), "ramrup_flag.png") if bpy.data.filepath else "",
        os.path.expanduser("~/Desktop/Python/blender_work/ramrup_flag.png"),
        os.path.join(os.getcwd(), "ramrup_flag.png"),
    ]
    flag_img_path = next((p for p in flag_candidates if p and os.path.exists(p)), None)
    flag_mat = bpy.data.materials.new(name="Ramrup_Custom_Flag_Mat")
    nt = flag_mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.62
    if flag_img_path:
        tc_node = nt.nodes.new("ShaderNodeTexCoord")
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(flag_img_path, check_existing=True)
        try:
            img.pack()
        except Exception:
            pass
        tex_node.image = img
        tex_node.extension = 'EXTEND'
        nt.links.new(tc_node.outputs["UV"], tex_node.inputs["Vector"])
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
        # Subtle self-illumination so flag stays vivid even at golden hour
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.28
    else:
        print("[Ramrup Nagar] WARNING: ramrup_flag.png not found in", flag_candidates)
        bsdf.inputs["Base Color"].default_value = (1.0, 0.5, 0.1, 1.0)

    def wave_y(u, v):
        # Smooth natural cloth ripple along +X with subtle vertical flutter
        return 0.48 * sin(u * 2.2 * pi + v * 0.45) * (u ** 0.85)

    me = bpy.data.meshes.new("Ramrup_Flag_Cloth_Mesh")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    grid = []
    for ix in range(nx + 1):
        u = ix / nx
        col = []
        for iz in range(nz + 1):
            v = iz / nz
            x = fx + 0.16 + u * flag_w
            z = z_bot + v * flag_h
            y = fy + wave_y(u, v)
            col.append(bm.verts.new((x, y, z)))
        grid.append(col)

    for ix in range(nx):
        for iz in range(nz):
            v00 = grid[ix][iz]
            v10 = grid[ix + 1][iz]
            v11 = grid[ix + 1][iz + 1]
            v01 = grid[ix][iz + 1]
            face = bm.faces.new((v00, v10, v11, v01))
            face.smooth = True
            u0, u1 = ix / nx, (ix + 1) / nx
            vv0, vv1 = iz / nz, (iz + 1) / nz
            uvs = ((u0, vv0), (u1, vv0), (u1, vv1), (u0, vv1))
            for loop, uv in zip(face.loops, uvs):
                loop[uv_layer].uv = uv

    bm.to_mesh(me)
    bm.free()
    me.materials.append(flag_mat)
    flag_obj = bpy.data.objects.new("Ramrup_Nagar_Flag", me)
    # Add thin Solidify modifier for crisp double-sided cloth thickness
    sol = flag_obj.modifiers.new(name="ClothThickness", type='SOLIDIFY')
    sol.thickness = 0.04
    sol.offset = 0.0
    link_obj(flag_obj, C)

    # Warm illumination on the Flag & roundabout monument
    add_point_light("Flag_Uplight_Base", (fx + 3.0, fy - 3.5, 4.5), 480.0, (1.0, 0.92, 0.72), C, radius=0.6)
    add_point_light("Flag_Light_Top",    (fx + 4.8, fy - 5.0, z_top - 3.0), 520.0, (1.0, 0.96, 0.90), C, radius=1.0)

# ==============================================================================
# 6. GRAND CITY ENTRANCE GATE & ILLUMINATED PLAQUE (at Y = -126)
#    "Welcome to Ramrup Nagar" / "রামরূপ নগরে স্বাগতম"
# ==============================================================================
def build_entrance_gate(M, font_bn, font_en):
    C = "01_Entrance_Gate"
    gy = -126.0

    # Twin monumental sandstone pillars flanking the wide boulevard
    for side, px in (("L", -10.8), ("R", 10.8)):
        add_box(f"Gate_Base1_{side}", (px, gy, 0.65), (4.2, 4.2, 1.3), M["sandstone_dk"], C)
        add_box(f"Gate_Base2_{side}", (px, gy, 1.60), (3.5, 3.5, 0.65), M["marble"], C)
        add_box(f"Gate_Pillar_{side}", (px, gy, 6.4), (2.7, 2.7, 9.2), M["sandstone"], C)
        for bz in (3.4, 6.8, 10.2):
            add_box(f"Gate_Band_{side}_{bz}", (px, gy, bz), (3.0, 3.0, 0.35), M["gold"], C)
        add_box(f"Gate_Cap_{side}", (px, gy, 11.4), (3.5, 3.5, 0.8), M["sandstone_dk"], C)
        for cx in (-0.95, 0.95):
            for cy in (-0.95, 0.95):
                add_cyl(f"Gate_ChP_{side}_{cx}_{cy}", (px + cx, gy + cy, 12.65), 0.16, 1.8, M["marble"], C, segs=8)
        add_frustum(f"Gate_DomeBase_{side}", (px, gy, 13.75), 1.55, 1.20, 0.50, M["sandstone"], C, segs=16)
        add_sphere(f"Gate_Dome_{side}", (px, gy, 14.45), 1.20, M["marble"], C, subdiv=2, scale_xyz=(1, 1, 0.9), smooth=True)
        add_cone(f"Gate_Finial_{side}", (px, gy, 15.95), 0.25, 1.1, M["gold_glow"], C, segs=12)

        # Warm glowing entrance lanterns
        add_box(f"Gate_LanternBrk_{side}", (px, gy - 1.6, 4.8), (0.38, 0.65, 0.24), M["metal_dark"], C)
        add_box(f"Gate_Lantern_{side}",    (px, gy - 1.8, 4.5), (0.60, 0.60, 0.85), M["warm_led"], C)
        add_point_light(f"Gate_PillarLight_{side}", (px, gy - 2.3, 4.5), 220.0, (1.0, 0.82, 0.48), C, radius=0.4)

        # Flowerbeds at pillar base
        add_box(f"Gate_Planter_{side}", (px, gy - 2.9, 0.35), (3.8, 1.4, 0.70), M["sandstone_dk"], C)
        for fx in (-1.1, 0.0, 1.1):
            add_sphere(f"Gate_Bush_{side}_{fx}", (px + fx, gy - 2.9, 0.88), 0.55, M["leaf_2"], C, subdiv=1)

    # Grand overhead arch lintel & cornice
    add_box("Gate_Lintel_Main", (0.0, gy, 10.2), (19.6, 2.4, 1.3), M["sandstone"], C)
    add_box("Gate_Cornice_Top", (0.0, gy, 14.65), (20.6, 2.8, 0.60), M["sandstone_dk"], C)
    add_box("Gate_Gold_Crown",  (0.0, gy, 15.12), (18.8, 2.0, 0.35), M["gold"], C)
    add_sphere("Gate_Center_Kalash", (0.0, gy, 15.8), 0.65, M["gold_glow"], C, subdiv=2, scale_xyz=(1, 1, 1.2), smooth=True)

    # BIG ILLUMINATED PLAQUE (18.0m wide x 4.2m tall) facing South (-Y)
    plq_y = gy - 1.25
    plq_z = 12.25
    add_box("Entrance_Plaque_Frame", (0.0, plq_y + 0.08, plq_z), (18.4, 0.45, 4.45), M["gold"], C)
    add_box("Entrance_Plaque_Board", (0.0, plq_y - 0.08, plq_z), (17.7, 0.28, 3.90), M["plaque_bg"], C)

    # Glowing LED perimeter border
    add_box("Entrance_LED_Top", (0.0, plq_y - 0.24, plq_z + 2.00), (17.9, 0.10, 0.12), M["warm_led"], C)
    add_box("Entrance_LED_Bot", (0.0, plq_y - 0.24, plq_z - 2.00), (17.9, 0.10, 0.12), M["warm_led"], C)
    add_box("Entrance_LED_L",   (-8.92, plq_y - 0.24, plq_z),      (0.12, 0.10, 4.10), M["warm_led"], C)
    add_box("Entrance_LED_R",   ( 8.92, plq_y - 0.24, plq_z),      (0.12, 0.10, 4.10), M["warm_led"], C)

    add_text(
        "Entrance_Text_EN", "Welcome to Ramrup Nagar",
        (0.0, plq_y - 0.30, plq_z + 0.80), 1.22, M["gold_glow"], C,
        font=font_en, rot=(radians(90), 0, 0), extrude=0.07, bevel=0.015
    )
    add_text(
        "Entrance_Text_BN", "রামরূপ নগরে স্বাগতম",
        (0.0, plq_y - 0.30, plq_z - 0.82), 1.26, M["sign_white"], C,
        font=font_bn, rot=(radians(90), 0, 0), extrude=0.06, bevel=0.012
    )

    # Compact warm architectural uplights (POINT lights — NO black cone wires!)
    for sx in (-6.0, 0.0, 6.0):
        add_box(f"Gate_LampFix_{sx}", (sx, plq_y - 1.0, plq_z - 2.2), (0.50, 0.70, 0.24), M["metal_dark"], C)
        add_point_light(f"Gate_Plaque_Light_{sx}", (sx, plq_y - 1.8, plq_z - 1.2), 450.0, (1.0, 0.88, 0.62), C, radius=0.45)

# ==============================================================================
# 7. GIANT CENTRAL TEMPLE WITH "Jay Ram" / "জয় রাম" SLOGAN
# ==============================================================================
def build_central_temple(M, font_bn, font_en):
    C = "02_Central_Temple"

    # Grand 3-tiered elevated stone plaza (Jagati)
    add_box("Temple_Plaza_1", (0.0, 0.0, 0.50), (34.0, 34.0, 1.00), M["sandstone_dk"], C)
    add_box("Temple_Plaza_2", (0.0, 0.0, 1.25), (31.0, 31.0, 0.55), M["marble"], C)
    add_box("Temple_Plaza_3", (0.0, 0.0, 1.95), (27.4, 27.4, 0.85), M["sandstone"], C)

    # Grand ceremonial staircases on all 4 cardinal directions
    for side, dx, dy in (("S", 0.0, -16.8), ("N", 0.0, 16.8), ("E", 16.8, 0.0), ("W", -16.8, 0.0)):
        for s in range(6):
            step_z = 0.20 + s * 0.36
            offset = (5 - s) * 0.60
            sx = dx + (offset if side == "E" else -offset if side == "W" else 0.0)
            sy = dy + (offset if side == "N" else -offset if side == "S" else 0.0)
            if side in ("S", "N"):
                add_box(f"Temple_Step_{side}_{s}", (sx, sy, step_z), (8.4, 0.70, 0.36), M["marble"], C)
            else:
                add_box(f"Temple_Step_{side}_{s}", (sx, sy, step_z), (0.70, 8.4, 0.36), M["marble"], C)

    # Corner glowing sacred flame braziers (Diya pillars)
    for bx in (-12.4, 12.4):
        for by in (-12.4, 12.4):
            add_cyl(f"Temple_DiyaPillar_{bx}_{by}", (bx, by, 3.4), 0.60, 2.4, M["sandstone_dk"], C, segs=12)
            add_frustum(f"Temple_DiyaBowl_{bx}_{by}", (bx, by, 4.75), 0.50, 0.98, 0.48, M["gold"], C, segs=12)
            add_cone(f"Temple_Flame_{bx}_{by}", (bx, by, 5.5), 0.42, 1.2, M["flame"], C, segs=10)
            add_point_light(f"Temple_FlameLight_{bx}_{by}", (bx, by, 6.0), 420.0, (1.0, 0.64, 0.22), C, radius=0.5)

    # ---- PILLARED MANDAPA (South Entrance Hall) ----
    mandapa_y = -7.6
    add_box("Temple_Mandapa_Floor", (0.0, mandapa_y, 2.55), (15.0, 9.4, 0.45), M["marble"], C)
    for px in (-6.2, -2.5, 2.5, 6.2):
        for py in (-11.2, -7.6, -4.0):
            if abs(px) < 3.0 and py == -7.6:
                continue
            add_box(f"Mandapa_PBase_{px}_{py}", (px, py, 3.05), (1.05, 1.05, 0.60), M["sandstone_dk"], C)
            add_cyl(f"Mandapa_Col_{px}_{py}",   (px, py, 5.85), 0.40, 5.1, M["sandstone"], C, segs=12)
            add_box(f"Mandapa_PCap_{px}_{py}",  (px, py, 8.55), (1.15, 1.15, 0.48), M["gold"], C)

    add_box("Mandapa_Roof_Base", (0.0, mandapa_y, 9.2), (16.0, 10.4, 0.90), M["sandstone"], C)
    for tier in range(5):
        w = 14.0 - tier * 2.1
        d = 9.0 - tier * 1.4
        tz = 10.1 + tier * 0.78
        add_box(f"Mandapa_Tier_{tier}", (0.0, mandapa_y, tz), (w, d, 0.70),
                M["sandstone"] if tier % 2 == 0 else M["sandstone_dk"], C)
    add_sphere("Mandapa_Kalasha", (0.0, mandapa_y, 14.2), 0.62, M["gold_glow"], C, subdiv=2, scale_xyz=(1, 1, 1.3), smooth=True)

    # ---- MONUMENTAL GARBHAGRIHA & NAGARA SHIKHARA ----
    sy = 3.0
    add_box("Temple_Sanctum_Base", (0.0, sy, 4.8), (15.8, 15.8, 4.8), M["sandstone"], C)
    add_box("Temple_Ratha_EW", (0.0, sy, 5.2), (17.2, 9.6, 5.4), M["sandstone_dk"], C)
    add_box("Temple_Ratha_NS", (0.0, sy, 5.2), (9.6, 17.2, 5.4), M["sandstone_dk"], C)
    add_box("Temple_Sanctum_Mid", (0.0, sy, 8.6), (14.8, 14.8, 2.8), M["sandstone"], C)
    add_box("Temple_Door_Frame", (0.0, sy - 7.9, 5.2), (4.6, 0.6, 5.4), M["gold"], C)
    add_box("Temple_Door_Glow",  (0.0, sy - 7.8, 5.0), (3.5, 0.4, 4.5), M["warm_led"], C)

    num_tiers = 15
    z_cursor = 10.0
    for i in range(num_tiers):
        t = i / (num_tiers - 1)
        scale_xy = 14.2 * (1.0 - 0.68 * (t ** 1.35))
        tier_h = 1.38 - 0.20 * t
        m_tier = M["sandstone"] if i % 2 == 0 else M["sandstone_dk"]
        add_box(f"Shikhara_Core_{i}", (0.0, sy, z_cursor + tier_h * 0.5), (scale_xy, scale_xy, tier_h), m_tier, C)
        rib_w = scale_xy * 0.56
        rib_l = scale_xy * 1.12
        add_box(f"Shikhara_RibX_{i}", (0.0, sy, z_cursor + tier_h * 0.5), (rib_l, rib_w, tier_h * 0.88), M["sandstone"], C)
        add_box(f"Shikhara_RibY_{i}", (0.0, sy, z_cursor + tier_h * 0.5), (rib_w, rib_l, tier_h * 0.88), M["sandstone"], C)
        if i % 3 == 0:
            add_box(f"Shikhara_GoldBand_{i}", (0.0, sy, z_cursor + tier_h * 0.92),
                    (scale_xy * 1.04, scale_xy * 1.04, 0.16), M["gold"], C)
        z_cursor += tier_h

    # 4 Corner Urushringa Mini-Spires
    for ux in (-6.4, 6.4):
        for uy in (sy - 6.4, sy + 6.4):
            uz = 10.0
            for j in range(6):
                ft = j / 5.0
                sw = 3.8 * (1.0 - 0.62 * (ft ** 1.2))
                add_box(f"Urushringa_{ux}_{uy}_{j}", (ux, uy, uz + 0.60), (sw, sw, 1.15),
                        M["sandstone"] if j % 2 == 0 else M["sandstone_dk"], C)
                uz += 1.15
            add_sphere(f"Urushringa_Kalash_{ux}_{uy}", (ux, uy, uz + 0.50), 0.50, M["gold_glow"], C, subdiv=2, smooth=True)

    # Crown: Amalaka + Golden Kalasha + Saffron Flag
    add_cyl("Temple_Neck",    (0.0, sy, z_cursor + 0.50), 2.3, 1.0, M["sandstone_dk"], C, segs=20)
    add_cyl("Temple_Amalaka", (0.0, sy, z_cursor + 1.50), 3.15, 1.05, M["gold"], C, segs=24)
    add_sphere("Temple_Kalasha_Base", (0.0, sy, z_cursor + 2.85), 1.28, M["gold_glow"], C, subdiv=2, scale_xyz=(1, 1, 1.3), smooth=True)
    add_cone("Temple_Kalasha_Tip",    (0.0, sy, z_cursor + 4.85), 0.48, 2.2, M["gold_glow"], C, segs=16)

    pole_top = z_cursor + 8.8
    add_cyl("Temple_FlagPole", (0.0, sy, z_cursor + 6.8), 0.12, 5.2, M["gold"], C, segs=8)
    fme = bpy.data.meshes.new("Temple_Flag_Mesh")
    fbm = bmesh.new()
    v1 = fbm.verts.new((0.0, sy, pole_top))
    v2 = fbm.verts.new((0.0, sy, pole_top - 2.5))
    v3 = fbm.verts.new((5.2, sy + 0.35, pole_top - 1.0))
    fbm.faces.new((v1, v2, v3))
    fbm.to_mesh(fme)
    fbm.free()
    fme.materials.append(M["saffron"])
    link_obj(bpy.data.objects.new("Temple_Saffron_Flag", fme), C)

    # ---- PROMINENT ILLUMINATED TEMPLE SLOGAN PLAQUE: "Jay Ram" / "জয় রাম" ----
    plq_y = -12.95
    plq_z = 10.75
    add_box("Temple_Slogan_Frame", (0.0, plq_y + 0.10, plq_z), (12.0, 0.48, 3.80), M["gold"], C)
    add_box("Temple_Slogan_Board", (0.0, plq_y - 0.08, plq_z), (11.3, 0.28, 3.25), M["temple_plq"], C)
    add_box("Temple_Slogan_LED_T", (0.0, plq_y - 0.24, plq_z + 1.68), (11.5, 0.10, 0.12), M["warm_led"], C)
    add_box("Temple_Slogan_LED_B", (0.0, plq_y - 0.24, plq_z - 1.68), (11.5, 0.10, 0.12), M["warm_led"], C)

    add_text(
        "Temple_Slogan_EN", "Jay Ram",
        (0.0, plq_y - 0.32, plq_z + 0.68), 1.35, M["gold_glow"], C,
        font=font_en, rot=(radians(90), 0, 0), extrude=0.08, bevel=0.018
    )
    add_text(
        "Temple_Slogan_BN", "জয় রাম",
        (0.0, plq_y - 0.32, plq_z - 0.72), 1.40, M["sign_white"], C,
        font=font_bn, rot=(radians(90), 0, 0), extrude=0.07, bevel=0.015
    )

    # Clean warm devotional POINT uplights (no giant viewport spot-cone wires!)
    add_point_light("Temple_Slogan_Light", (0.0, plq_y - 2.4, plq_z - 0.6), 650.0, (1.0, 0.86, 0.54), C, radius=0.6)
    for lx, ly in ((-11.0, -4.0), (11.0, -4.0), (-11.0, 12.0), (11.0, 12.0)):
        add_point_light(f"Temple_Glow_{lx}_{ly}", (lx, ly, 15.0), 1200.0, (1.0, 0.78, 0.44), C, radius=1.2)

# ==============================================================================
# 8. EXPANDED MARKET DISTRICT — ALL 8 SHOPS WITH LARGE BILINGUAL SIGNS
# ==============================================================================
def add_person(name, loc, shirt_mat, M, col_name):
    x, y, z = loc
    add_box(f"{name}_LegL", (x - 0.14, y, z + 0.40), (0.18, 0.18, 0.80), M["pants"], col_name)
    add_box(f"{name}_LegR", (x + 0.14, y, z + 0.40), (0.18, 0.18, 0.80), M["pants"], col_name)
    add_box(f"{name}_Torso", (x, y, z + 1.12), (0.50, 0.28, 0.66), shirt_mat, col_name)
    add_sphere(f"{name}_Head", (x, y, z + 1.66), 0.20, M["skin"], col_name, subdiv=1)

def build_market_district(M, font_bn, font_en):
    C = "03_Market_District"
    shirt_palette = [M["awning_red"], M["awning_blu"], M["awning_grn"], M["awning_org"], M["awning_pnk"], M["awning_yel"]]

    # ---- FLAGSHIP SHOP: Ramrup Satpati Market / রামরূপ সাতপতি বাজার ----
    # Positioned generously on North side of Market Boulevard (Y = -51.0), facing South (-Y)
    fx, fy = -28.0, -51.0
    add_box("RSM_Floor",     (fx, fy, 0.18),       (14.0, 7.6, 0.36), M["sidewalk"], C)
    add_box("RSM_BackWall",  (fx, fy + 3.65, 2.7), (14.0, 0.34, 5.1), M["wall_cream"], C)
    add_box("RSM_LeftWall",  (fx - 6.85, fy, 2.7), (0.34, 7.6, 5.1),  M["wall_cream"], C)
    add_box("RSM_RightWall", (fx + 6.85, fy, 2.7), (0.34, 7.6, 5.1),  M["wall_cream"], C)
    add_box("RSM_Roof",      (fx, fy, 5.40),       (14.8, 8.4, 0.45), M["wood"], C)

    # Red & white striped awning
    for i in range(14):
        ax = fx - 6.5 + i * 1.0
        am = M["awning_red"] if i % 2 == 0 else M["awning_wht"]
        add_box(f"RSM_Awning_{i}", (ax, fy - 4.4, 4.75), (1.0, 2.4, 0.15), am, C, rot=(radians(18), 0, 0))

    # Large crisp wooden bolted bilingual signboard
    add_box("RSM_SignFrame", (fx, fy - 3.65, 7.15), (13.4, 0.42, 3.05), M["gold"], C)
    add_box("RSM_SignBoard", (fx, fy - 3.78, 7.15), (12.9, 0.26, 2.70), M["wood"], C)
    for bx in (-6.0, -2.0, 2.0, 6.0):
        for bz in (6.05, 8.25):
            add_cyl(f"RSM_Bolt_{bx}_{bz}", (fx + bx, fy - 3.94, bz), 0.10, 0.14,
                    M["metal_dark"], C, segs=8, rot=(radians(90), 0, 0))

    add_text("RSM_Text_EN", "Ramrup Satpati Market", (fx, fy - 3.98, 7.72), 0.92, M["gold_glow"], C,
             font=font_en, rot=(radians(90), 0, 0), extrude=0.06, bevel=0.012)
    add_text("RSM_Text_BN", "রামরূপ সাতপতি বাজার", (fx, fy - 3.98, 6.55), 0.94, M["sign_white"], C,
             font=font_bn, rot=(radians(90), 0, 0), extrude=0.05, bevel=0.010)

    # Fruit stalls & colorful fruits
    fruit_mats = [M["apple"], M["orange"], M["banana"], M["grape"]]
    for idx, sx in enumerate((fx - 4.2, fx - 1.4, fx + 1.4, fx + 4.2)):
        add_box(f"RSM_Stall_{idx}", (sx, fy - 1.0, 0.85), (2.2, 1.4, 1.25), M["wood"], C)
        for fi in range(6):
            add_sphere(f"RSM_Fruit_{idx}_{fi}",
                       (sx - 0.65 + (fi % 3) * 0.65, fy - 1.2 + (fi // 3) * 0.52, 1.62),
                       0.21, fruit_mats[idx], C, subdiv=1)

    # Blue Neon "Rএস" circular logo stand beside the market
    lx, ly = fx + 8.8, fy - 2.2
    add_cyl("RSM_LogoPole",   (lx, ly, 1.7), 0.16, 3.4, M["metal_dark"], C, segs=10)
    add_cyl("RSM_LogoDisc",   (lx, ly, 3.9), 1.60, 0.28, M["neon_back"], C, segs=24, rot=(radians(90), 0, 0))
    add_torus("RSM_NeonRing", (lx, ly - 0.16, 3.9), 1.48, 0.09, M["neon_blue"], C, rot=(radians(90), 0, 0))
    add_text("RSM_NeonTxt", "Rএস", (lx, ly - 0.22, 3.9), 0.92, M["neon_blue"], C,
             font=font_bn, rot=(radians(90), 0, 0), extrude=0.04, bevel=0.01)

    # Mailbox & shoppers
    add_cyl("RSM_MailPost", (fx + 7.5, fy - 4.3, 0.70), 0.09, 1.4, M["metal_dark"], C, segs=8)
    add_box("RSM_MailBox",  (fx + 7.5, fy - 4.3, 1.45), (0.50, 0.72, 0.50), M["awning_red"], C)
    for pi_idx, px in enumerate((fx - 4.2, fx - 1.4, fx + 1.6, fx + 4.0)):
        add_person(f"RSM_Shopper_{pi_idx}", (px, fy - 3.0, 0.34), shirt_palette[pi_idx % len(shirt_palette)], M, C)

    # ---- 7 ADDITIONAL WELL-SPACED SHOPS — ALL WITH LARGE ENGLISH + BANGLA SIGNBOARDS ----
    def build_bilingual_shop(name, cx, cy, w, d, h, wall_mat, awning_mat,
                             text_en, text_bn, sign_col, facing_south=True,
                             two_story=False, cafe_patio=False):
        rot_z = 0.0 if facing_south else pi
        front_dir = -1.0 if facing_south else 1.0

        # Paved shop forecourt
        add_box(f"{name}_Pad",  (cx, cy, 0.10), (w + 3.0, d + 3.0, 0.20), M["sidewalk"], C)
        add_box(f"{name}_Body", (cx, cy, h * 0.5 + 0.15), (w, d, h), wall_mat, C)
        add_box(f"{name}_Roof", (cx, cy, h + 0.40), (w + 0.6, d + 0.6, 0.50), M["concrete_dk"], C)

        # Storefront window & door
        wy = cy + front_dir * (d * 0.5 + 0.05)
        add_box(f"{name}_Window", (cx - w * 0.16, wy, 2.05), (w * 0.52, 0.12, 2.4), M["win_warm"], C)
        add_box(f"{name}_Door",   (cx + w * 0.28, wy, 1.60), (1.50, 0.14, 2.8), M["wood"], C)
        if two_story:
            for wx in (-w * 0.30, 0.0, w * 0.30):
                add_box(f"{name}_UpWin_{wx}", (cx + wx, wy, 6.2), (2.0, 0.12, 2.1), M["win_cool"], C)

        # Striped awning
        n_stripes = max(8, int(w))
        sw = w / n_stripes
        for i in range(n_stripes):
            ax = cx - w * 0.5 + (i + 0.5) * sw
            am = awning_mat if i % 2 == 0 else M["awning_wht"]
            add_box(f"{name}_Awn_{i}", (ax, cy + front_dir * (d * 0.5 + 1.0), 3.85),
                    (sw, 2.0, 0.14), am, C, rot=(radians(18 * -front_dir), 0, 0))

        # LARGE HIGH-CONTRAST BILINGUAL SIGNBOARD (English + Bangla!)
        # Mounted cleanly on top of the front facade (and double-sided if facing North so aerial views also read it!)
        sy_pos = cy + front_dir * (d * 0.5 + 0.12)
        sz_pos = h + 2.05
        board_w = w * 0.96
        board_h = 2.85
        add_box(f"{name}_SignFrame", (cx, sy_pos, sz_pos), (board_w + 0.45, 0.42, board_h + 0.35), M["gold"], C)
        add_box(f"{name}_SignBg",    (cx, sy_pos + front_dir * 0.14, sz_pos), (board_w, 0.24, board_h), M["plaque_bg"], C)

        # Primary face text (facing the Market Boulevard)
        tx_y = sy_pos + front_dir * 0.30
        add_text(f"{name}_TxtEN", text_en, (cx, tx_y, sz_pos + 0.62), 0.88, sign_col, C,
                 font=font_en, rot=(radians(90), 0, rot_z), extrude=0.05, bevel=0.010)
        add_text(f"{name}_TxtBN", text_bn, (cx, tx_y, sz_pos - 0.62), 0.92, M["sign_white"], C,
                 font=font_bn, rot=(radians(90), 0, rot_z), extrude=0.05, bevel=0.010)

        # For South-row shops (facing North), ALSO put the bilingual sign on the South back side
        # so from the Entrance / Overview camera looking North, you NEVER see blank shop backs!
        if not facing_south:
            add_box(f"{name}_SignBgS", (cx, sy_pos - 0.18, sz_pos), (board_w, 0.22, board_h), M["plaque_bg"], C)
            add_text(f"{name}_TxtEN_S", text_en, (cx, sy_pos - 0.34, sz_pos + 0.62), 0.88, sign_col, C,
                     font=font_en, rot=(radians(90), 0, 0), extrude=0.05, bevel=0.010)
            add_text(f"{name}_TxtBN_S", text_bn, (cx, sy_pos - 0.34, sz_pos - 0.62), 0.92, M["sign_white"], C,
                     font=font_bn, rot=(radians(90), 0, 0), extrude=0.05, bevel=0.010)

        if cafe_patio:
            for tx in (cx - 3.2, cx + 3.2):
                ty = cy + front_dir * (d * 0.5 + 3.2)
                add_cyl(f"{name}_Tbl_{tx}",  (tx, ty, 0.48), 0.78, 0.96, M["wood_light"], C, segs=12)
                add_cyl(f"{name}_UmbP_{tx}", (tx, ty, 1.65), 0.07, 2.4, M["metal_dark"], C, segs=8)
                add_cone(f"{name}_Umb_{tx}", (tx, ty, 2.95), 1.55, 0.62, awning_mat, C, segs=10)

    # North row along Market Boulevard (Y = -51.0, well-spaced ~26-28m apart!)
    build_bilingual_shop("Shop_Sweets",  -56.0, -51.0, 12.2, 7.6, 5.4, M["wall_peach"], M["awning_org"],
                         "Mishti & Sweets", "মিষ্টি ঘর", M["gold_glow"], True)
    build_bilingual_shop("Shop_Cafe",     28.0, -51.0, 12.6, 7.6, 5.4, M["wall_terra"], M["awning_grn"],
                         "Ramrup Chai Cafe", "রামরূপ চায়ের দোকান", M["warm_led"], True, cafe_patio=True)
    build_bilingual_shop("Shop_BookTech", 56.0, -51.0, 13.0, 8.0, 8.4, M["wall_blue"],  M["awning_blu"],
                         "Books & Tech", "বই ও প্রযুক্তি", M["cyan_led"], True, two_story=True)

    # South row along Market Boulevard (Y = -82.0, double-sided signs so always readable!)
    build_bilingual_shop("Shop_Silk",    -56.0, -82.0, 12.2, 7.6, 5.6, M["wall_lav"],   M["awning_pnk"],
                         "Silk & Sarees", "সিল্ক ও শাড়ি", M["pink_led"], False)
    build_bilingual_shop("Shop_Flowers", -28.0, -82.0, 12.0, 7.4, 5.0, M["wall_cream"], M["awning_yel"],
                         "Flower Market", "ফুলের বাজার", M["gold_glow"], False)
    build_bilingual_shop("Shop_Bakery",   28.0, -82.0, 12.4, 7.6, 5.4, M["wall_mint"],  M["awning_pnk"],
                         "Sweet Bakery", "বেকারি ও কেক", M["warm_led"], False)
    build_bilingual_shop("Shop_Pharmacy", 56.0, -82.0, 12.6, 7.6, 8.0, M["wall_cream"], M["awning_grn"],
                         "City Pharmacy", "সিটি ফার্মেসি", M["green_led"], False, two_story=True)

    # Pedestrians strolling along the wide market sidewalks
    for i, (px, py) in enumerate([(-50, -58.8), (-22, -58.8), (22, -58.8), (50, -58.8), (-34, -73.2), (34, -73.2)]):
        add_person(f"Pedestrian_{i}", (px, py, 0.22), shirt_palette[i % len(shirt_palette)], M, C)

# ==============================================================================
# 9. SPACIOUS SKYSCRAPER DOWNTOWN DISTRICT (NORTH-WEST QUADRANT)
# ==============================================================================
def build_skyscrapers(M):
    C = "04_Skyscraper_Downtown"

    # Spacious paved downtown blocks separated by wide avenues
    add_box("Downtown_Block_SE", (-44.0, 44.0, 0.08), (48.0, 54.0, 0.16), M["sidewalk"], C)
    add_box("Downtown_Block_SW", (-108.0, 44.0, 0.08), (48.0, 54.0, 0.16), M["sidewalk"], C)
    add_box("Downtown_Block_NE", (-44.0, 108.0, 0.08), (48.0, 46.0, 0.16), M["sidewalk"], C)
    add_box("Downtown_Block_NW", (-108.0, 108.0, 0.08), (48.0, 46.0, 0.16), M["sidewalk"], C)

    towers = [
        ("Tower_Apex",      -36.0,  46.0, 13.0, 13.0, 56.0, M["glass_blue"],  M["win_warm"], "spire"),
        ("Tower_Corner",    -56.0,  34.0, 11.0, 11.0, 32.0, M["glass_teal"],  M["win_cool"], "crown"),
        ("Tower_Plinth",    -56.0,  58.0, 11.5, 11.5, 28.0, M["concrete_dk"], M["win_warm"], "flat"),
        ("Tower_SkyTwinA",  -34.0, 104.0, 11.0, 11.0, 46.0, M["glass_teal"],  M["win_cool"], "crown"),
        ("Tower_SkyTwinB",  -52.0, 104.0, 11.0, 11.0, 44.0, M["glass_teal"],  M["win_cool"], "crown"),
        ("Tower_Setback",   -42.0, 124.0, 13.5, 11.5, 38.0, M["concrete"],    M["win_warm"], "setback"),
        ("Tower_Heli",      -96.0,  38.0, 13.5, 13.5, 44.0, M["glass_dark"],  M["win_warm"], "helipad"),
        ("Tower_Emerald",  -118.0,  48.0, 11.5, 11.5, 34.0, M["glass_teal"],  M["win_cool"], "flat"),
        ("Tower_Obsidian",  -98.0,  60.0, 12.5, 12.5, 52.0, M["glass_blue"],  M["win_cool"], "spire"),
        ("Tower_MidtownA", -120.0,  98.0, 11.0, 12.0, 30.0, M["concrete"],    M["win_warm"], "setback"),
        ("Tower_MidtownB",  -96.0, 108.0, 12.0, 12.0, 38.0, M["glass_dark"],  M["win_warm"], "crown"),
        ("Tower_Horizon",  -118.0, 122.0, 12.0, 11.0, 28.0, M["glass_blue"],  M["win_warm"], "flat"),
    ]

    for name, x, y, w, d, h, fmat, wmat, style in towers:
        add_box(f"{name}_Podium", (x, y, 2.6), (w + 1.6, d + 1.6, 5.2), M["concrete_dk"], C)
        add_box(f"{name}_Shaft", (x, y, h * 0.5), (w, d, h), fmat, C)

        z = 7.0
        band_idx = 0
        while z < h - 2.5:
            if (band_idx + int(abs(x))) % 3 != 0:
                add_box(f"{name}_Win_{band_idx}", (x, y, z), (w + 0.18, d + 0.18, 1.3), wmat, C)
            z += 4.2
            band_idx += 1

        if style == "spire":
            add_box(f"{name}_Tier1", (x, y, h + 2.8), (w * 0.68, d * 0.68, 5.6), M["glass_dark"], C)
            add_cyl(f"{name}_Spire", (x, y, h + 10.5), 0.30, 11.0, M["metal_white"], C, segs=8)
            add_sphere(f"{name}_Beacon", (x, y, h + 16.2), 0.42, M["pink_led"], C, subdiv=1)
        elif style == "crown":
            add_box(f"{name}_Crown", (x, y, h + 0.65), (w + 0.35, d + 0.35, 1.3), M["concrete_dk"], C)
            add_box(f"{name}_CrownLED", (x, y, h + 1.40), (w + 0.42, d + 0.42, 0.25), M["cyan_led"], C)
        elif style == "setback":
            add_box(f"{name}_Step1", (x, y, h + 3.5), (w * 0.72, d * 0.72, 7.0), fmat, C)
            add_box(f"{name}_Step2", (x, y, h + 8.8), (w * 0.44, d * 0.44, 3.6), M["concrete_dk"], C)
        elif style == "helipad":
            add_cyl(f"{name}_HeliPad", (x, y, h + 0.24), w * 0.42, 0.40, M["asphalt"], C, segs=24)
            add_torus(f"{name}_HeliRing", (x, y, h + 0.48), w * 0.34, 0.14, M["warm_led"], C, major_segs=24, minor_segs=6)
            add_text(f"{name}_HeliH", "H", (x, y, h + 0.50), 4.2, M["white_line"], C, rot=(0, 0, 0), extrude=0.04, bevel=0.0)

    # Skybridge connecting SkyTwinA and SkyTwinB
    add_box("Tower_Skybridge", (-43.0, 104.0, 28.0), (8.0, 3.6, 3.2), M["win_cool"], C)

# ==============================================================================
# 10. EXPANDED FOREST & WILDLIFE SANCTUARY (NORTH-EAST QUADRANT)
# ==============================================================================
def add_elephant(name, loc, rot_z, M, col_name):
    x, y, z = loc
    cz, sz = cos(rot_z), sin(rot_z)
    def off(lx, ly, lz):
        return (x + lx * cz - ly * sz, y + lx * sz + ly * cz, z + lz)
    add_box(f"{name}_Body", off(0, 0, 2.0), (1.9, 3.4, 1.85), M["elephant"], col_name, rot=(0, 0, rot_z))
    add_sphere(f"{name}_Head", off(0, 1.95, 2.45), 0.95, M["elephant"], col_name, subdiv=1)
    for ex in (-1.05, 1.05):
        add_box(f"{name}_Ear_{ex}", off(ex, 1.75, 2.45), (0.20, 1.05, 1.28), M["elephant"], col_name, rot=(0, 0, rot_z))
    add_cyl(f"{name}_Trunk", off(0, 2.85, 1.55), 0.24, 1.75, M["elephant"], col_name, segs=8, rot=(radians(18), 0, rot_z))
    for tx in (-0.38, 0.38):
        add_cone(f"{name}_Tusk_{tx}", off(tx, 2.80, 1.95), 0.10, 0.95, M["ivory"], col_name, segs=6, rot=(radians(-65), 0, rot_z))
    for lx in (-0.62, 0.62):
        for ly in (-1.05, 1.05):
            add_cyl(f"{name}_Leg_{lx}_{ly}", off(lx, ly, 0.72), 0.30, 1.44, M["elephant"], col_name, segs=8)

def add_deer(name, loc, rot_z, M, col_name):
    x, y, z = loc
    cz, sz = cos(rot_z), sin(rot_z)
    def off(lx, ly, lz):
        return (x + lx * cz - ly * sz, y + lx * sz + ly * cz, z + lz)
    add_box(f"{name}_Body", off(0, 0, 1.25), (0.68, 1.60, 0.68), M["deer"], col_name, rot=(0, 0, rot_z))
    add_cyl(f"{name}_Neck", off(0, 0.80, 1.78), 0.18, 0.80, M["deer"], col_name, segs=6, rot=(radians(-20), 0, rot_z))
    add_box(f"{name}_Head", off(0, 1.08, 2.18), (0.32, 0.58, 0.32), M["deer"], col_name, rot=(0, 0, rot_z))
    for lx in (-0.24, 0.24):
        for ly in (-0.55, 0.55):
            add_cyl(f"{name}_Leg_{lx}_{ly}", off(lx, ly, 0.52), 0.09, 1.04, M["deer"], col_name, segs=6)

def add_tiger(name, loc, rot_z, M, col_name):
    x, y, z = loc
    cz, sz = cos(rot_z), sin(rot_z)
    def off(lx, ly, lz):
        return (x + lx * cz - ly * sz, y + lx * sz + ly * cz, z + lz)
    add_box(f"{name}_Body", off(0, 0, 0.95), (0.76, 2.05, 0.72), M["tiger"], col_name, rot=(0, 0, rot_z))
    add_sphere(f"{name}_Head", off(0, 1.22, 1.18), 0.38, M["tiger"], col_name, subdiv=1)
    for sy_off in (-0.50, 0.0, 0.50):
        add_box(f"{name}_Str_{sy_off}", off(0, sy_off, 0.97), (0.80, 0.16, 0.74), M["metal_dark"], col_name, rot=(0, 0, rot_z))
    for lx in (-0.26, 0.26):
        for ly in (-0.72, 0.72):
            add_cyl(f"{name}_Leg_{lx}_{ly}", off(lx, ly, 0.38), 0.12, 0.76, M["tiger"], col_name, segs=6)

def build_forest_sanctuary(M, font_bn, font_en):
    C = "05_Forest_Wildlife_Sanctuary"

    # Expansive lush forest reserve (X: 22..86, Y: 22..134)
    add_box("Sanctuary_Turf", (54.0, 78.0, 0.12), (64.0, 112.0, 0.24), M["forest_turf"], C)

    # Large Sparkling Forest Pond at (58, 72)
    add_cyl("Sanctuary_Pond", (58.0, 72.0, 0.22), 11.5, 0.14, M["pond"], C, segs=32)
    for i in range(14):
        ang = 2.0 * pi * i / 14.0 + 0.3
        rx = 58.0 + 11.8 * cos(ang)
        ry = 72.0 + 11.8 * sin(ang)
        add_sphere(f"Pond_Rock_{i}", (rx, ry, 0.65), random.uniform(0.75, 1.55), M["rock"], C, subdiv=1, scale_xyz=(1.2, 1.0, 0.65))

    # Bilingual Wooden Sanctuary Entrance Arch & Sign at (46, 23.0)
    for sx in (40.5, 51.5):
        add_cyl(f"SancGate_Post_{sx}", (sx, 23.0, 3.2), 0.34, 6.4, M["wood"], C, segs=8)
    add_box("SancGate_Beam", (46.0, 23.0, 6.2), (12.4, 0.55, 0.75), M["wood"], C)
    add_box("SancGate_Sign", (46.0, 22.6, 7.25), (11.2, 0.28, 2.35), M["plaque_bg"], C)
    add_text("SancGate_TxtEN", "Wildlife Sanctuary", (46.0, 22.42, 7.75), 0.80, M["gold_glow"], C,
             font=font_en, rot=(radians(90), 0, 0), extrude=0.05, bevel=0.01)
    add_text("SancGate_TxtBN", "বন্যপ্রাণী অভয়ারণ্য", (46.0, 22.42, 6.72), 0.82, M["sign_white"], C,
             font=font_bn, rot=(radians(90), 0, 0), extrude=0.04, bevel=0.008)

    # Rustic perimeter fencing
    for fx in range(24, 86, 5):
        if 39 <= fx <= 53:
            continue
        add_cyl(f"Fence_SP_{fx}", (float(fx), 23.0, 0.80), 0.12, 1.6, M["wood"], C, segs=6)
        add_box(f"Fence_SR_{fx}", (fx + 2.5, 23.0, 1.15), (5.0, 0.10, 0.16), M["wood_light"], C)
    for fy in range(26, 132, 5):
        add_cyl(f"Fence_WP_{fy}", (22.5, float(fy), 0.80), 0.12, 1.6, M["wood"], C, segs=6)
        add_box(f"Fence_WR_{fy}", (22.5, fy + 2.5, 1.15), (0.10, 5.0, 0.16), M["wood_light"], C)

    # Wooden Ranger Watchtower at (32.0, 96.0)
    wx, wy = 32.0, 96.0
    for lx in (-1.8, 1.8):
        for ly in (-1.8, 1.8):
            add_cyl(f"Watch_Leg_{lx}_{ly}", (wx + lx, wy + ly, 5.0), 0.22, 10.0, M["wood"], C, segs=8)
    add_box("Watch_Deck", (wx, wy, 10.0), (5.2, 5.2, 0.40), M["wood_light"], C)
    add_box("Watch_Rail", (wx, wy, 10.9), (5.0, 5.0, 0.18), M["wood"], C)
    add_cone("Watch_Roof", (wx, wy, 13.4), 4.0, 2.4, M["awning_grn"], C, segs=4, rot=(0, 0, radians(45)))

    # Winding dirt nature trail
    for i, (tx, ty) in enumerate([(46, 30), (47, 40), (44, 50), (42, 60), (44, 72), (46, 84), (39, 94)]):
        add_cyl(f"Trail_{i}", (tx, ty, 0.25), 2.4, 0.06, M["dirt_trail"], C, segs=12)

    # 125 Dense Varied Forest Trees
    tree_count = 0
    for _ in range(240):
        if tree_count >= 125:
            break
        tx = random.uniform(25.0, 83.0)
        ty = random.uniform(26.0, 130.0)
        if math.hypot(tx - 58.0, ty - 72.0) < 15.5:
            continue
        if math.hypot(tx - 32.0, ty - 96.0) < 6.5:
            continue
        if math.hypot(tx - 46.0, ty - 42.0) < 9.5:
            continue
        kind = "pine" if random.random() < 0.55 else "broadleaf"
        sc = random.uniform(1.15, 2.05)
        add_tree(f"ForestTree_{tree_count}", tx, ty, sc, kind, M, C)
        tree_count += 1

    # Wildlife!
    add_elephant("Elephant_1", (48.0, 56.0, 0.24), radians(35), M, C)
    add_elephant("Elephant_2", (69.0, 58.0, 0.24), radians(-45), M, C)
    add_elephant("Elephant_3", (62.0, 88.0, 0.24), radians(160), M, C)

    for idx, (dx, dy, dr) in enumerate([
        (41.0, 38.0, 0.4), (45.0, 42.0, -0.8), (49.0, 39.0, 1.2),
        (43.0, 46.0, -0.3), (66.0, 44.0, 2.1), (72.0, 82.0, -1.5)
    ]):
        add_deer(f"Deer_{idx}", (dx, dy, 0.24), dr, M, C)

    add_tiger("Tiger_1", (46.0, 84.0, 0.24), radians(-25), M, C)
    add_tiger("Tiger_2", (73.0, 68.0, 0.24), radians(120), M, C)

# ==============================================================================
# 11. DEDICATED AMUSEMENT PARK & GIANT FERRIS WHEEL (WEST QUADRANT)
# ==============================================================================
def build_amusement_park(M, font_bn, font_en):
    C = "06_Amusement_Park"

    # Dedicated spacious Amusement Park Plaza (X: -136..-80, Y: -108..-20)
    add_box("Amuse_Plaza", (-108.0, -64.0, 0.12), (56.0, 88.0, 0.24), M["sidewalk"], C)

    # Bilingual Park Entrance Arch facing East at (-81.0, -66.0)
    for sy in (-71.5, -60.5):
        add_cyl(f"ParkArch_P_{sy}", (-81.0, sy, 3.8), 0.42, 7.6, M["awning_red"], C, segs=12)
    add_box("ParkArch_Top", (-81.0, -66.0, 8.2), (0.9, 12.6, 2.6), M["plaque_bg"], C)
    add_text("ParkArch_TxtEN", "FUN PARK", (-80.4, -66.0, 8.75), 0.90, M["gold_glow"], C,
             font=font_en, rot=(radians(90), 0, radians(90)), extrude=0.05, bevel=0.01)
    add_text("ParkArch_TxtBN", "বিনোদন পার্ক", (-80.4, -66.0, 7.65), 0.90, M["sign_white"], C,
             font=font_bn, rot=(radians(90), 0, radians(90)), extrude=0.05, bevel=0.01)

    # ---- GIANT ILLUMINATED FERRIS WHEEL centered at (-104.0, -44.0) ----
    fx, fy = -104.0, -44.0
    hub_z = 21.5
    wheel_r = 16.0

    for dx in (-2.8, 2.8):
        for dy_leg in (-8.5, 8.5):
            p1 = Vector((fx + dx, fy + dy_leg, 0.2))
            p2 = Vector((fx + dx, fy, hub_z))
            mid = (p1 + p2) * 0.5
            vec = p2 - p1
            add_cyl(f"Ferris_Leg_{dx}_{dy_leg}", mid, 0.44, vec.length, M["metal_white"], C,
                    segs=10, rot=vec.to_track_quat('Z', 'Y').to_euler())

    add_cyl("Ferris_Axle", (fx, fy, hub_z), 0.90, 6.4, M["gold"], C, segs=16, rot=(0, radians(90), 0))
    add_sphere("Ferris_Hub_L", (fx - 3.3, fy, hub_z), 1.30, M["pink_led"], C, subdiv=2)
    add_sphere("Ferris_Hub_R", (fx + 3.3, fy, hub_z), 1.30, M["pink_led"], C, subdiv=2)

    wheel_rot = (0, radians(90), 0)
    for rx in (-1.6, 1.6):
        add_torus(f"Ferris_RimOut_{rx}", (fx + rx, fy, hub_z), wheel_r, 0.30, M["metal_white"], C, major_segs=40, minor_segs=8, rot=wheel_rot)
        add_torus(f"Ferris_RimIn_{rx}",  (fx + rx, fy, hub_z), wheel_r * 0.65, 0.20, M["cyan_led"], C, major_segs=36, minor_segs=6, rot=wheel_rot)
    add_torus("Ferris_RimLED_Outer", (fx, fy, hub_z), wheel_r + 0.38, 0.16, M["gold_glow"], C, major_segs=40, minor_segs=6, rot=wheel_rot)

    cabin_mats = [M["awning_red"], M["awning_blu"], M["awning_yel"], M["awning_grn"], M["awning_pnk"], M["awning_org"]]
    n_cabins = 16
    for i in range(n_cabins):
        ang = 2.0 * pi * i / n_cabins
        cy = fy + wheel_r * cos(ang)
        cz = hub_z + wheel_r * sin(ang)
        for rx in (-1.6, 1.6):
            p1 = Vector((fx + rx, fy, hub_z))
            p2 = Vector((fx + rx, cy, cz))
            mid = (p1 + p2) * 0.5
            vec = p2 - p1
            add_cyl(f"Ferris_Spoke_{i}_{rx}", mid, 0.12, vec.length, M["metal_white"], C,
                    segs=6, rot=vec.to_track_quat('Z', 'Y').to_euler())
        add_cyl(f"Ferris_Bar_{i}", (fx, cy, cz), 0.10, 3.3, M["metal_dark"], C, segs=6, rot=(0, radians(90), 0))
        cm = cabin_mats[i % len(cabin_mats)]
        add_box(f"Ferris_Cabin_{i}", (fx, cy, cz - 1.3), (2.2, 1.8, 1.8), cm, C)
        add_box(f"Ferris_CabWin_{i}", (fx, cy, cz - 1.05), (2.26, 1.35, 0.68), M["win_warm"], C)

    add_point_light("Ferris_GlowLight", (fx, fy, hub_z), 2000.0, (1.0, 0.72, 0.88), C, radius=2.0)

    # ---- CLASSIC CAROUSEL PAVILION at (-102.0, -88.0) ----
    cx, cy = -102.0, -88.0
    add_cyl("Carousel_Base", (cx, cy, 0.55), 8.2, 0.90, M["gold"], C, segs=24)
    add_cyl("Carousel_Core", (cx, cy, 3.5),  1.4, 5.6, M["awning_red"], C, segs=16)
    add_cone("Carousel_Roof", (cx, cy, 7.8), 9.0, 3.8, M["awning_pnk"], C, segs=24)
    add_torus("Carousel_LED", (cx, cy, 6.0), 8.6, 0.20, M["warm_led"], C, major_segs=24, minor_segs=6)
    for i in range(10):
        ang = 2.0 * pi * i / 10.0
        px = cx + 5.8 * cos(ang)
        py = cy + 5.8 * sin(ang)
        add_cyl(f"Caro_Pole_{i}", (px, py, 3.4), 0.09, 5.2, M["gold"], C, segs=6)
        add_box(f"Caro_Horse_{i}", (px, py, 2.2 + 0.4 * sin(i * 1.5)), (0.8, 1.7, 0.95),
                cabin_mats[i % len(cabin_mats)], C, rot=(0, 0, ang))

    # ---- ROLLER COASTER LOOP & TRACK at (-124.0, -68.0) ----
    add_torus("Coaster_Loop", (-124.0, -68.0, 9.2), 7.0, 0.34, M["awning_red"], C,
              major_segs=32, minor_segs=8, rot=(radians(90), 0, radians(90)))
    for ly in (-82.0, -76.0, -60.0, -54.0):
        add_cyl(f"Coaster_Pillar_{ly}", (-124.0, ly, 2.8), 0.28, 5.6, M["metal_white"], C, segs=8)
    add_box("Coaster_Rail", (-124.0, -68.0, 2.8), (0.85, 30.0, 0.45), M["awning_red"], C)
    add_box("Coaster_Train", (-124.0, -68.0, 16.0), (1.3, 3.4, 1.0), M["awning_yel"], C)

    # ---- CARNIVAL GAME BOOTHS ----
    for idx, (bx, by, bm) in enumerate([(-88.0, -96.0, M["awning_blu"]), (-88.0, -84.0, M["awning_org"])]):
        add_box(f"Booth_{idx}", (bx, by, 1.9), (4.6, 5.8, 3.6), M["wall_cream"], C)
        add_cone(f"Booth_Roof_{idx}", (bx, by, 4.6), 3.9, 2.0, bm, C, segs=4, rot=(0, 0, radians(45)))

# ==============================================================================
# 12. EXPANDED COASTAL BEACH, OCEAN, PIER, LIGHTHOUSE & BOATS (EAST EDGE)
# ==============================================================================
def add_palm_tree(name, x, y, h, M, col_name):
    lean = random.uniform(-0.22, 0.22)
    for s in range(6):
        t = s / 5.0
        px = x + lean * (t ** 1.6) * 2.5
        py = y + (lean * 0.5) * (t ** 1.6) * 2.5
        pz = 0.65 + s * (h / 6.0)
        add_cyl(f"{name}_T{s}", (px, py, pz), 0.30 - t * 0.09, h / 5.5, M["trunk"], col_name, segs=7)
    top_x = x + lean * 2.5
    top_y = y + lean * 1.25
    top_z = h + 0.35
    for f in range(7):
        ang = 2.0 * pi * f / 7.0
        fx = top_x + 1.85 * cos(ang)
        fy = top_y + 1.85 * sin(ang)
        add_box(f"{name}_F{f}", (fx, fy, top_z - 0.15), (3.7, 0.65, 0.12), M["palm_leaf"], col_name,
                rot=(0, radians(22), ang))

def add_sailboat(name, x, y, rot_z, sail_mat, M, col_name):
    add_box(f"{name}_Hull", (x, y, 0.22), (2.4, 6.2, 0.90), M["wood_light"], col_name, rot=(0, 0, rot_z))
    add_cyl(f"{name}_Mast", (x, y, 3.4),  0.11, 6.0, M["wood"], col_name, segs=8)
    sme = bpy.data.meshes.new(f"{name}_SailMesh")
    sbm = bmesh.new()
    v1 = sbm.verts.new((0.0, 0.0, 6.0))
    v2 = sbm.verts.new((0.0, 0.0, 1.2))
    v3 = sbm.verts.new((0.0, -2.9, 1.2))
    sbm.faces.new((v1, v2, v3))
    sbm.to_mesh(sme)
    sbm.free()
    sme.materials.append(sail_mat)
    sobj = bpy.data.objects.new(f"{name}_Sail", sme)
    sobj.location = (x, y, 0.0)
    sobj.rotation_euler = (0, 0, rot_z)
    link_obj(sobj, col_name)

def build_coastal_area(M):
    C = "07_Coastal_Beach"

    # Wide Golden Sandy Beach strip (X: 90..116, Y: -142..142)
    add_box("Beach_Sand", (103.0, 0.0, -0.10), (26.0, 284.0, 0.65), M["sand"], C)

    # Expansive Turquoise Ocean surrounding the peninsula to the horizon
    add_box("Ocean_Water",    (220.0, 0.0, -0.48), (620.0, 960.0, 0.50), M["ocean"], C)
    add_box("Ocean_Surround", (-30.0, 0.0, -0.78), (960.0, 960.0, 0.40), M["ocean"], C)

    # Sea-foam shoreline strips
    for i in range(24):
        fy = -132.0 + i * 11.5
        fx = 114.5 + 1.1 * sin(i * 0.9)
        add_box(f"SeaFoam_{i}", (fx, fy, -0.16), (1.5, 9.8, 0.08), M["foam"], C)

    # Long Wooden Coastal Pier extending into the Ocean at Y = 0 (X: 96..138)
    add_box("Pier_Deck", (117.0, 0.0, 1.05), (42.0, 6.8, 0.32), M["wood_light"], C)
    for px in range(100, 138, 5):
        for py in (-2.9, 2.9):
            add_cyl(f"Pier_Pile_{px}_{py}", (float(px), py, 0.15), 0.28, 2.4, M["wood"], C, segs=8)
            add_cyl(f"Pier_Post_{px}_{py}", (float(px), py, 1.70), 0.12, 1.2, M["wood"], C, segs=6)
    for py in (-2.9, 2.9):
        add_box(f"Pier_Rail_{py}", (117.0, py, 2.2), (42.0, 0.14, 0.14), M["wood_light"], C)
    for py in (-2.6, 2.6):
        add_cyl(f"Pier_LampP_{py}", (137.0, py, 2.8), 0.12, 3.2, M["metal_dark"], C, segs=8)
        add_sphere(f"Pier_LampB_{py}", (137.0, py, 4.5), 0.35, M["warm_led"], C, subdiv=1)

    # ---- RED-AND-WHITE STRIPED LIGHTHOUSE on rocky headland at (110.0, -68.0) ----
    lx, ly = 110.0, -68.0
    add_cyl("Lighthouse_Rock", (lx, ly, 0.65), 7.2, 2.0, M["rock"], C, segs=14)
    for band in range(6):
        r1 = 3.0 - band * 0.28
        r2 = 3.0 - (band + 1) * 0.28
        bz = 3.1 + band * 3.4
        bm = M["lighthouse_r"] if band % 2 == 0 else M["awning_wht"]
        add_frustum(f"Lighthouse_Band_{band}", (lx, ly, bz), r1, r2, 3.4, bm, C, segs=18)
    add_cyl("Lighthouse_Gallery", (lx, ly, 22.0), 2.3, 0.55, M["metal_dark"], C, segs=18)
    add_cyl("Lighthouse_Lantern", (lx, ly, 23.6), 1.55, 2.7, M["beacon"], C, segs=16)
    add_cone("Lighthouse_Cap",    (lx, ly, 26.1), 2.05, 2.3, M["lighthouse_r"], C, segs=16)
    add_point_light("Lighthouse_Light", (lx, ly, 23.8), 3500.0, (1.0, 0.90, 0.55), C, radius=1.2)

    # Palm Trees lining the sandy beach
    for idx, (px, py, ph) in enumerate([
        (96.0, -118, 7.5), (98.0, -96, 8.2), (96.0, -44, 7.8), (98.0, -22, 8.4),
        (97.0,   18, 8.0), (96.0,  42, 8.5), (98.0,  68, 7.6), (96.0,  94, 8.2), (98.0, 120, 7.8)
    ]):
        add_palm_tree(f"Palm_{idx}", px, py, ph, M, C)

    # Colorful Beach Umbrellas & Loungers
    umb_mats = [M["awning_red"], M["awning_blu"], M["awning_yel"], M["awning_pnk"], M["awning_org"]]
    for i, by in enumerate((-92, -34, -16, 26, 52, 82)):
        bx = 105.0
        add_cyl(f"BeachUmb_P_{i}", (bx, by, 1.5), 0.08, 2.8, M["wood_light"], C, segs=6)
        add_cone(f"BeachUmb_C_{i}", (bx, by, 2.95), 2.15, 0.78, umb_mats[i % len(umb_mats)], C, segs=10)
        add_box(f"BeachLounger_{i}", (bx + 1.5, by, 0.38), (2.2, 0.95, 0.25), M["awning_wht"], C)

    # Sailboats floating on the ocean
    add_sailboat("Boat_1", 132.0, -28.0, radians(25),  M["awning_wht"], M, C)
    add_sailboat("Boat_2", 145.0,  32.0, radians(-35), M["awning_red"], M, C)
    add_sailboat("Boat_3", 128.0,  76.0, radians(15),  M["awning_yel"], M, C)
    add_sailboat("Boat_4", 150.0, -82.0, radians(-18), M["awning_blu"], M, C)

# ==============================================================================
# 13. WORLD SKY, GOLDEN-HOUR LIGHTING & CAMERAS
# ==============================================================================
def build_lighting_and_cameras():
    C = "09_Lighting_Cameras"
    scene = bpy.context.scene

    world = bpy.data.worlds.new("RamrupNagar_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for stype in ('MULTIPLE_SCATTERING', 'NISHITA', 'HOSEK_WILKIE'):
        try:
            sky.sky_type = stype
            break
        except TypeError:
            continue
    if hasattr(sky, "sun_disc"):
        sky.sun_disc = True
    if hasattr(sky, "sun_elevation"):
        sky.sun_elevation = radians(9.5)
    if hasattr(sky, "sun_rotation"):
        sky.sun_rotation = radians(222.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.8
    if hasattr(sky, "dust_density"):
        sky.dust_density = 2.0
    bg.inputs["Strength"].default_value = 0.09
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm golden-hour Sun
    add_sun_light("Sun_GoldenHour", (0, 0, 120), 1.45, (1.0, 0.84, 0.62), C,
                  rot=(radians(64), radians(10), radians(-40)))

    def add_cam(name, loc, target, lens=32.0):
        cdata = bpy.data.cameras.new(name)
        cdata.lens = lens
        cdata.clip_end = 1200.0
        cobj = bpy.data.objects.new(name, cdata)
        cobj.location = loc
        aim_object_at(cobj, target)
        return link_obj(cobj, C)

    cam_overview = add_cam("Cam_Overview",  (0.0, -218.0, 108.0), (0.0, -8.0, 6.0), lens=26.0)
    cam_entrance = add_cam("Cam_Entrance",  (0.0, -153.0,  11.5), (0.0, -126.0, 12.2), lens=38.0)
    cam_temple   = add_cam("Cam_Temple",    (0.0,  -50.0,  16.5), (0.0,    1.0, 17.5), lens=32.0)
    cam_flag     = add_cam("Cam_Flag",      (4.8,  -81.0,  19.8), (4.8,  -66.0, 19.8), lens=42.0)

    scene.camera = cam_overview
    return {
        "overview": cam_overview,
        "entrance": cam_entrance,
        "temple": cam_temple,
        "flag": cam_flag,
    }

# ==============================================================================
# 14. MAIN BUILDER
# ==============================================================================
def build_ramrup_nagar():
    reset_scene()
    font_bn = load_bengali_font()
    font_en = load_bold_latin_font()
    M = build_materials()

    build_roads_and_terrain(M)
    build_indian_flag_monument(M)
    build_entrance_gate(M, font_bn, font_en)
    build_central_temple(M, font_bn, font_en)
    build_market_district(M, font_bn, font_en)
    build_skyscrapers(M)
    build_forest_sanctuary(M, font_bn, font_en)
    build_amusement_park(M, font_bn, font_en)
    build_coastal_area(M)
    cams = build_lighting_and_cameras()

    print(f"[Ramrup Nagar] Expanded city built! Total objects: {len(bpy.data.objects)}")
    return cams

if __name__ == "__main__":
    cams = build_ramrup_nagar()

    script_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    blend_path = os.path.join(script_dir, "ramrup_nagar.blend")
    try:
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)
        print(f"[Ramrup Nagar] Saved blend file: {blend_path}")
    except Exception as e:
        print(f"[Ramrup Nagar] Could not save .blend: {e}")

    render_dir = os.environ.get("RAMRUP_RENDER_DIR")
    if render_dir:
        os.makedirs(render_dir, exist_ok=True)
        scene = bpy.context.scene
        scene.render.image_settings.file_format = 'PNG'
        for key in ("overview", "flag"):
            scene.camera = cams[key]
            out_path = os.path.join(render_dir, f"v3_{key}.png")
            scene.render.filepath = out_path
            bpy.ops.render.render(write_still=True)
            print(f"[Ramrup Nagar] Rendered: {out_path}")
