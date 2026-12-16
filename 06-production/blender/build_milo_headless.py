"""
Headless build entrypoint for Milo v2 procedural draft.
Executed by GitHub Actions after installing Blender.
"""
import bpy
import os
import runpy

root = os.path.abspath(os.environ.get("GITHUB_WORKSPACE", "."))
script = os.path.join(root, "06-production/blender/milo_v2_procedural_model_and_rig.py")
out = os.path.join(root, "build")
os.makedirs(out, exist_ok=True)

runpy.run_path(script, run_name="__main__")

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(out, "milo_v2_preview.png")
scene.render.film_transparent = False

# Add a simple studio floor, camera and lights for a useful preview.
def material(name, color, roughness=0.7):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = roughness
    return m

floor_mat = material("Preview floor", (0.16, 0.19, 0.24))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.02))
bpy.context.object.name = "Preview_Floor"
bpy.context.object.data.materials.append(floor_mat)

cam_data = bpy.data.cameras.new("Preview_Camera")
cam = bpy.data.objects.new("Preview_Camera", cam_data)
bpy.context.scene.collection.objects.link(cam)
cam.location = (5.6, -10.5, 4.4)
target = bpy.mathutils.Vector((0, 0, 1.8)) if hasattr(bpy, "mathutils") else None
if target is None:
    from mathutils import Vector
    target = Vector((0, 0, 1.8))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 55
scene.camera = cam

def area(name, loc, energy, size, target=(0,0,1.7)):
    from mathutils import Vector
    data = bpy.data.lights.new(name, "AREA")
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.data.energy = energy
    obj.data.shape = "DISK"
    obj.data.size = size
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

area("Preview_Key", (2,-5,7), 1000, 5)
area("Preview_Fill", (-4,-2,4), 650, 4)
scene.render.image_settings.color_mode = "RGBA"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "milo_v2_procedural_draft.blend"))
bpy.ops.render.render(write_still=True)
print("BUILD_OUTPUT_DIR=" + out)
