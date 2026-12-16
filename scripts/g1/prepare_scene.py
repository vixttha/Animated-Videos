import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
parser = argparse.ArgumentParser()
parser.add_argument("--source-blend", required=True)
parser.add_argument("--scene-out", required=True)
parser.add_argument("--report", required=True)
ns = parser.parse_args(args)

bpy.ops.wm.open_mainfile(filepath=str(Path(ns.source_blend).resolve()), load_ui=False, use_scripts=False)
scene = bpy.context.scene
meshes = [obj for obj in scene.objects if obj.type == "MESH"]
if len(meshes) != 1:
    raise RuntimeError(f"Expected exactly one BART-converted mesh; found {len(meshes)}")
cube = meshes[0]
cube.name = "G1_Cube"
cube.rotation_mode = "XYZ"
coords = [cube.matrix_world @ vertex.co for vertex in cube.data.vertices]
mins = [min(v[i] for v in coords) for i in range(3)]
maxs = [max(v[i] for v in coords) for i in range(3)]
extents = [maxs[i] - mins[i] for i in range(3)]
centers = [(maxs[i] + mins[i]) / 2 for i in range(3)]
if any(abs(x - 1.0) > 1e-4 for x in extents) or any(abs(x) > 1e-4 for x in centers):
    raise RuntimeError(f"BART cube dimensions/center mismatch: extents={extents}, centers={centers}")

mat = bpy.data.materials.new("G1_Matte_Blue")
mat.diffuse_color = (0.12, 0.34, 0.52, 1.0)
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if bsdf:
    bsdf.inputs["Base Color"].default_value = (0.12, 0.34, 0.52, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.48
cube.data.materials.clear()
cube.data.materials.append(mat)

bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0.0, 0.0, -0.5))
floor = bpy.context.object
floor.name = "G1_Neutral_Floor"
floor_mat = bpy.data.materials.new("G1_Floor_Matte")
floor_mat.diffuse_color = (0.22, 0.24, 0.27, 1.0)
floor_mat.use_nodes = True
floor_bsdf = floor_mat.node_tree.nodes.get("Principled BSDF")
if floor_bsdf:
    floor_bsdf.inputs["Base Color"].default_value = (0.22, 0.24, 0.27, 1.0)
    floor_bsdf.inputs["Roughness"].default_value = 0.8
floor.data.materials.append(floor_mat)

bpy.ops.object.camera_add(location=(3.4, -4.4, 2.8))
camera = bpy.context.object
camera.name = "G1_Camera"
camera.rotation_euler = (Vector((0.0, 0.0, 0.0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 50
scene.camera = camera

bpy.ops.object.light_add(type="AREA", location=(2.5, -3.0, 4.0))
light = bpy.context.object
light.name = "G1_Area_Light"
light.data.energy = 650
light.data.shape = "DISK"
light.data.size = 4.0
light.rotation_euler = (Vector((0.0, 0.0, 0.0)) - light.location).to_track_quat("-Z", "Y").to_euler()

if scene.world is None:
    scene.world = bpy.data.worlds.new("G1_World")
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get("Background")
if background:
    background.inputs["Color"].default_value = (0.075, 0.09, 0.12, 1.0)
    background.inputs["Strength"].default_value = 0.35

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.seed = 123
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.fps_base = 1.0
scene.frame_start = 1
scene.frame_end = 24
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.image_settings.compression = 15
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
# Explicitly choose the neutral look only when exposed by this Blender build.
try:
    looks = {item.identifier for item in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items}
    if "None" in looks:
        scene.view_settings.look = "None"
except Exception:
    pass

cube.rotation_euler.z = 0.0
cube.keyframe_insert(data_path="rotation_euler", frame=1)
cube.rotation_euler.z = math.radians(90.0)
cube.keyframe_insert(data_path="rotation_euler", frame=24)
if not cube.animation_data or not cube.animation_data.action:
    raise RuntimeError("Blender did not create an animation action.")
action = cube.animation_data.action
slot = getattr(cube.animation_data, "action_slot", None)
if slot is None:
    raise RuntimeError("Blender animation action has no assigned action slot.")
channelbags = []
for layer in action.layers:
    for strip in layer.strips:
        if strip.type == "KEYFRAME":
            bag = strip.channelbag(slot)
            if bag is not None:
                channelbags.append(bag)
fcurves = [curve for bag in channelbags for curve in bag.fcurves]
z_curve = next((fc for fc in fcurves if fc.data_path == "rotation_euler" and fc.array_index == 2), None)
if z_curve is None:
    raise RuntimeError("Cube Z-rotation F-curve was not created.")
for key in z_curve.keyframe_points:
    key.interpolation = "LINEAR"
key_values = sorted((round(float(key.co.x), 6), float(key.co.y)) for key in z_curve.keyframe_points)
if len(key_values) != 2 or key_values[0][0] != 1.0 or key_values[1][0] != 24.0:
    raise RuntimeError(f"Unexpected Z-rotation keyframes: {key_values}")
if abs(key_values[0][1]) > 1e-6 or abs(key_values[1][1] - math.pi / 2) > 1e-4:
    raise RuntimeError(f"Unexpected Z-rotation values: {key_values}")
if any(key.interpolation != "LINEAR" for key in z_curve.keyframe_points):
    raise RuntimeError("Z-rotation interpolation is not linear.")
scene.frame_set(1)
scene.render.filepath = "//frames/frame_"
scene_out = Path(ns.scene_out).resolve()
scene_out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(scene_out))
report = {
    "blender_version": bpy.app.version_string,
    "engine": scene.render.engine,
    "device": scene.cycles.device,
    "samples": scene.cycles.samples,
    "seed": scene.cycles.seed,
    "resolution": [scene.render.resolution_x, scene.render.resolution_y],
    "fps": scene.render.fps,
    "frame_range": [scene.frame_start, scene.frame_end],
    "cube_name": cube.name,
    "cube_extent": extents,
    "cube_center": centers,
    "mesh_objects": len([o for o in scene.objects if o.type == "MESH"]),
    "linear_interpolation_verified": all(key.interpolation == "LINEAR" for key in z_curve.keyframe_points),
    "rotation_z_keyframes": key_values,
}
Path(ns.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
