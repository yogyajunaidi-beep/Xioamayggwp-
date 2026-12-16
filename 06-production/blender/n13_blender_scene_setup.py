"""
Milo Stickman Stories — N13: The Mirror's Delay
Blender starter scene setup (environment + render settings).

Run inside Blender:
  Scripting workspace > New > paste this file > Run Script
or open the .py file in Blender's Text Editor and run it.

This creates a clean vertical scene, camera, lights, floor, transparent
partition, and named character placeholders. It does NOT create the final
Milo character model or animation; those must use the approved Milo v2.0
model/reference and be built/rigged separately.
"""

import bpy
from math import radians
from mathutils import Vector

# Reset scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 900  # 30 seconds at 30 fps
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.world.color = (0.12, 0.12, 0.12)

# Collections
def collection(name):
    col = bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col

environment = collection("N13_ENVIRONMENT")
characters = collection("N13_CHARACTER_PLACEHOLDERS")
lighting = collection("N13_LIGHTING")

def move_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def principled_material(name, color, roughness=0.6, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, alpha)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, alpha)
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 1.0:
        mat.blend_method = 'BLEND' if hasattr(mat, "blend_method") else mat.blend_method
        bsdf.inputs["Alpha"].default_value = alpha
    return mat

floor_mat = principled_material("Warm Light Grey Floor", (0.68, 0.70, 0.73), 0.82)
frame_mat = principled_material("Partition Frame", (0.22, 0.25, 0.29), 0.35)
glass_mat = principled_material("Clear Glass Partition", (0.72, 0.88, 0.96), 0.08, 0.18)

# Floor
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
floor = bpy.context.object
floor.name = "Environment_Floor"
floor.data.materials.append(floor_mat)
move_to_collection(floor, environment)

# Glass partition: plane oriented vertically at y=0
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 2.0))
glass = bpy.context.object
glass.name = "Transparent_Glass_Partition"
glass.dimensions = (7.0, 0.045, 4.0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
glass.data.materials.append(glass_mat)
move_to_collection(glass, environment)

# Thin visible vertical side frame to help communicate the reveal
bpy.ops.mesh.primitive_cube_add(size=1, location=(3.53, 0, 2.0))
edge = bpy.context.object
edge.name = "Glass_Partition_Visible_Edge"
edge.dimensions = (0.07, 0.12, 4.08)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
edge.data.materials.append(frame_mat)
move_to_collection(edge, environment)

# Character placement empties: near side y=-1.5, far side y=+1.5
for name, loc in (
    ("MILO_NEAR_APPROVED_MODEL_GOES_HERE", (-1.1, -1.5, 0)),
    ("MILO_FAR_APPROVED_MODEL_DUPLICATE_GOES_HERE", (1.1, 1.5, 0)),
):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = 'CIRCLE'
    empty.empty_display_size = 0.8
    empty.location = loc
    characters.objects.link(empty)

# Camera
cam_data = bpy.data.cameras.new("N13_Vertical_Camera")
cam = bpy.data.objects.new("N13_Vertical_Camera", cam_data)
scene.collection.objects.link(cam)
cam.location = (0, -12.5, 4.2)
target = Vector((0, 0, 1.8))
direction = target - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 48
scene.camera = cam

# Lighting
def area_light(name, location, energy, size, target_point=(0, 0, 1.5)):
    data = bpy.data.lights.new(name, type='AREA')
    obj = bpy.data.objects.new(name, data)
    lighting.objects.link(obj)
    obj.location = location
    obj.data.energy = energy
    obj.data.shape = 'DISK'
    obj.data.size = size
    obj.rotation_euler = (Vector(target_point) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj

area_light("Key_Softbox", (-4.5, -5.0, 7.0), 1200, 5.0)
area_light("Fill_Softbox", (4.0, -3.0, 5.0), 700, 4.0)
area_light("Back_Rim", (0.0, 4.5, 6.0), 900, 3.0)

# Set viewport to camera view and select camera
bpy.context.view_layer.objects.active = cam
cam.select_set(True)
for obj in scene.objects:
    if obj != cam:
        obj.select_set(False)

print("N13 Blender starter scene created. Add the approved Milo v2.0 model to the two named placeholders before animation.")
