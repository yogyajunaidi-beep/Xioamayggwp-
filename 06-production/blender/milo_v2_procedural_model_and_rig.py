"""
Milo Stickman Stories — Milo v2.0 procedural model + starter rig
Blender 3.6+ / 4.x. Run in Blender's Scripting workspace.

Creates a stylized, editable draft model based on the written design specification:
white round head, exactly three black hair tufts, expressive eyes, slim black
stick body, red scarf, brown crossbody satchel with yellow star, white gloves,
red-and-white sneakers. It also creates a basic armature and bone-parented parts.

IMPORTANT: this is a procedural production BLOCKOUT, not a pixel-perfect
reconstruction of the approved master artwork. Review proportions/materials
against the approved character sheet before treating it as final.
"""

import bpy
from mathutils import Vector
from math import radians

# Clean only objects in the current scene.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=0.55, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metallic
    return m

BLACK = mat("Milo | matte charcoal black", (0.012, 0.016, 0.022), 0.72)
WHITE = mat("Milo | warm porcelain white", (0.92, 0.94, 0.97), 0.32)
RED = mat("Milo | signature scarf red", (0.82, 0.025, 0.045), 0.48)
BROWN = mat("Milo | satchel leather brown", (0.25, 0.105, 0.045), 0.68)
YELLOW = mat("Milo | star emblem yellow", (1.0, 0.68, 0.035), 0.4)
SHOE_RED = mat("Milo | sneaker red", (0.78, 0.025, 0.04), 0.5)
EYE = mat("Milo | deep eye black", (0.003, 0.004, 0.006), 0.22)
HIGHLIGHT = mat("Milo | eye highlight", (1, 1, 1), 0.18)

root = bpy.data.collections.new("MILO_V2_PROCEDURAL_DRAFT")
bpy.context.scene.collection.children.link(root)
rig_col = bpy.data.collections.new("MILO_RIG")
bpy.context.scene.collection.children.link(rig_col)

def move_obj(obj, collection=root):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def uv(name, loc, scale, material, collection=root):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    move_obj(o, collection)
    bpy.ops.object.shade_smooth()
    return o

def cyl_between(name, a, b, radius, material, collection=root, vertices=16):
    a, b = Vector(a), Vector(b)
    d = b-a
    mid = (a+b)/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=d.length, location=mid)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(material)
    move_obj(o, collection)
    bevel = o.modifiers.new("Soft rounded edges", 'BEVEL')
    bevel.width = min(radius*0.35, 0.06)
    bevel.segments = 3
    o.modifiers.new("Weighted corner normals", 'WEIGHTED_NORMAL')
    return o

def curve_tube(name, points, radius, material, collection=root):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.resolution_u = 16
    c.bevel_depth = radius
    c.bevel_resolution = 4
    s = c.splines.new('BEZIER')
    s.bezier_points.add(len(points)-1)
    for p, co in zip(s.bezier_points, points):
        p.co = co
        p.handle_left_type = 'AUTO'
        p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, c)
    collection.objects.link(o)
    o.data.materials.append(material)
    return o

# Character faces toward -Y. Height approximately 3.4 Blender units.
parts = {}
# Core silhouette
parts["body"] = cyl_between("Milo_Body", (0,0,1.42), (0,0,2.28), 0.105, BLACK)
parts["neck"] = cyl_between("Milo_Neck", (0,0,2.23), (0,0,2.48), 0.095, BLACK)
parts["head"] = uv("Milo_White_Round_Head", (0,-0.005,2.91), (0.53,0.43,0.53), WHITE)

# Face details on front (-Y)
parts["eye_L"] = uv("Milo_Eye_Left", (-0.19,-0.405,2.98), (0.055,0.035,0.085), EYE)
parts["eye_R"] = uv("Milo_Eye_Right", (0.19,-0.405,2.98), (0.055,0.035,0.085), EYE)
uv("Milo_Eye_Highlight_L", (-0.205,-0.435,3.015), (0.018,0.012,0.025), HIGHLIGHT)
uv("Milo_Eye_Highlight_R", (0.175,-0.435,3.015), (0.018,0.012,0.025), HIGHLIGHT)
curve_tube("Milo_Smile", [(-0.13,-0.416,2.78),(0,-0.445,2.745),(0.13,-0.416,2.78)], 0.018, BLACK)

# Exactly three distinct curved hair tufts, rising from crown.
curve_tube("Hair_Tuft_01", [(-0.19,-0.02,3.30),(-0.27,-0.02,3.48),(-0.22,-0.015,3.57)], 0.055, BLACK)
curve_tube("Hair_Tuft_02", [(0.0,-0.02,3.37),(0.02,-0.02,3.56),(0.12,-0.015,3.62)], 0.055, BLACK)
curve_tube("Hair_Tuft_03", [(0.18,-0.01,3.31),(0.29,-0.01,3.47),(0.34,-0.01,3.54)], 0.055, BLACK)

# Arms and white gloves
parts["upperarm_L"] = cyl_between("Milo_Arm_Left", (-0.12,0,2.22), (-0.52,-0.01,1.82), 0.075, BLACK)
parts["upperarm_R"] = cyl_between("Milo_Arm_Right", (0.12,0,2.22), (0.52,-0.01,1.82), 0.075, BLACK)
parts["glove_L"] = uv("Milo_White_Glove_Left", (-0.56,-0.02,1.76), (0.13,0.12,0.14), WHITE)
parts["glove_R"] = uv("Milo_White_Glove_Right", (0.56,-0.02,1.76), (0.13,0.12,0.14), WHITE)

