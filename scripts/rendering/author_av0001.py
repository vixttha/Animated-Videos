from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _hex_channel(value: str) -> float:
    channel = int(value, 16) / 255.0
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def _hex_rgba(value: str) -> tuple[float, float, float, float]:
    if len(value) != 7 or not value.startswith("#"):
        raise ValueError("palette colors must be six-digit hexadecimal values")
    return (_hex_channel(value[1:3]), _hex_channel(value[3:5]), _hex_channel(value[5:7]), 1.0)


def build_scene_spec(profile: str) -> dict[str, Any]:
    if profile not in {"preview", "final"}:
        raise ValueError("profile must be preview or final")
    resolution = [640, 360] if profile == "preview" else [1920, 1080]
    return {
        "film_id": "AV-0001",
        "title": "The Seedkeeper",
        "profile": {
            "name": profile, "resolution": resolution, "frame_rate": 24,
            "format": "PNG", "color_mode": "RGB", "bit_depth": 8,
        },
        "timeline": {
            "frame_start": 1, "frame_end": 144, "frame_count": 144,
            "frame_rate": 24, "duration_seconds": 6, "shot_count": 1,
            "audio_required": False,
        },
        "assets": [
            {"asset_id": "AV-0001-CHAR-001", "kind": "mechanical_caretaker", "height_m": 0.55, "width_m": 0.28, "depth_m": 0.22},
            {"asset_id": "AV-0001-RIG-CHAR-001", "kind": "rigid_mechanical_rig", "root_fixed": True, "feet_fixed": True},
            {"asset_id": "AV-0001-ENV-PLANT-001", "kind": "drooping_seedling", "leaf_count_min": 3, "leaf_count_max": 5, "height_m": 0.24},
            {"asset_id": "AV-0001-PROP-POT-001", "kind": "chipped_terracotta_pot", "height_m": 0.19, "top_diameter_m": 0.16, "base_diameter_m": 0.11},
            {"asset_id": "AV-0001-ENV-GREENHOUSE-001", "kind": "compact_greenhouse_corner", "width_m": 2.8, "depth_m": 2.2, "height_m": 1.8},
            {"asset_id": "AV-0001-MAT-001", "kind": "original_pbr_materials_with_controlled_surface_detail"},
            {"asset_id": "AV-0001-LGT-001", "kind": "cool_ambient_and_targeted_warm_spotlight"},
            {"asset_id": "AV-0001-CAM-001", "kind": "static_low_three_quarter_camera", "lens_mm": 45, "height_m": 0.36},
            {"asset_id": "AV-0001-ANIM-001", "kind": "discovery_to_illumination_performance"},
        ],
        "rig": {
            "root_fixed": True, "feet_fixed": True,
            "hierarchy": ["ROOT", "TORSO", "HEAD_YAW", "HEAD_PITCH", "LAMP_SHOULDER", "LAMP_ELBOW", "LAMP_PITCH", "LAMP_HOUSING"],
            "head_yaw_degrees_max": 14, "head_pitch_degrees_max": 6,
            "lamp_shoulder_degrees_max": 40, "lamp_elbow_degrees_max": 55,
            "lamp_pitch_degrees_max": 25,
        },
        "animation": {
            "head_discovery_frame": 36, "head_return_frame": 120,
            "lamp_move_start_frame": 49, "lamp_first_aim_frame": 72,
            "lamp_light_ramp": {"start_frame": 73, "end_frame": 96},
            "inspection_frames": [1, 36, 48, 72, 84, 96, 120, 144],
            "no_plant_growth": True, "no_camera_motion": True,
            "root_and_feet_fixed": True,
        },
        "camera": {"lens_mm": 45, "height_m": 0.36, "dof": False, "motion": False},
        "palette": {
            "greenhouse_shadows": "#314C47", "main_shell": "#93A99C",
            "secondary_shell": "#D4D9C9", "joints": "#35403F",
            "lamp": "#F5D18C", "pot": "#A67854", "leaves": "#799B60",
        },
        "surface_detail": {
            "procedural_only": True, "external_textures": False,
            "enamel_roughness_variation": "subtle", "terracotta_surface": "matte_microtexture",
            "leaf_surface": "restrained_vein_and_microtexture",
        },
        "render_defaults": {
            "engine": "CYCLES", "device": "CPU", "samples": 16,
            "denoising": profile == "final", "adaptive_sampling": False, "cycles_seed": 41,
            "transparent": False, "color_management": "Standard",
            "png_compression": 100, "threads_mode": "AUTO",
        },
        "source_documents": [{"path": path, "blob_sha": sha} for path, sha in SOURCE_DOCUMENTS.items()],
        "rights": {"original_assets_only": True, "audio_required": False, "av_law_001": "unresolved"},
    }


