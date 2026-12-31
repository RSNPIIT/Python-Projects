import bpy
import os
import random
from math import radians

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

def create_mat(name, color, roughness=0.5, emission=0.0, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if emission > 0:
        bsdf.inputs['Emission Color'].default_value = color
        bsdf.inputs['Emission Strength'].default_value = emission
    return mat

def load_bengali_font():
    font_candidates = [
        "/System/Library/Fonts/KohinoorBangla.ttc",
        "/System/Library/Fonts/Supplemental/Bangla MN.ttc",
        "/System/Library/Fonts/Supplemental/Bangla Sangam MN.ttc",
        "C:/Windows/Fonts/Nirmala.ttf",
        "C:/Windows/Fonts/vrinda.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansBengali-Regular.otf",
    ]
    for path in font_candidates:
        if os.path.exists(path):
            return bpy.data.fonts.load(path)
    return None

mat_wood = create_mat("Wood", (0.28, 0.16, 0.08, 1.0), 0.7)
mat_metal = create_mat("DarkMetal", (0.12, 0.13, 0.15, 1.0), 0.35, metallic=0.8)
mat_neon_backing = create_mat("NeonBacking", (0.04, 0.05, 0.08, 1.0), 0.3, metallic=0.5)
mat_neon_blue = create_mat("NeonBlue", (0.05, 0.65, 1.0, 1.0), 0.1, emission=18.0)
mat_wall = create_mat("Wall", (0.85, 0.80, 0.72, 1.0), 0.9)
mat_floor = create_mat("Floor", (0.25, 0.25, 0.28, 1.0), 0.6)
mat_awning_red = create_mat("AwningRed", (0.75, 0.12, 0.12, 1.0), 0.6)
mat_awning_white = create_mat("AwningWhite", (0.95, 0.95, 0.95, 1.0), 0.6)
mat_apple = create_mat("Apple", (0.8, 0.05, 0.05, 1.0), 0.3)
mat_orange = create_mat("Orange", (0.95, 0.35, 0.02, 1.0), 0.4)
mat_banana = create_mat("Banana", (0.95, 0.8, 0.05, 1.0), 0.4)
mat_grape = create_mat("Grape", (0.35, 0.08, 0.55, 1.0), 0.35)
mat_skin = create_mat("Skin", (0.82, 0.62, 0.48, 1.0), 0.6)
mat_pants = create_mat("Pants", (0.15, 0.15, 0.2, 1.0), 0.8)
mat_bulb = create_mat("Bulb", (1.0, 0.9, 0.7, 1.0), 0.1, emission=15.0)

shirt_mats = [
    create_mat("ShirtBlue", (0.12, 0.32, 0.65, 1.0), 0.8),
    create_mat("ShirtGreen", (0.15, 0.55, 0.25, 1.0), 0.8),
    create_mat("ShirtYellow", (0.88, 0.68, 0.12, 1.0), 0.8),
    create_mat("ShirtPurple", (0.48, 0.18, 0.58, 1.0), 0.8),
    create_mat("ShirtTeal", (0.10, 0.55, 0.58, 1.0), 0.8),
    create_mat("ShirtCoral", (0.82, 0.28, 0.22, 1.0), 0.8),
]

mat_asphalt = create_mat("Asphalt", (0.04, 0.04, 0.05, 1.0), 0.9)
mat_road_paint = create_mat("RoadPaint", (0.92, 0.92, 0.92, 1.0), 0.5)
mat_grass = create_mat("Grass", (0.18, 0.42, 0.12, 1.0), 0.9)
mat_mailbox_red = create_mat("MailboxRed", (0.8, 0.06, 0.06, 1.0), 0.4)
mat_tree_leaves = create_mat("TreeLeaves", (0.10, 0.45, 0.12, 1.0), 0.8)
mat_sign_text_en = create_mat("SignTextEN", (0.98, 0.85, 0.2, 1.0), 0.3)
mat_sign_text_bn = create_mat("SignTextBN", (1.0, 1.0, 1.0, 1.0), 0.3)

def add_box(name, size, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    obj.data.materials.append(mat)
    return obj

# 1. Bigger Shop Structure (10m wide x 7m deep)
add_box("Floor", (10.0, 7.0, 0.2), (0, 0, -0.1), mat_floor)
add_box("BackWall", (10.0, 0.2, 3.6), (0, 3.4, 1.8), mat_wall)
add_box("LeftWall", (0.2, 7.0, 3.6), (-4.9, 0, 1.8), mat_wall)
add_box("RightWall", (0.2, 7.0, 3.6), (4.9, 0, 1.8), mat_wall)
add_box("Roof", (10.4, 7.4, 0.22), (0, 0, 3.7), mat_wood)

for i in range(10):
    mat = mat_awning_red if i % 2 == 0 else mat_awning_white
    add_box(f"Awning_{i}", (1.0, 1.5, 0.1), (-4.5 + i, -3.9, 3.15), mat, rot=(radians(20), 0, 0))

# 2. Counters & Fruit Crates
add_box("BackCounter", (8.2, 1.1, 1.0), (0.0, 2.5, 0.5), mat_wood)
add_box("FrontStandLeft", (3.8, 1.2, 0.8), (-2.2, -1.5, 0.4), mat_wood, rot=(radians(12), 0, 0))
add_box("FrontStandRight", (3.8, 1.2, 0.8), (2.2, -1.5, 0.4), mat_wood, rot=(radians(12), 0, 0))

def populate_fruits(center_x, center_y, center_z, fruit_mat, count=22):
    add_box("Crate", (1.1, 0.9, 0.15), (center_x, center_y, center_z), mat_wood, rot=(radians(12), 0, 0))
    for _ in range(count):
        fx = center_x + random.uniform(-0.4, 0.4)
        fy = center_y + random.uniform(-0.3, 0.3)
        fz = center_z + 0.12 + random.uniform(0.0, 0.1)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.09, location=(fx, fy, fz))
        fruit = bpy.context.active_object
        fruit.data.materials.append(fruit_mat)

populate_fruits(-3.4, -1.5, 0.88, mat_apple)
populate_fruits(-2.2, -1.5, 0.88, mat_orange)
populate_fruits(-1.0, -1.5, 0.88, mat_banana)
populate_fruits(1.0, -1.5, 0.88, mat_grape)
populate_fruits(2.2, -1.5, 0.88, mat_apple)
populate_fruits(3.4, -1.5, 0.88, mat_orange)

# 3. Six Stylized People Inside
def create_person(name, loc, shirt_mat):
    x, y, z = loc
    add_box(f"{name}_LegL", (0.18, 0.18, 0.75), (x - 0.12, y, z + 0.375), mat_pants)
    add_box(f"{name}_LegR", (0.18, 0.18, 0.75), (x + 0.12, y, z + 0.375), mat_pants)
    add_box(f"{name}_Torso", (0.48, 0.26, 0.65), (x, y, z + 1.07), shirt_mat)
    add_box(f"{name}_ArmL", (0.14, 0.14, 0.55), (x - 0.34, y, z + 1.1), shirt_mat, rot=(0, radians(8), 0))
    add_box(f"{name}_ArmR", (0.14, 0.14, 0.55), (x + 0.34, y, z + 1.1), shirt_mat, rot=(0, radians(-8), 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.19, location=(x, y, z + 1.6))
    head = bpy.context.active_object
    head.name = f"{name}_Head"
    head.data.materials.append(mat_skin)

create_person("Shopkeeper_1", (-2.0, 0.8, 0.0), shirt_mats[0])
create_person("Shopkeeper_2", (1.8, 1.3, 0.0), shirt_mats[4])
create_person("Customer_1", (-2.8, -2.5, 0.0), shirt_mats[1])
create_person("Customer_2", (-1.1, -2.6, 0.0), shirt_mats[2])
create_person("Customer_3", (1.6, -2.5, 0.0), shirt_mats[3])
create_person("Customer_4", (3.2, -2.4, 0.0), shirt_mats[5])

# 4. Exterior Ground, Asphalt Road, Zebra Crossing, Mailbox & Tree
add_box("GrassYard", (34, 30, 0.1), (0, -3, -0.15), mat_grass)
add_box("AsphaltDriveway", (34, 5.5, 0.12), (0, -6.5, -0.12), mat_asphalt)

for idx in range(7):
    stripe_y = -4.25 - (idx * 0.75)
    add_box(f"ZebraStripe_{idx}", (3.4, 0.42, 0.02), (0.0, stripe_y, -0.05), mat_road_paint)

# Red Mailbox (shifted slightly right to make room for the neon logo sign)
add_box("MailboxPost", (0.12, 0.12, 1.1), (6.5, -3.5, 0.55), mat_wood)
add_box("MailboxBody", (0.3, 0.55, 0.32), (6.5, -3.5, 1.15), mat_mailbox_red)
add_box("MailboxFlag", (0.04, 0.18, 0.22), (6.67, -3.45, 1.25), mat_awning_white)

# Green and Brown Tree
add_box("TreeTrunk", (0.5, 0.5, 2.4), (-6.3, -1.5, 1.2), mat_wood)
leaf_offsets = [(-6.3, -1.5, 3.0, 1.45), (-5.6, -1.3, 2.6, 1.0), (-6.9, -1.7, 2.6, 1.05), (-6.3, -0.9, 2.7, 0.95)]
for idx, (lx, ly, lz, rad) in enumerate(leaf_offsets):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad, location=(lx, ly, lz))
    leaves = bpy.context.active_object
    leaves.name = f"TreeLeaves_{idx}"
    leaves.data.materials.append(mat_tree_leaves)

# 5. Bolted Bilingual Signboard
add_box("SignBoard", (8.2, 0.22, 1.35), (0, -3.55, 4.55), mat_wood)

for px in [-3.4, -1.15, 1.15, 3.4]:
    add_box(f"SignPost_{px}", (0.14, 0.14, 1.55), (px, -3.38, 4.42), mat_metal)
    add_box(f"SignAnchor_{px}", (0.28, 0.65, 0.08), (px, -3.15, 3.83), mat_metal)
    add_box(f"SignBoltTop_{px}", (0.08, 0.06, 0.08), (px, -3.67, 5.05), mat_metal)
    add_box(f"SignBoltBot_{px}", (0.08, 0.06, 0.08), (px, -3.67, 4.05), mat_metal)

bpy.ops.object.text_add(location=(0, -3.68, 4.72), rotation=(radians(90), 0, 0))
sign_en = bpy.context.active_object
sign_en.name = "ShopNameEN"
sign_en.data.body = "Ramrup Satpati Market"
sign_en.data.align_x = 'CENTER'
sign_en.data.size = 0.52
sign_en.data.extrude = 0.035
sign_en.data.materials.append(mat_sign_text_en)

bpy.ops.object.text_add(location=(0, -3.68, 4.12), rotation=(radians(90), 0, 0))
sign_bn = bpy.context.active_object
sign_bn.name = "ShopNameBN"
sign_bn.data.body = "রামরূপ সাতপতি বাজার"
sign_bn.data.align_x = 'CENTER'
sign_bn.data.size = 0.54
sign_bn.data.extrude = 0.035
sign_bn.data.materials.append(mat_sign_text_bn)

bengali_font = load_bengali_font()
if bengali_font:
    sign_bn.data.font = bengali_font

# 6. Artistic Blue Neon "Rএস" Circular Logo Stand Beside the Market
logo_x, logo_y, logo_z = 5.75, -2.0, 2.75

# Vertical Steel Pole & Wall Bracket
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.07, depth=2.8, location=(logo_x, logo_y, 1.4))
pole = bpy.context.active_object
pole.name = "LogoPole"
pole.data.materials.append(mat_metal)
add_box("LogoWallBracket", (0.85, 0.08, 0.08), (5.32, logo_y, 2.2), mat_metal)

