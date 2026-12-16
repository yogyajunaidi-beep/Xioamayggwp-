import bpy
import math
import os
from mathutils import Vector

# Milo Stickman Stories — procedural first-pass character and 5-second preview.
# Run: blender -b --python blender/create_milo_scene.py

# Reset scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials,):
    pass

def material(name, color, roughness=0.48):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1.0)
    bs.inputs["Roughness"].default_value = roughness
    return m

black = material("Milo | soft charcoal black", (0.012, 0.014, 0.020), 0.32)
white = material("Milo | warm porcelain white", (0.93, 0.94, 0.98), 0.28)
floor_mat = material("Set | pale silver", (0.58, 0.60, 0.66), 0.82)
box_mat = material("Prop | mystery box", (0.34, 0.20, 0.10), 0.7)

def smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

def uv_sphere(name, loc, scale, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    smooth(o)
    if parent:
        o.parent = parent
    return o

def cylinder_between(name, a, b, radius, mat, parent=None, vertices=24):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=d.length, location=(a+b)/2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(mat)
    bevel = o.modifiers.new("Soft rounded edges", 'BEVEL')
    bevel.width = radius * 0.45
    bevel.segments = 3
    o.modifiers.new("Weighted corner normals", 'WEIGHTED_NORMAL')
    if parent:
        o.parent = parent
    return o

# Character root makes the complete model easy to reposition.
root = bpy.data.objects.new("MILO | character root", None)
bpy.context.collection.objects.link(root)
root.empty_display_type = 'CIRCLE'
root.empty_display_size = 0.35

# Body proportions: character faces camera at negative Y.
uv_sphere("Milo | head", (0, 0, 3.35), (0.92, 0.82, 0.92), white, root)
# Dark rim as a slightly larger black sphere behind the white face.
uv_sphere("Milo | head outline", (0, 0.045, 3.35), (0.945, 0.835, 0.945), black, root)
# Re-add face shell in front of outline.
uv_sphere("Milo | face", (0, -0.055, 3.36), (0.91, 0.81, 0.91), white, root)

# Eyes and pupils on front surface.
for side, x in (("left", -0.34), ("right", 0.34)):
    uv_sphere(f"Milo | {side} eye outline", (x, -0.785, 3.48), (0.34, 0.105, 0.43), black, root)
    uv_sphere(f"Milo | {side} eye white", (x, -0.855, 3.49), (0.305, 0.085, 0.39), white, root)
    uv_sphere(f"Milo | {side} pupil", (x + 0.035, -0.935, 3.43), (0.095, 0.065, 0.145), black, root)
    # eyebrow as a curved-looking slanted capsule
    brow = cylinder_between(f"Milo | {side} eyebrow", (x-0.22, -0.82, 3.99), (x+0.18, -0.82, 4.08), 0.055, black, root)
    brow.rotation_euler[1] += math.radians(-8 if side == "left" else 8)

# Smile: short black curve on the lower face.
curve = bpy.data.curves.new("Milo | smile curve", 'CURVE')
curve.dimensions = '3D'
curve.bevel_depth = 0.025
curve.bevel_resolution = 4
spline = curve.splines.new('BEZIER')
spline.bezier_points.add(2)
for bp, co in zip(spline.bezier_points, [(-0.23,-0.83,3.00),(0,-0.91,2.91),(0.25,-0.83,3.00)]):
    bp.co = co
    bp.handle_left_type = 'AUTO'
    bp.handle_right_type = 'AUTO'
smile = bpy.data.objects.new("Milo | smile", curve)
bpy.context.collection.objects.link(smile)
smile.data.materials.append(black)
smile.parent = root

# Three signature hair tufts, each a tapered-ish capsule leaning outward/up.
cylinder_between("Milo | hair tuft center", (0.02,0,4.10), (0.18,0,4.72), 0.13, black, root)
cylinder_between("Milo | hair tuft left", (-0.12,0.015,4.12), (-0.68,0.015,4.48), 0.13, black, root)
cylinder_between("Milo | hair tuft right", (0.16,0.02,4.12), (0.55,0.02,4.63), 0.13, black, root)

# Slim torso and limbs.
uv_sphere("Milo | torso", (0,0,1.95), (0.24,0.22,0.91), black, root)
# Neck connector
cylinder_between("Milo | neck", (0,0,2.65), (0,0,2.90), 0.13, black, root)

# Arms spread slightly, with rounded mitten hands.
for side, s in (("left",-1),("right",1)):
    shoulder=(s*0.18,0,2.48)
    elbow=(s*0.72,-0.01,1.90)
    wrist=(s*1.12,-0.04,1.55)
    cylinder_between(f"Milo | {side} upper arm", shoulder, elbow, 0.105, black, root)
    cylinder_between(f"Milo | {side} forearm", elbow, wrist, 0.095, black, root)
    uv_sphere(f"Milo | {side} hand", (s*1.22,-0.07,1.45), (0.24,0.16,0.22), black, root)
    # simple separated finger forms
    for i in range(3):
        z=1.34+i*0.10
        x=s*(1.36 + (0.04 if i==1 else 0))
        cylinder_between(f"Milo | {side} finger {i+1}", (s*1.25,-0.08,z), (x,-0.08,z-0.12), 0.055, black, root)

# Legs and oversized shoes.
for side, s in (("left",-1),("right",1)):
    hip=(s*0.13,0,1.20)
    ankle=(s*0.34,0,0.25)
    cylinder_between(f"Milo | {side} leg", hip, ankle, 0.12, black, root)
    uv_sphere(f"Milo | {side} shoe", (s*0.38,-0.10,0.16), (0.39,0.52,0.19), black, root)

# Ground and mystery box prop.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-0.06))
floor=bpy.context.object
floor.name="Set | floor"
floor.data.materials.append(floor_mat)

bpy.ops.mesh.primitive_cube_add(size=0.62, location=(1.55,-0.10,0.31))
box=bpy.context.object
box.name="Prop | mystery box"
box.data.materials.append(box_mat)
bev=box.modifiers.new("Rounded box edges","BEVEL")
bev.width=0.055
bev.segments=3
box.modifiers.new("Weighted normals","WEIGHTED_NORMAL")

# Camera: vertical framing, front three-quarter view.
bpy.ops.object.camera_add(location=(0,-10,3.0))
camera=bpy.context.object
camera.name="Camera | vertical portrait"
camera.rotation_euler=(math.radians(78),0,0)
camera.data.type='ORTHO'
camera.data.ortho_scale=5.7
bpy.context.scene.camera=camera

# Soft studio lighting.
def area_light(name, loc, power, size, color):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l=bpy.context.object
    l.name=name
    l.data.energy=power
    l.data.shape='DISK'
    l.data.size=size
    l.data.color=color
    l.rotation_euler=(Vector((0,0,2.2))-l.location).to_track_quat('-Z','Y').to_euler()
    return l
area_light("Light | key", ( -4,-5,7), 850, 5.0, (1.0,0.91,0.82))
area_light("Light | fill", (4,-3,4), 500, 4.0, (0.78,0.86,1.0))
area_light("Light | rim", (1,3,6), 1000, 3.0, (1.0,1.0,1.0))

# A small friendly head-bob and root bounce, with interpolation.
scene=bpy.context.scene
scene.frame_start=1
scene.frame_end=150
scene.render.fps=30
for frame, z in ((1,0.0),(38,0.08),(75,0.0),(113,0.08),(150,0.0)):
    root.location.z=z
    root.keyframe_insert(data_path="location", frame=frame, index=2)
for frame, angle in ((1,0.0),(38,math.radians(2)),(75,0.0),(113,math.radians(-2)),(150,0.0)):
    root.rotation_euler[1]=angle
    root.keyframe_insert(data_path="rotation_euler", frame=frame, index=1)

# Render settings: modest CPU preview, vertical composition.
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=16
scene.render.resolution_x=540
scene.render.resolution_y=960
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.constant_rate_factor='MEDIUM'
scene.render.filepath=os.path.abspath("milo_episode001_preview")
scene.world.color=(0.055,0.055,0.065)
scene.render.film_transparent=False

# Save editable project and render animation.
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("milo_episode001.blend"))
bpy.ops.render.render(animation=True)
print("Milo preview render complete.")