def validate_scene_manifest(spec: dict[str, Any]) -> dict[str, Any]:
    required_ids = {
        "AV-0001-CHAR-001", "AV-0001-RIG-CHAR-001", "AV-0001-ENV-PLANT-001",
        "AV-0001-PROP-POT-001", "AV-0001-ENV-GREENHOUSE-001", "AV-0001-MAT-001",
        "AV-0001-LGT-001", "AV-0001-CAM-001", "AV-0001-ANIM-001",
    }
    assets = spec.get("assets")
    if type(assets) is not list:
        raise ValueError("asset register is incomplete")
    ids = [item.get("asset_id") for item in assets if type(item) is dict]
    if len(ids) != len(set(ids)) or not required_ids.issubset(set(ids)):
        raise ValueError("asset register is incomplete or contains duplicate identities")
    expected_timeline = {
        "frame_start": 1, "frame_end": 144, "frame_count": 144,
        "frame_rate": 24, "duration_seconds": 6, "shot_count": 1,
        "audio_required": False,
    }
    if spec.get("timeline") != expected_timeline:
        raise ValueError("timeline does not match canonical AV-0001 specification")
    rig = spec.get("rig", {})
    if rig.get("root_fixed") is not True or rig.get("feet_fixed") is not True:
        raise ValueError("root and feet must remain fixed")
    if rig.get("hierarchy") != ["ROOT", "TORSO", "HEAD_YAW", "HEAD_PITCH", "LAMP_SHOULDER", "LAMP_ELBOW", "LAMP_PITCH", "LAMP_HOUSING"]:
        raise ValueError("rig hierarchy does not match the canonical mechanical rig")
    if spec.get("animation", {}).get("lamp_light_ramp") != {"start_frame": 73, "end_frame": 96}:
        raise ValueError("lamp light ramp must match storyboard frames 73–96")
    if spec.get("camera") != {"lens_mm": 45, "height_m": 0.36, "dof": False, "motion": False}:
        raise ValueError("camera must match the low static 45 mm specification")
    expected_sources = [{"path": path, "blob_sha": sha} for path, sha in SOURCE_DOCUMENTS.items()]
    if spec.get("source_documents") != expected_sources:
        raise ValueError("all nine exact canonical film source pins must be preserved")
    if spec.get("render_defaults", {}).get("png_compression") != 100:
        raise ValueError("PNG output must use the approved maximum lossless compression setting")
    return {"valid": True, "asset_count": len(assets), "frame_count": 144, "source_document_count": 9}


