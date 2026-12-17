from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DOCUMENTS = {
    "README.md": "bf439952242c7401311078c0d5e217cbc43fd2ea",
    "docs/CREATIVE-SPEC.md": "92ef96b83a7b04a26cb38c8de6366366f040c3a7",
    "docs/ASSET-SPECIFICATIONS.md": "2f2c2a532916f04e63b6cfebd2d8ec175030aec4",
    "docs/STORYBOARD.md": "3b3e75463ea7d487141386785ea463a6c37c0dc7",
    "docs/ANIMATION-BREAKDOWN.md": "5fcb966ad85dc5b87bb7e5db777563d1e5ff2127",
    "docs/SCENE-AND-CAMERA-SPEC.md": "263c0552f907d868b63b0d7f9df9d24297cb51f6",
    "docs/PRODUCTION-AND-ACCEPTANCE.md": "b7b3fd13941e12b2955019b39bbf6b9b444e51a8",
    "docs/RIGHTS-REGISTER.md": "e6b6c6764c9ee155dbde08583ccb6d096e4d8e5a",
    "records/film.json": "4abacd25daf6757c5811b01b14ad93b6fb3e4620",
}


def _canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_scene_spec(profile: str) -> dict[str, Any]:
    if profile not in {"preview", "final"}:
        raise ValueError("profile must be preview or final")
    resolution = [640, 360] if profile == "preview" else [1920, 1080]
    spec = {
        "film_id": "AV-0001",
        "title": "The Seedkeeper",
        "profile": {"name": profile, "resolution": resolution, "frame_rate": 24, "format": "PNG", "color_mode": "RGB", "bit_depth": 8},
        "timeline": {
            "frame_start": 1, "frame_end": 144, "frame_count": 144,
            "frame_rate": 24, "duration_seconds": 6, "shot_count": 1, "audio_required": False,
        },
        "assets": [
            {"asset_id": "AV-0001-CHAR-001", "kind": "mechanical_caretaker", "height_m": 0.55, "width_m": 0.28, "depth_m": 0.22},
            {"asset_id": "AV-0001-RIG-CHAR-001", "kind": "rigid_mechanical_rig", "root_fixed": True, "feet_fixed": True},
            {"asset_id": "AV-0001-ENV-PLANT-001", "kind": "struggling_seedling", "leaf_count_min": 3, "leaf_count_max": 5, "height_m": 0.24},
            {"asset_id": "AV-0001-PROP-POT-001", "kind": "terracotta_pot", "height_m": 0.19, "top_diameter_m": 0.16, "base_diameter_m": 0.11},
            {"asset_id": "AV-0001-ENV-GREENHOUSE-001", "kind": "compact_greenhouse_corner", "width_m": 2.8, "depth_m": 2.2, "height_m": 1.8},
            {"asset_id": "AV-0001-MAT-001", "kind": "original_procedural_materials"},
            {"asset_id": "AV-0001-LGT-001", "kind": "cool_ambient_and_warm_maintenance_lamp"},
            {"asset_id": "AV-0001-CAM-001", "kind": "single_low_three_quarter_camera", "lens_mm": 45},
            {"asset_id": "AV-0001-ANIM-001", "kind": "discovery_to_illumination_performance"},
        ],
        "rig": {
            "root_fixed": True, "feet_fixed": True,
            "hierarchy": ["ROOT", "TORSO", "HEAD_YAW", "HEAD_PITCH", "LAMP_SHOULDER", "LAMP_ELBOW", "LAMP_PITCH", "LAMP_HOUSING"],
            "head_yaw_degrees_max": 14, "head_pitch_degrees_max": 6,
        },
        "animation": {
            "lamp_light_ramp": {"start_frame": 73, "end_frame": 96},
            "inspection_frames": [1, 36, 48, 72, 84, 96, 120, 144],
            "no_plant_growth": True,
            "no_camera_motion": True,
        },
        "palette": {
            "greenhouse_shadows": "#314C47", "main_shell": "#93A99C",
            "secondary_shell": "#D4D9C9", "joints": "#35403F",
            "lamp": "#F5D18C", "pot": "#A67854", "leaves": "#799B60",
        },
        "render_defaults": {
            "engine": "CYCLES", "device": "CPU", "samples": 16,
            "denoising": False, "adaptive_sampling": False, "cycles_seed": 41,
            "transparent": False, "color_management": "Standard",
            "png_compression": 100, "threads_mode": "AUTO",
        },
        "source_documents": [{"path": path, "blob_sha": sha} for path, sha in SOURCE_DOCUMENTS.items()],
        "rights": {"original_assets_only": True, "audio_required": False, "av_law_001": "unresolved"},
    }
    validate_scene_manifest(spec)
    return spec