# Legs and red/white sneakers
parts["leg_L"] = cyl_between("Milo_Leg_Left", (-0.09,0,1.42), (-0.16,0,0.38), 0.075, BLACK)
parts["leg_R"] = cyl_between("Milo_Leg_Right", (0.09,0,1.42), (0.16,0,0.38), 0.075, BLACK)
parts["shoe_L"] = uv("Milo_Sneaker_Left", (-0.17,-0.10,0.20), (0.22,0.34,0.16), SHOE_RED)
parts["shoe_R"] = uv("Milo_Sneaker_Right", (0.17,-0.10,0.20), (0.22,0.34,0.16), SHOE_RED)
uv("Milo_Sneaker_Toe_White_L", (-0.17,-0.37,0.20), (0.14,0.09,0.09), WHITE)
uv("Milo_Sneaker_Toe_White_R", (0.17,-0.37,0.20), (0.14,0.09,0.09), WHITE)

# Red scarf collar and hanging end
curve_tube("Milo_Red_Scarf_Collar", [(-0.24,-0.10,2.43),(-0.15,-0.30,2.39),(0.08,-0.32,2.39),(0.25,-0.10,2.44)], 0.09, RED)
parts["scarf_tail"] = curve_tube("Milo_Red_Scarf_Tail", [(0.16,-0.30,2.39),(0.32,-0.33,2.12),(0.38,-0.34,1.98)], 0.075, RED)

# Satchel on character's left hip, strap diagonally across torso.
parts["satchel"] = uv("Milo_Brown_Crossbody_Satchel", (-0.34,-0.14,1.55), (0.25,0.16,0.29), BROWN)
parts["strap"] = curve_tube("Milo_Satchel_Strap", [(0.31,-0.22,2.34),(0.15,-0.25,2.08),(-0.10,-0.25,1.83),(-0.32,-0.25,1.70)], 0.045, BROWN)
# Yellow five-point star badge as a small star mesh, front-facing.
bpy.ops.mesh.primitive_circle_add(vertices=10, radius=0.105, fill_type='NGON', location=(-0.34,-0.305,1.56))
star = bpy.context.object
star.name = "Milo_Satchel_Star_Emblem"
# Alternating vertex radii create a simple star silhouette.
for i, v in enumerate(star.data.vertices):
    v.co *= (1.0 if i % 2 == 0 else 0.45)
star.data.materials.append(YELLOW)
move_obj(star)

# Armature: basic body/limb controls. Parts are bone-parented as rigid blocks.
arm_data = bpy.data.armatures.new("Milo_Basic_Rig")
arm = bpy.data.objects.new("Milo_Basic_Rig", arm_data)
rig_col.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bones = [
    ("root",(0,0,0.15),(0,0,1.40),None),
    ("spine",(0,0,1.40),(0,0,2.30),"root"),
    ("head",(0,0,2.30),(0,0,3.00),"spine"),
    ("arm.L",(-0.12,0,2.22),(-0.56,0,1.76),"spine"),
    ("arm.R",(0.12,0,2.22),(0.56,0,1.76),"spine"),
    ("leg.L",(-0.09,0,1.40),(-0.17,0,0.30),"root"),
    ("leg.R",(0.09,0,1.40),(0.17,0,0.30),"root"),
    ("satchel",(-0.30,0,1.80),(-0.34,0,1.50),"spine"),
]
for name, head, tail, parent in bones:
    b = arm_data.edit_bones.new(name)
    b.head, b.tail = head, tail
    if parent:
        b.parent = arm_data.edit_bones.get(parent)
bpy.ops.object.mode_set(mode='OBJECT')
arm.show_in_front = True
arm.display_type = 'WIRE'

def bone_parent(obj, bone):
    obj.parent = arm
    obj.parent_type = 'BONE'
    obj.parent_bone = bone

for name in ("body","neck"):
    bone_parent(parts[name], "spine")
bone_parent(parts["head"], "head")
for name in ("eye_L","eye_R"):
    bone_parent(parts[name], "head")
for name in ("upperarm_L","glove_L"):
    bone_parent(parts[name], "arm.L")
for name in ("upperarm_R","glove_R"):
    bone_parent(parts[name], "arm.R")
for name in ("leg_L","shoe_L"):
    bone_parent(parts[name], "leg.L")
for name in ("leg_R","shoe_R"):
    bone_parent(parts[name], "leg.R")
for name in ("satchel","strap"):
    bone_parent(parts[name], "satchel")
bone_parent(parts["scarf_tail"], "spine")

# Helpful metadata.
arm["asset_status"] = "PROCEDURAL DRAFT — compare against approved Milo v2.0 master sheet"
arm["design_spec"] = "white round head; exactly 3 black hair tufts; slim black body; red scarf; brown crossbody satchel with yellow star; white gloves; red-white sneakers"
arm["rig_scope"] = "basic rigid-part bone parenting; refine into deformation rig before final animation"

# Select rig for immediate posing.
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 900
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
print("Milo v2 procedural draft and basic rig created. Review against approved master artwork before production approval.")