# Dark Circular Backing Disc
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.92, depth=0.10, location=(logo_x, logo_y, logo_z), rotation=(radians(90), 0, 0))
disc = bpy.context.active_object
disc.name = "LogoCircleDisc"
disc.data.materials.append(mat_neon_backing)

# Outer Glowing Blue Neon Tube Ring
bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=16, major_radius=0.84, minor_radius=0.035, location=(logo_x, logo_y - 0.05, logo_z), rotation=(radians(90), 0, 0))
neon_ring = bpy.context.active_object
neon_ring.name = "LogoNeonRing"
neon_ring.data.materials.append(mat_neon_blue)

# Inner Thin Decorative Neon Ring (tilted slightly for an artistic touch)
bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12, major_radius=0.73, minor_radius=0.016, location=(logo_x, logo_y - 0.055, logo_z), rotation=(radians(90), radians(12), 0))
inner_ring = bpy.context.active_object
inner_ring.name = "LogoNeonInnerRing"
inner_ring.data.materials.append(mat_neon_blue)

# Glowing Blue Neon "Rএস" Text Inside the Circular Logo
bpy.ops.object.text_add(location=(logo_x, logo_y - 0.075, logo_z), rotation=(radians(90), 0, 0))
logo_text = bpy.context.active_object
logo_text.name = "LogoNeonText"
logo_text.data.body = "Rএস"
logo_text.data.align_x = 'CENTER'
logo_text.data.align_y = 'CENTER'
logo_text.data.size = 0.56
logo_text.data.extrude = 0.028
logo_text.data.bevel_depth = 0.008
if bengali_font:
    logo_text.data.font = bengali_font