def _parent_keep_world(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world


def _material(
    bpy, name: str, color: tuple[float, float, float, float], roughness: float,
    metallic: float = 0.0, emission: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0, detail_scale: float = 0.0,
    detail_strength: float = 0.0, detail_distance: float = 0.0,
    transmission: float = 0.0,
):
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = nodes.get("Principled BSDF")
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
        transmission_socket = shader.inputs.get("Transmission Weight") or shader.inputs.get("Transmission")
        if transmission_socket:
            transmission_socket.default_value = transmission
        if detail_scale > 0 and detail_strength > 0 and detail_distance > 0:
            noise = nodes.new("ShaderNodeTexNoise")
            noise.name = f"{name}_Controlled_Surface_Noise"
            noise.inputs["Scale"].default_value = detail_scale
            noise.inputs["Detail"].default_value = 2.0
            bump = nodes.new("ShaderNodeBump")
            bump.name = f"{name}_Subtle_Surface_Bump"
            bump.inputs["Strength"].default_value = detail_strength
            bump.inputs["Distance"].default_value = detail_distance
            links.new(noise.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return material


def _cube(bpy, name, location, dimensions, material, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(material)
    if bevel:
        modifier = obj.modifiers.new(name="Controlled_Radius_Bevel", type="BEVEL")
        modifier.width = bevel
        modifier.segments = 4
        obj.modifiers.new(name="Weighted_Corner_Normals", type="WEIGHTED_NORMAL")
    return obj


def _sphere(bpy, name, location, scale, material, segments=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if material:
        obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def _cylinder_between(bpy, name, start, end, radius, material, vertices=32):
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
    bevel = obj.modifiers.new(name="Link_Edge_Radius", type="BEVEL")
    bevel.width = min(radius * 0.2, 0.002)
    bevel.segments = 2
    obj.modifiers.new(name="Link_Weighted_Normals", type="WEIGHTED_NORMAL")
    return obj


def _empty(bpy, name, location):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_type = "SPHERE"
    obj.empty_display_size = 0.025
    obj.location = location
    return obj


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
        obj.rotation_euler = tuple(math.radians(value) for value in degrees)
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    _set_interpolation(obj)


def _leaf_mesh(bpy, name, base, tip, max_width, material, droop=0.012, depth=0.008):
    from mathutils import Vector
    start, end = Vector(base), Vector(tip)
    direction = end - start
    side = Vector((-direction.z, 0.0, direction.x))
    if side.length < 1e-8:
        side = Vector((0.0, 1.0, 0.0))
    side.normalize()
    vertices = []
    centers = []
    for index in range(7):
        t = index / 6
        center = start.lerp(end, t)
        center.y += math.sin(math.pi * t) * depth
        center.z -= math.sin(math.pi * t) * droop
        width = max_width * (math.sin(math.pi * t) ** 0.72)
        centers.append(center.copy())
        vertices.extend((tuple(center - side * width), tuple(center + side * width)))
    faces = [(2 * index, 2 * index + 1, 2 * index + 3, 2 * index + 2) for index in range(6)]
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(material)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    solidify = obj.modifiers.new(name="Leaf_Thickness", type="SOLIDIFY")
    solidify.thickness = 0.0018
    obj.modifiers.new(name="Leaf_Weighted_Normals", type="WEIGHTED_NORMAL")
    curve = bpy.data.curves.new(f"{name}_Midrib_Curve", type="CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.0011
    curve.bevel_resolution = 2
    spline = curve.splines.new("POLY")
    spline.points.add(len(centers) - 1)
    for point, center in zip(spline.points, centers):
        point.co = (center.x, center.y - 0.001, center.z, 1.0)
    vein = bpy.data.objects.new(f"{name}_Midrib", curve)
    bpy.context.collection.objects.link(vein)
    vein.data.materials.append(material)
    return obj, vein


def _local_parent(obj, parent, location=(0.0, 0.0, 0.0), rotation=(0.0, 0.0, 0.0)):
    obj.parent = parent
    obj.matrix_parent_inverse.identity()
    obj.location = location
    obj.rotation_euler = rotation
    obj.scale = (1.0, 1.0, 1.0)


def build_scene(profile: str, output: Path, manifest_path: Path, engine: str = "CYCLES", samples: int = 16) -> dict[str, Any]:
    import bpy

    spec = build_scene_spec(profile)
    validate_scene_manifest(spec)
    if engine not in {"CYCLES", "BLENDER_EEVEE_NEXT"}:
        raise ValueError("engine must be CYCLES or BLENDER_EEVEE_NEXT")
    if type(samples) is not int or samples < 1 or samples > 256:
        raise ValueError("samples must be an integer between 1 and 256")

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for datablock in list(collection):
            if datablock.users == 0:
                collection.remove(datablock)

    palette = spec["palette"]
    sage = _material(bpy, "AV1_Sage_Enamel", _hex_rgba(palette["main_shell"]), 0.34, 0.18, detail_scale=48, detail_strength=0.035, detail_distance=0.0007)
    ivory = _material(bpy, "AV1_Warm_Ivory", _hex_rgba(palette["secondary_shell"]), 0.38, 0.12, detail_scale=52, detail_strength=0.025, detail_distance=0.0006)
    joint = _material(bpy, "AV1_Dark_Brushed_Metal", _hex_rgba(palette["joints"]), 0.52, 0.62, detail_scale=70, detail_strength=0.045, detail_distance=0.0005)
    mint = _material(bpy, "AV1_Mint_Status", (0.12, 0.55, 0.38, 1.0), 0.25, 0.0, (0.10, 0.72, 0.42, 1.0), 1.2)
    brass = _material(bpy, "AV1_Muted_Brass", (0.19, 0.11, 0.045, 1.0), 0.38, 0.58, detail_scale=64, detail_strength=0.025, detail_distance=0.0004)
    lamp_mat = _material(bpy, "AV1_Warm_Lamp_Lens", _hex_rgba(palette["lamp"]), 0.22, 0.0, _hex_rgba(palette["lamp"]), 1.4)
    terracotta = _material(bpy, "AV1_Chipped_Terracotta", _hex_rgba(palette["pot"]), 0.86, detail_scale=18, detail_strength=0.13, detail_distance=0.0022)
    soil = _material(bpy, "AV1_Soil", (0.025, 0.018, 0.010, 1.0), 0.98, detail_scale=12, detail_strength=0.12, detail_distance=0.003)
    leaf = _material(bpy, "AV1_Matte_Leaf_Green", _hex_rgba(palette["leaves"]), 0.82, detail_scale=38, detail_strength=0.055, detail_distance=0.001)
    concrete = _material(bpy, "AV1_Aged_Concrete", (0.075, 0.105, 0.095, 1.0), 0.92, detail_scale=9, detail_strength=0.12, detail_distance=0.004)
    glass = _material(bpy, "AV1_Greenhouse_Glass", (0.035, 0.075, 0.065, 1.0), 0.24, 0.08, detail_scale=32, detail_strength=0.015, detail_distance=0.0005, transmission=0.32)
    cool = _material(bpy, "AV1_Cool_Metal_Frame", (0.025, 0.055, 0.048, 1.0), 0.48, 0.72, detail_scale=60, detail_strength=0.025, detail_distance=0.0004)

    _cube(bpy, "AV-0001-ENV-GREENHOUSE-001_Floor", (0, 0.05, -0.035), (2.8, 2.2, 0.07), concrete, 0.018)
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
        sole = _cube(bpy, f"AV1_Foot_{side}_Sole", (-0.45 + x, -0.006, 0.008), (0.085, 0.13, 0.012), joint, 0.004)
        _parent_keep_world(sole, robot_root)

    torso_pivot = _empty(bpy, "AV-0001-RIG-CHAR-001_TORSO", (-0.45, 0.0, 0.235))
    _parent_keep_world(torso_pivot, robot_root)
    base = _cube(bpy, "AV1_Base_Chassis", (-0.45, 0.0, 0.085), (0.20, 0.15, 0.08), ivory, 0.025)
    _parent_keep_world(base, torso_pivot)
    torso = _cube(bpy, "AV1_Torso_Sage_Enclosure", (-0.45, 0.0, 0.235), (0.19, 0.14, 0.22), sage, 0.035)
    _parent_keep_world(torso, torso_pivot)
    chest = _cube(bpy, "AV1_Torso_Service_Panel", (-0.45, -0.073, 0.245), (0.105, 0.012, 0.075), ivory, 0.012)
    _parent_keep_world(chest, torso_pivot)
    for side, x in (("L", -0.032), ("R", 0.032)):
        fastener = _sphere(bpy, f"AV1_Service_Panel_Fastener_{side}", (-0.45 + x, -0.081, 0.245), (0.004, 0.0025, 0.004), brass, 16, 8)
        _parent_keep_world(fastener, torso_pivot)
    neck = _sphere(bpy, "AV1_Neck_Joint", (-0.45, 0.0, 0.355), (0.065, 0.062, 0.035), joint)
    _parent_keep_world(neck, torso_pivot)

    head_yaw = _empty(bpy, "AV-0001-RIG-CHAR-001_HEAD_YAW", (-0.45, 0.0, 0.36))
    _parent_keep_world(head_yaw, torso_pivot)
    head_pitch = _empty(bpy, "AV-0001-RIG-CHAR-001_HEAD_PITCH", (-0.45, 0.0, 0.435))
    _parent_keep_world(head_pitch, head_yaw)
    head = _cube(bpy, "AV1_Rounded_Rectangular_Head", (-0.45, 0.0, 0.435), (0.18, 0.15, 0.14), ivory, 0.038)
    _parent_keep_world(head, head_pitch)
    for side, x in (("L", -0.034), ("R", 0.034)):
        eye = _cube(bpy, f"AV1_Mint_Status_Aperture_{side}", (-0.45 + x, -0.078, 0.445), (0.035, 0.008, 0.009), mint, 0.004)
        _parent_keep_world(eye, head_pitch)
    antenna = _cylinder_between(bpy, "AV1_Short_Antenna", (-0.45, 0.0, 0.505), (-0.45, 0.0, 0.535), 0.006, brass, 16)
    _parent_keep_world(antenna, head_pitch)
    antenna_tip = _sphere(bpy, "AV1_Antenna_Tip", (-0.45, 0.0, 0.539), (0.012, 0.012, 0.012), brass)
    _parent_keep_world(antenna_tip, head_pitch)
    _key_rotation(head_yaw, [
        (1, (0, 0, 0)), (36, (0, 0, 10)), (48, (0, 0, 10)),
        (72, (0, 0, 10)), (96, (0, 0, 10)), (120, (0, 0, 2)), (144, (0, 0, 2)),
    ])
    _key_rotation(head_pitch, [
        (1, (0, 0, 0)), (36, (4, 0, 0)), (48, (4, 0, 0)),
        (72, (4, 0, 0)), (96, (4, 0, 0)), (120, (1, 0, 0)), (144, (1, 0, 0)),
    ])
    _key_rotation(torso_pivot, [
        (1, (0, 0, 0)), (48, (0, 0, 0)), (96, (0, 0, 0)),
        (120, (0, 1, 0)), (144, (0, 1, 0)),
    ])

    shoulder = _empty(bpy, "AV-0001-RIG-CHAR-001_LAMP_SHOULDER", (-0.34, 0.0, 0.315))
    _parent_keep_world(shoulder, torso_pivot)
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
    _key_rotation(shoulder, [
        (1, (0, 0, 0)), (48, (0, 0, 0)), (72, (0, -14, 0)),
        (84, (0, -25, 0)), (96, (0, -31, 0)), (120, (0, -28, 0)), (144, (0, -28, 0)),
    ])
    _key_rotation(elbow, [
        (1, (0, 0, 0)), (48, (0, 0, 0)), (72, (0, 22, 0)),
        (84, (0, 34, 0)), (96, (0, 45, 0)), (120, (0, 42, 0)), (144, (0, 42, 0)),
    ])

    lamp_target = _empty(bpy, "AV1_Lamp_Aim_Target", (0.52, 0.0, 0.30))
    lamp_pitch = _empty(bpy, "AV-0001-RIG-CHAR-001_LAMP_PITCH", (-0.105, 0.0, 0.42))
    _parent_keep_world(lamp_pitch, elbow)
    track = lamp_pitch.constraints.new(type="TRACK_TO")
    track.name = "Aim_Maintenance_Lamp_At_Seedling"
    track.target = lamp_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.041, depth=0.064, location=(0, 0, 0))
    lamp_housing = bpy.context.object
    lamp_housing.name = "AV-0001-RIG-CHAR-001_LAMP_HOUSING"
    lamp_housing.data.materials.append(sage)
    bevel = lamp_housing.modifiers.new(name="Lamp_Housing_Radius", type="BEVEL")
    bevel.width = 0.006
    bevel.segments = 4
    lamp_housing.modifiers.new(name="Lamp_Housing_Normals", type="WEIGHTED_NORMAL")
    _local_parent(lamp_housing, lamp_pitch)
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12, major_radius=0.034, minor_radius=0.004, location=(0, 0, -0.031))
    lamp_bezel = bpy.context.object
    lamp_bezel.name = "AV1_Lamp_Brass_Bezel"
    lamp_bezel.data.materials.append(brass)
    _local_parent(lamp_bezel, lamp_pitch, (0, 0, -0.031))
    lens = _sphere(bpy, "AV1_Warm_Emissive_Lens", (0, 0, 0), (0.027, 0.027, 0.006), lamp_mat)
    _local_parent(lens, lamp_pitch, (0, 0, -0.035))
    lamp_data = bpy.data.lights.new("AV1_Maintenance_Lamp_Spot_Data", type="SPOT")
    lamp_data.energy = 0.5
    lamp_data.color = (1.0, 0.70, 0.38)
    lamp_data.spot_size = math.radians(46)
    lamp_data.spot_blend = 0.62
    lamp_data.shadow_soft_size = 0.045
    lamp_spot = bpy.data.objects.new("AV1_Maintenance_Lamp_Spot", lamp_data)
    bpy.context.collection.objects.link(lamp_spot)
    _local_parent(lamp_spot, lamp_pitch, (0, 0, -0.038))
    for frame, energy in ((1, 0.5), (48, 0.5), (72, 0.5), (73, 2.0), (84, 20.0), (96, 52.0), (120, 52.0), (144, 52.0)):
        lamp_data.energy = energy
        lamp_data.keyframe_insert(data_path="energy", frame=frame)
    _set_interpolation(lamp_data)

    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.055, radius2=0.08, depth=0.19, location=(0.52, 0.0, 0.095))
    pot = bpy.context.object
    pot.name = "AV-0001-PROP-POT-001_Terracotta_Pot"
    pot.data.materials.append(terracotta)
    for polygon in pot.data.polygons:
        polygon.use_smooth = True
    solidify = pot.modifiers.new(name="Terracotta_Wall_Thickness", type="SOLIDIFY")
    solidify.thickness = 0.006
    pot_bevel = pot.modifiers.new(name="Terracotta_Rim_Radius", type="BEVEL")
    pot_bevel.width = 0.0025
    pot_bevel.segments = 3
    pot.modifiers.new(name="Terracotta_Weighted_Normals", type="WEIGHTED_NORMAL")
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12, major_radius=0.074, minor_radius=0.006, location=(0.52, 0.0, 0.19))
    pot_rim = bpy.context.object
    pot_rim.name = "AV1_Pot_Rounded_Rim"
    pot_rim.data.materials.append(terracotta)
    soil_disk = _sphere(bpy, "AV1_Pot_Soil", (0.52, 0.0, 0.188), (0.068, 0.068, 0.008), soil)
    stem = _cylinder_between(bpy, "AV1_Seedling_Main_Stem", (0.52, 0.0, 0.19), (0.52, 0.0, 0.37), 0.0045, leaf, 16)
    leaf_specs = [
        ("01", (0.52, 0.0, 0.29), (0.425, -0.015, 0.235), 0.036, 0.015),
        ("02", (0.52, 0.0, 0.30), (0.625, -0.005, 0.245), 0.039, 0.013),
        ("03", (0.52, 0.0, 0.33), (0.455, 0.018, 0.425), 0.032, 0.008),
        ("04", (0.52, 0.0, 0.335), (0.59, 0.026, 0.405), 0.033, 0.009),
        ("05", (0.52, 0.0, 0.35), (0.535, -0.015, 0.445), 0.026, 0.006),
    ]
    for leaf_id, base_point, tip_point, width, droop in leaf_specs:
        branch = _cylinder_between(bpy, f"AV1_Seedling_Branch_{leaf_id}", base_point, (base_point[0] + (tip_point[0] - base_point[0]) * 0.35, base_point[1], base_point[2] + (tip_point[2] - base_point[2]) * 0.35), 0.0024, leaf, 12)
        _leaf_mesh(bpy, f"AV1_Seedling_Leaf_{leaf_id}", base_point, tip_point, width, leaf, droop=droop)

    bpy.ops.object.camera_add(location=(0.0, -2.55, 0.36))
    camera = bpy.context.object
    camera.name = "AV-0001-CAM-001_Master_Camera"
    camera.data.lens = 45
    camera.data.dof.use_dof = False
    from mathutils import Vector
    camera.rotation_euler = (Vector((0.0, 0.0, 0.30)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene = bpy.context.scene
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(-0.8, -1.0, 1.35))
    ambient = bpy.context.object
    ambient.name = "AV1_Cool_Ambient_Fill"
    ambient.data.energy = 180
    ambient.data.color = (0.55, 0.72, 0.78)
    ambient.data.shape = "DISK"
    ambient.data.size = 2.0
    ambient.rotation_euler = (Vector((0.0, 0.0, 0.28)) - ambient.location).to_track_quat("-Z", "Y").to_euler()

    bpy.ops.object.light_add(type="AREA", location=(0.7, 0.25, 1.55))
    rim_light = bpy.context.object
    rim_light.name = "AV1_Soft_Greenhouse_Rim"
    rim_light.data.energy = 55
    rim_light.data.color = (0.72, 0.82, 0.67)
    rim_light.data.size = 1.2
    rim_light.rotation_euler = (Vector((0.0, 0.0, 0.25)) - rim_light.location).to_track_quat("-Z", "Y").to_euler()

    world = bpy.data.worlds.new("AV1_Cool_Greenhouse_World") if not scene.world else scene.world
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = _hex_rgba(palette["greenhouse_shadows"])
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
        "rig": {
            "root_fixed": True, "feet_fixed": True,
            "hierarchy": spec["rig"]["hierarchy"],
            "root": robot_root.name, "torso": torso_pivot.name,
            "head_yaw": head_yaw.name, "head_pitch": head_pitch.name,
            "lamp_shoulder": shoulder.name, "lamp_elbow": elbow.name,
            "lamp_pitch": lamp_pitch.name, "lamp_housing": lamp_housing.name,
        },
        "animation": spec["animation"],
        "camera": {
            "object_name": camera.name, "lens_mm": camera.data.lens,
            "height_m": round(float(camera.location.z), 4),
            "dof": camera.data.dof.use_dof, "motion": False,
        },
        "lighting": {
            "lamp_type": "SPOT", "lamp_object": lamp_spot.name,
            "lamp_target": lamp_target.name, "lamp_ramp_frames": [73, 96],
            "spot_size_degrees": round(math.degrees(lamp_data.spot_size), 3),
            "spot_blend": lamp_data.spot_blend,
        },
        "surface_detail": spec["surface_detail"],
        "render": {
            "engine": engine,
            "device": "CPU" if engine == "CYCLES" else "SOFTWARE_OR_DRIVER",
            "samples": samples if engine == "CYCLES" else None,
            "cycles_seed": spec["render_defaults"]["cycles_seed"],
            "adaptive_sampling": spec["render_defaults"]["adaptive_sampling"],
            "denoising": spec["render_defaults"]["denoising"] if engine == "CYCLES" else None,
            "threads_mode": spec["render_defaults"]["threads_mode"],
            "color_management": spec["render_defaults"]["color_management"],
            "png_compression": spec["render_defaults"]["png_compression"],
            "transparent": False, "fps_base": 1.0, "audio_required": False,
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
    parser = argparse.ArgumentParser(description="Build and independently inspect the original AV-0001 Blender scene.")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--profile", choices=("preview", "final"), default="preview")
    parser.add_argument("--engine", choices=("CYCLES", "BLENDER_EEVEE_NEXT"), default="CYCLES")
    parser.add_argument("--samples", type=int, default=16)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    result = build_scene(args.profile, args.output, args.manifest, args.engine, args.samples)
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(args.output.resolve()), load_ui=False, use_scripts=False)
    from scripts.rendering.inspect_av0001 import inspect_scene
    inspection = inspect_scene(args.output.resolve(), args.manifest.resolve(), args.profile)
    print(json.dumps({
        "status": "scene_authored_and_inspected",
        "film_id": result["film_id"],
        "scene_sha256": result["scene_sha256"],
        "scene_spec_fingerprint_sha256": result["scene_spec_fingerprint_sha256"],
        "asset_count": len(result["asset_ids"]),
        "frame_count": result["timeline"]["frame_count"],
        "inspection": inspection,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
