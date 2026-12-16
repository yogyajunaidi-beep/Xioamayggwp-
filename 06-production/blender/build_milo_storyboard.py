"""
Storyboard build: Milo — The Mirror's Delay (N13), v3.0.
Blender-only render path; no Google Flow dependency.
Creates a vertical 35-second MP4 and editable .blend project.
"""
import bpy, os, runpy, subprocess, shutil
from mathutils import Vector
from math import radians

root = os.path.abspath(os.environ.get("GITHUB_WORKSPACE", "."))
source = os.path.join(root, "06-production/blender/milo_v2_procedural_model_and_rig.py")
out = os.path.join(root, "build")
os.makedirs(out, exist_ok=True)
runpy.run_path(source, run_name="__main__")
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 1050
scene.render.film_transparent = False

def mat(name, color, rough=0.5, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, alpha)
    bs.inputs["Roughness"].default_value = rough
    if alpha < 1:
        bs.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    return m

def cube(name, loc, scale, material, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Rounded edges","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o

# Stage and warm studio lighting
floor_mat=mat("Town square warm floor",(0.22,0.30,0.36))
cube("Stage_Floor",(0,0,-0.12),(12,12,0.2),floor_mat,0.02)
mirror_gold=mat("Mirror frame gold",(0.95,0.52,0.08),0.25,1)
glass=mat("Mirror glass blue",(0.24,0.58,0.78),0.18,0.28)
# Freestanding tall mirror behind/right of Milo; glass is a stylized translucent panel.
cube("Mirror_Glass",(1.35,0.62,1.9),(1.75,0.10,3.55),glass,0.04)
cube("Mirror_Frame_Left",(0.46,0.53,1.9),(0.13,0.18,3.85),mirror_gold)
cube("Mirror_Frame_Right",(2.24,0.53,1.9),(0.13,0.18,3.85),mirror_gold)
cube("Mirror_Frame_Top",(1.35,0.53,3.78),(1.9,0.18,0.14),mirror_gold)
cube("Mirror_Frame_Bottom",(1.35,0.53,0.02),(1.9,0.18,0.14),mirror_gold)

# Duplicate Milo as a second, independently posed character.
original_rig=bpy.data.objects.get("Milo_Basic_Rig")
if original_rig is None:
    raise RuntimeError("Milo_Basic_Rig not found in source model")
original_rig.location.x=-0.95
duplicate_rig=original_rig.copy(); duplicate_rig.data=original_rig.data.copy()
duplicate_rig.name="Milo_Second_Rig"
bpy.context.scene.collection.objects.link(duplicate_rig)
duplicate_rig.location.x=0.95
source_collection=bpy.data.collections.get("MILO_V2_PROCEDURAL_DRAFT")
for obj in list(source_collection.objects):
    if obj == original_rig: continue
    dup=obj.copy()
    if obj.data: dup.data=obj.data
    dup.name="Second_"+obj.name
    source_collection.objects.link(dup)
    if obj.parent == original_rig:
        dup.parent=duplicate_rig
        dup.parent_type=obj.parent_type
        dup.parent_bone=obj.parent_bone
    else:
        dup.parent=None
        dup.location.x += 1.90

# Position the first Milo and second Milo as the two sides of the gag.
# Camera and key/fill lighting.
cam_data=bpy.data.cameras.new("Storyboard_Camera")
cam=bpy.data.objects.new("Storyboard_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(0.55,-12.5,4.2)
target=Vector((0.55,0.15,1.82))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
cam.data.lens=52; scene.camera=cam

def area(name, loc, energy, size):
    data=bpy.data.lights.new(name,"AREA"); obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj); obj.location=loc; obj.data.energy=energy; obj.data.shape="DISK"; obj.data.size=size
    obj.rotation_euler=(Vector((0,0,1.8))-obj.location).to_track_quat("-Z","Y").to_euler()
area("Warm_Key",(2,-5,7),1300,5)
area("Soft_Fill",(-4,-3,4),850,4)
area("Rim_Light",(1,3,6),1100,3)

# Storyboard timing: 0-8, 8-16, 16-24, 24-35 seconds.
# Keyframed pose beats are deliberately simple, editable blocking animation.
def pose_key(rig, frame, bone, rot):
    p=rig.pose.bones.get(bone)
    if p:
        p.rotation_mode="XYZ"; p.rotation_euler=rot
        p.keyframe_insert(data_path="rotation_euler",frame=frame,group=bone)

for rig in (original_rig,duplicate_rig):
    for frame in (1,240,480,720,1050):
        rig.rotation_euler.z=0
        rig.keyframe_insert(data_path="rotation_euler",frame=frame)
    for bone in ("head","spine","arm.L","arm.R"):
        pose_key(rig,1,bone,(0,0,0))
        pose_key(rig,240,bone,(0,0,0))
        pose_key(rig,300,bone,(0,0,radians(16 if rig==original_rig else -16)))
        pose_key(rig,390,bone,(0,0,radians(-16 if rig==original_rig else 16)))
        pose_key(rig,480,bone,(0,0,0))
        pose_key(rig,570,bone,(0,0,radians(22 if rig==original_rig else -22)))
        pose_key(rig,660,bone,(0,0,radians(-22 if rig==original_rig else 22)))
        pose_key(rig,720,bone,(0,0,0))
        pose_key(rig,810,bone,(0,0,radians(10)))
        pose_key(rig,1050,bone,(0,0,0))

# Keep both character actions on the authored storyboard timing.
# Keep Blender's default Bezier interpolation for the authored keyframes.

scene.frame_set(1)
scene.render.image_settings.file_format="PNG"
scene.render.filepath=os.path.join(out,"milo_mirrors_delay_preview.png")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,"milo_mirrors_delay_storyboard.blend"))
bpy.ops.render.render(write_still=True)

# Blender 5 no longer exposes FFMPEG as an image file format.
# Render numbered PNG frames, then encode an H.264 MP4 with system FFmpeg.
ffmpeg = shutil.which("ffmpeg")
if not ffmpeg:
    raise RuntimeError("FFmpeg executable not found; install ffmpeg in the workflow.")
frames_dir = os.path.join(out, "milo_frames")
os.makedirs(frames_dir, exist_ok=True)
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(frames_dir, "frame_")
bpy.ops.render.render(animation=True)
mp4_path = os.path.join(out, "milo_the_mirrors_delay_whatsapp.mp4")
subprocess.run([
    ffmpeg, "-y", "-framerate", str(scene.render.fps),
    "-i", os.path.join(frames_dir, "frame_%04d.png"),
    "-c:v", "libx264", "-preset", "medium", "-crf", "20",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4_path
], check=True)
if not os.path.isfile(mp4_path) or os.path.getsize(mp4_path) == 0:
    raise RuntimeError("FFmpeg did not produce a non-empty MP4.")
print("STORYBOARD_MP4=" + mp4_path)