logo_text.data.materials.append(mat_neon_blue)

# Soft Blue Neon Accent Light
bpy.ops.object.light_add(type='POINT', location=(logo_x, logo_y - 0.65, logo_z))
neon_light = bpy.context.active_object
neon_light.name = "LogoNeonLight"
neon_light.data.color = (0.12, 0.70, 1.0)
neon_light.data.energy = 85.0
neon_light.data.shadow_soft_size = 0.4

# 7. Interior Ceiling Bulbs & Warm Shop Lighting
for idx, bx in enumerate([-2.8, 0.0, 2.8]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(bx, 0.2, 3.45))
    bulb = bpy.context.active_object
    bulb.name = f"CeilingBulb_{idx}"
    bulb.data.materials.append(mat_bulb)

    bpy.ops.object.light_add(type='POINT', location=(bx, 0.2, 3.1))
    pt = bpy.context.active_object
    pt.name = f"ShopLight_{idx}"
    pt.data.color = (1.0, 0.88, 0.68)
    pt.data.energy = 160.0
    pt.data.shadow_soft_size = 0.35

# Exterior Signboard Wash Lights (compact POINT lights so no viewport cones)
for idx, sx in enumerate([-2.4, 2.4]):
    bpy.ops.object.light_add(type='POINT', location=(sx, -4.4, 4.65))
    s_light = bpy.context.active_object
    s_light.name = f"SignLight_{idx}"
    s_light.data.color = (1.0, 0.94, 0.82)
    s_light.data.energy = 90.0
    s_light.data.shadow_soft_size = 0.3

# Warm Daylight Sun
bpy.ops.object.light_add(type='SUN', location=(10.0, -12.0, 16.0), rotation=(radians(52), radians(12), radians(32)))
sun = bpy.context.active_object
sun.name = "Sun"
sun.data.energy = 2.8
sun.data.color = (1.0, 0.95, 0.86)

# 8. Camera Framing the Shop, Signboard, Zebra Crossing & Neon Logo
bpy.ops.object.camera_add(location=(5.5, -16.5, 6.2), rotation=(radians(74), 0, radians(18)))
cam = bpy.context.active_object
cam.name = "ShopCamera"
cam.data.lens = 35
bpy.context.scene.camera = cam

# Configure EEVEE Render Engine
bpy.context.scene.render.engine = 'BLENDER_EEVEE'
print("Ramrup Satpati Market (basic_shop.py) built successfully!")