def validate_scene_manifest(spec: dict[str, Any]) -> dict[str, Any]:
    required_ids = {
        "AV-0001-CHAR-001", "AV-0001-RIG-CHAR-001", "AV-0001-ENV-PLANT-001",
        "AV-0001-PROP-POT-001", "AV-0001-ENV-GREENHOUSE-001", "AV-0001-MAT-001",
        "AV-0001-LGT-001", "AV-0001-CAM-001", "AV-0001-ANIM-001",
    }
    assets = spec.get("assets")
    if type(assets) is not list or not required_ids.issubset({item.get("asset_id") for item in assets if type(item) is dict}):
        raise ValueError("asset register is incomplete")
    timeline = spec.get("timeline", {})
    if timeline != {
        "frame_start": 1, "frame_end": 144, "frame_count": 144,
        "frame_rate": 24, "duration_seconds": 6, "shot_count": 1, "audio_required": False,
    }:
        raise ValueError("timeline does not match canonical AV-0001 specification")
    if spec.get("rig", {}).get("root_fixed") is not True or spec.get("rig", {}).get("feet_fixed") is not True:
        raise ValueError("root and feet must remain fixed")
    if spec.get("animation", {}).get("lamp_light_ramp") != {"start_frame": 73, "end_frame": 96}:
        raise ValueError("lamp light ramp must match storyboard frames 73–96")
    if len(spec.get("source_documents", [])) != 9:
        raise ValueError("all nine canonical film source documents must be pinned")
    if spec.get("render_defaults", {}).get("png_compression") != 100:
        raise ValueError("PNG output must use the approved maximum lossless compression setting")
    return {"valid": True, "asset_count": len(assets), "frame_count": 144}


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _parent_keep_world(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world


def _material(bpy, name: str, color: tuple[float, float, float, float], roughness: float, metallic: float = 0.0, emission: tuple[float, float, float, float] | None = None, emission_strength: float = 0.0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader:
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = roughness
        shader.inputs["Metallic"].default_value = metallic
        emission_socket = shader.inputs.get("Emission Color") or shader.inputs.get("Emission")
        if emission is not None and emission_socket:
            emission_socket.default_value = emission
        strength_socket = shader.inputs.get("Emission Strength")
        if strength_socket:
            strength_socket.default_value = emission_strength
    return material


def _cube(bpy, name, location, dimensions, material, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new(name="Controlled_Edge_Bevel", type="BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        obj.modifiers.new(name="Weighted_Corner_Normals", type="WEIGHTED_NORMAL")
    if material:
        obj.data.materials.append(material)
    return obj


def _sphere(bpy, name, location, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if material:
        obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def _cylinder_between(bpy, name, start, end, radius, material, vertices=24):
    from mathutils import Vector
    start_v, end_v = Vector(start), Vector(end)
    direction = end_v - start_v
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=direction.length, location=(start_v + end_v) / 2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    if material:
        obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def _empty(bpy, name, location):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_type = "SPHERE"
    obj.empty_display_size = 0.025
    obj.location = location
    return obj


def _look_at(obj, target):
    from mathutils import Vector
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def _set_interpolation(obj, interpolation="BEZIER"):
    animation = getattr(obj, "animation_data", None)
    action = getattr(animation, "action", None) if animation else None
    slot = getattr(animation, "action_slot", None) if animation else None
    if not action or not slot:
        return
    for layer in action.layers:
        for strip in layer.strips:
            if strip.type == "KEYFRAME":
                bag = strip.channelbag(slot)
                if bag:
                    for curve in bag.fcurves:
                        for key in curve.keyframe_points:
                            key.interpolation = interpolation


def _key_rotation(obj, values):
    for frame, degrees in values:
        obj.rotation_euler = (math.radians(degrees[0]), math.radians(degrees[1]), math.radians(degrees[2]))
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    _set_interpolation(obj)


def build_scene(profile: str, output: Path, manifest_path: Path, engine: str = "CYCLES", samples: int = 16) -> dict[str, Any]:
    import bpy

    spec = build_scene_spec(profile)
    if engine not in {"CYCLES", "BLENDER_EEVEE_NEXT"}:
        raise ValueError("engine must be CYCLES or BLENDER_EEVEE_NEXT")
    if samples < 1 or samples > 256:
        raise ValueError("samples must be between 1 and 256")

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for datablock in list(collection):
            if datablock.users == 0:
                collection.remove(datablock)

    sage = _material(bpy, "AV1_Sage_Enamel", (0.36, 0.50, 0.43, 1), 0.34, 0.18)
    ivory = _material(bpy, "AV1_Warm_Ivory", (0.72, 0.75, 0.66, 1), 0.38, 0.12)
    joint = _material(bpy, "AV1_Dark_Brushed_Metal", (0.075, 0.095, 0.09, 1), 0.52, 0.62)
    mint = _material(bpy, "AV1_Mint_Status", (0.25, 0.85, 0.68, 1), 0.25, 0.0, (0.18, 0.95, 0.65, 1), 1.8)
    brass = _material(bpy, "AV1_Muted_Brass", (0.48, 0.34, 0.17, 1), 0.38, 0.58)
    lamp_mat = _material(bpy, "AV1_Warm_Lamp_Lens", (0.9, 0.72, 0.4, 1), 0.22, 0.0, (1.0, 0.63, 0.28, 1), 2.0)
    terracotta = _material(bpy, "AV1_Chipped_Terracotta", (0.42, 0.22, 0.12, 1), 0.86)
    soil = _material(bpy, "AV1_Soil", (0.075, 0.055, 0.035, 1), 0.98)
    leaf = _material(bpy, "AV1_Matte_Leaf_Green", (0.22, 0.36, 0.14, 1), 0.82)
    concrete = _material(bpy, "AV1_Aged_Concrete", (0.16, 0.20, 0.18, 1), 0.92)
    glass = _material(bpy, "AV1_Greenhouse_Glass", (0.20, 0.31, 0.29, 1), 0.28, 0.12)
    cool = _material(bpy, "AV1_Cool_Metal_Frame", (0.07, 0.12, 0.11, 1), 0.48, 0.72)

    floor = _cube(bpy, "AV-0001-ENV-GREENHOUSE-001_Floor", (0, 0.05, -0.035), (2.8, 2.2, 0.07), concrete, 0.018)
    _cube(bpy, "AV1_Greenhouse_Back_Glass", (0, 1.08, 0.86), (2.8, 0.035, 1.72), glass, 0.008)
    _cube(bpy, "AV1_Greenhouse_Right_Glass", (1.34, 0.02, 0.86), (0.035, 2.1, 1.72), glass, 0.008)
    for x in (-1.25, -0.62, 0.02, 0.66, 1.28):
        _cube(bpy, f"AV1_Back_Rib_{x:.2f}", (x, 1.045, 0.86), (0.025, 0.055, 1.78), cool, 0.008)
    for z in (0.18, 0.82, 1.55):
        _cube(bpy, f"AV1_Back_Crossbar_{z:.2f}", (0, 1.035, z), (2.75, 0.06, 0.025), cool, 0.008)
    for y in (-0.8, 0.0, 0.8):
        _cube(bpy, f"AV1_Side_Rib_{y:.2f}", (1.31, y, 0.86), (0.05, 0.025, 1.78), cool, 0.008)

    robot_root = _empty(bpy, "AV-0001-CHAR-001_ROOT", (-0.45, 0.0, 0.0))
    feet = []
    for side, x in (("L", -0.055), ("R", 0.055)):
        foot = _cube(bpy, f"AV1_Foot_{side}", (-0.45 + x, 0.0, 0.023), (0.10, 0.15, 0.046), joint, 0.018)
        _parent_keep_world(foot, robot_root)
        feet.append(foot)
    base = _cube(bpy, "AV1_Base_Chassis", (-0.45, 0.0, 0.085), (0.20, 0.15, 0.08), ivory, 0.025)
    _parent_keep_world(base, robot_root)
    torso = _cube(bpy, "AV1_Torso_Sage_Enclosure", (-0.45, 0.0, 0.235), (0.19, 0.14, 0.22), sage, 0.035)
    _parent_keep_world(torso, robot_root)
    chest = _cube(bpy, "AV1_Torso_Service_Panel", (-0.45, -0.073, 0.245), (0.105, 0.012, 0.075), ivory, 0.012)
    _parent_keep_world(chest, robot_root)
    joint_band = _sphere(bpy, "AV1_Neck_Joint", (-0.45, 0.0, 0.355), (0.065, 0.062, 0.035), joint)
    _parent_keep_world(joint_band, robot_root)

    head_pivot = _empty(bpy, "AV-0001-RIG-CHAR-001_HEAD_YAW", (-0.45, 0.0, 0.36))
    _parent_keep_world(head_pivot, robot_root)
    head = _cube(bpy, "AV1_Rounded_Rectangular_Head", (-0.45, 0.0, 0.435), (0.18, 0.15, 0.14), ivory, 0.038)
    _parent_keep_world(head, head_pivot)
    for side, x in (("L", -0.034), ("R", 0.034)):
        eye = _cube(bpy, f"AV1_Mint_Status_Aperture_{side}", (-0.45 + x, -0.078, 0.445), (0.035, 0.008, 0.009), mint, 0.004)
        _parent_keep_world(eye, head_pivot)
    antenna = _cylinder_between(bpy, "AV1_Short_Antenna", (-0.45, 0.0, 0.505), (-0.45, 0.0, 0.535), 0.006, brass, 16)
    _parent_keep_world(antenna, head_pivot)
    antenna_tip = _sphere(bpy, "AV1_Antenna_Tip", (-0.45, 0.0, 0.539), (0.012, 0.012, 0.012), brass)
    _parent_keep_world(antenna_tip, head_pivot)
    _key_rotation(head_pivot, [(1, (0, 0, 0)), (36, (0, 0, 10)), (48, (0, 0, 10)), (72, (0, 0, 10)), (144, (0, 0, 10))])

    shoulder = _empty(bpy, "AV-0001-RIG-CHAR-001_LAMP_SHOULDER", (-0.34, 0.0, 0.315))
    _parent_keep_world(shoulder, robot_root)
    elbow = _empty(bpy, "AV-0001-RIG-CHAR-001_LAMP_ELBOW", (-0.23, 0.0, 0.375))
    _parent_keep_world(elbow, shoulder)
    upper = _cylinder_between(bpy, "AV1_Lamp_Upper_Link", (-0.34, 0.0, 0.315), (-0.23, 0.0, 0.375), 0.014, joint)
    _parent_keep_world(upper, shoulder)
    shoulder_cap = _sphere(bpy, "AV1_Lamp_Shoulder_Cover", (-0.34, 0.0, 0.315), (0.028, 0.028, 0.028), brass)
    _parent_keep_world(shoulder_cap, shoulder)
    forearm = _cylinder_between(bpy, "AV1_Lamp_Forearm_Link", (-0.23, 0.0, 0.375), (-0.12, 0.0, 0.415), 0.012, joint)
    _parent_keep_world(forearm, elbow)
    elbow_cover = _sphere(bpy, "AV1_Lamp_Elbow_Cover", (-0.23, 0.0, 0.375), (0.024, 0.024, 0.024), brass)
    _parent_keep_world(elbow_cover, elbow)
    lamp_head = _sphere(bpy, "AV1_Maintenance_Lamp_Housing", (-0.105, 0.0, 0.42), (0.045, 0.04, 0.035), sage)
    _parent_keep_world(lamp_head, elbow)
    lamp_lens = _sphere(bpy, "AV1_Warm_Emissive_Lens", (-0.105, -0.038, 0.42), (0.028, 0.008, 0.024), lamp_mat)
    _parent_keep_world(lamp_lens, elbow)
    _key_rotation(shoulder, [(1, (0, 0, 0)), (72, (0, 0, 0)), (84, (0, -14, 0)), (96, (0, -28, 0)), (120, (0, -25, 0)), (144, (0, -25, 0))])
    _key_rotation(elbow, [(1, (0, 0, 0)), (72, (0, 0, 0)), (84, (0, 8, 0)), (96, (0, 18, 0)), (120, (0, 15, 0)), (144, (0, 15, 0))])

    lamp_data = bpy.data.lights.new("AV1_Maintenance_Lamp_Light", type="POINT")
    lamp_data.energy = 2.0
    lamp_data.color = (1.0, 0.70, 0.38)
    lamp_data.shadow_soft_size = 0.13
    lamp_object = bpy.data.objects.new("AV1_Maintenance_Lamp_Light", lamp_data)
    bpy.context.collection.objects.link(lamp_object)
    lamp_object.location = (-0.105, -0.055, 0.42)
    _parent_keep_world(lamp_object, lamp_head)
    for frame, energy in ((1, 2.0), (72, 2.0), (73, 3.0), (84, 22.0), (96, 52.0), (120, 52.0), (144, 52.0)):
        lamp_data.energy = energy
        lamp_data.keyframe_insert(data_path="energy", frame=frame)
    _set_interpolation(lamp_data)

    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.055, radius2=0.08, depth=0.19, location=(0.52, 0.0, 0.095))
    pot = bpy.context.object
    pot.name = "AV-0001-PROP-POT-001_Terracotta_Pot"
    pot.data.materials.append(terracotta)
    solidify = pot.modifiers.new(name="Terracotta_Wall_Thickness", type="SOLIDIFY")
    solidify.thickness = 0.006
    rim = _cube(bpy, "AV1_Pot_Rim", (0.52, 0.0, 0.19), (0.16, 0.16, 0.018), terracotta, 0.012)
    soil_disk = _sphere(bpy, "AV1_Pot_Soil", (0.52, 0.0, 0.188), (0.068, 0.068, 0.008), soil)
    stem = _cylinder_between(bpy, "AV1_Seedling_Main_Stem", (0.52, 0.0, 0.19), (0.52, 0.0, 0.36), 0.006, leaf, 12)
    leaves = [
        ((0.47, -0.005, 0.29), (0.055, 0.018, 0.095), (0, -34, -18)),
        ((0.57, 0.0, 0.30), (0.058, 0.018, 0.09), (0, 38, 18)),
        ((0.48, 0.0, 0.35), (0.05, 0.016, 0.085), (0, -24, 24)),
        ((0.56, 0.0, 0.355), (0.05, 0.016, 0.08), (0, 28, -20)),
    ]
    for index, (location, scale, rotation) in enumerate(leaves, start=1):
        obj = _sphere(bpy, f"AV1_Seedling_Leaf_{index:02d}", location, scale, leaf)
        obj.rotation_euler = tuple(math.radians(value) for value in rotation)

    bpy.ops.object.camera_add(location=(0.0, -2.55, 0.62))
    camera = bpy.context.object
    camera.name = "AV-0001-CAM-001_Master_Camera"
    camera.data.lens = 45
    camera.data.dof.use_dof = False
    _look_at(camera, (0.0, 0.0, 0.30))
    scene = bpy.context.scene
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(-0.8, -1.0, 1.35))
    ambient = bpy.context.object
    ambient.name = "AV1_Cool_Ambient_Fill"
    ambient.data.energy = 180
    ambient.data.color = (0.55, 0.72, 0.78)
    ambient.data.shape = "DISK"
    ambient.data.size = 2.0
    _look_at(ambient, (0.0, 0.0, 0.28))

    bpy.ops.object.light_add(type="AREA", location=(0.7, 0.25, 1.55))
    rim_light = bpy.context.object
    rim_light.name = "AV1_Soft_Greenhouse_Rim"
    rim_light.data.energy = 55
    rim_light.data.color = (0.72, 0.82, 0.67)
    rim_light.data.size = 1.2
    _look_at(rim_light, (0.0, 0.0, 0.25))

    world = bpy.data.worlds.new("AV1_Cool_Greenhouse_World") if not scene.world else scene.world
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = (0.055, 0.085, 0.075, 1.0)
        background.inputs["Strength"].default_value = 0.32

    scene.render.engine = engine
    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.seed = spec["render_defaults"]["cycles_seed"]
        scene.cycles.use_denoising = spec["render_defaults"]["denoising"]
        scene.cycles.use_adaptive_sampling = spec["render_defaults"]["adaptive_sampling"]
    scene.render.threads_mode = spec["render_defaults"]["threads_mode"]
    scene.render.resolution_x, scene.render.resolution_y = spec["profile"]["resolution"]
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 144
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = spec["render_defaults"]["png_compression"]
    scene.render.film_transparent = False
    scene.view_settings.view_transform = spec["render_defaults"]["color_management"]
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.render.filepath = "//renders/frame_"
    scene.frame_set(1)
    scene["animolume_film_id"] = "AV-0001"
    scene["animolume_scene_spec_sha256"] = _canonical_hash(spec)
    scene["animolume_source_commit"] = "5589a6a6e19e3818b6782d1f1538c43ff6eacaa7"

    output = Path(output).resolve()
    manifest_path = Path(manifest_path).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    manifest = {
        "schema_version": "1.0.0",
        "film_id": "AV-0001",
        "title": "The Seedkeeper",
        "profile": spec["profile"],
        "timeline": spec["timeline"],
        "asset_ids": [asset["asset_id"] for asset in spec["assets"]],
        "object_names": sorted(obj.name for obj in scene.objects),
        "rig": {"root_fixed": True, "feet_fixed": True, "head_pivot": head_pivot.name, "lamp_shoulder": shoulder.name, "lamp_elbow": elbow.name},
        "animation": spec["animation"],
        "render": {
            "engine": engine,
            "device": "CPU" if engine == "CYCLES" else "SOFTWARE_OR_DRIVER",
            "samples": samples if engine == "CYCLES" else None,
            "cycles_seed": spec["render_defaults"]["cycles_seed"],
            "adaptive_sampling": spec["render_defaults"]["adaptive_sampling"],
            "denoising": spec["render_defaults"]["denoising"],
            "threads_mode": spec["render_defaults"]["threads_mode"],
            "color_management": spec["render_defaults"]["color_management"],
            "png_compression": spec["render_defaults"]["png_compression"],
            "transparent": False,
            "fps_base": 1.0,
            "audio_required": False,
        },
        "source_documents": spec["source_documents"],
        "scene_spec_fingerprint_sha256": _canonical_hash(spec),
        "authoring_script_sha256": _file_sha256(Path(__file__)),
        "scene_sha256": _file_sha256(output),
        "blender_version": bpy.app.version_string,
        "rights": spec["rights"],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the original AV-0001 Blender scene from its pinned specification.")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--profile", choices=("preview", "final"), default="preview")
    parser.add_argument("--engine", choices=("CYCLES", "BLENDER_EEVEE_NEXT"), default="CYCLES")
    parser.add_argument("--samples", type=int, default=16)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    result = build_scene(args.profile, args.output, args.manifest, args.engine, args.samples)
    print(json.dumps({"status": "scene_authored", "film_id": result["film_id"], "scene_sha256": result["scene_sha256"], "scene_spec_fingerprint_sha256": result["scene_spec_fingerprint_sha256"], "asset_count": len(result["asset_ids"]), "frame_count": result["timeline"]["frame_count"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
