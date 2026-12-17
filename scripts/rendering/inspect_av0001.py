from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _matrix_values(matrix):
    return tuple(tuple(float(value) for value in row) for row in matrix)


def _matrices_close(left, right, tolerance=1e-6):
    return all(abs(a - b) <= tolerance for row_a, row_b in zip(left, right) for a, b in zip(row_a, row_b))


def inspect_scene(scene_path: Path, manifest_path: Path, profile: str) -> dict:
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view

    scene_path = Path(scene_path)
    manifest_path = Path(manifest_path)
    if scene_path.is_symlink() or not scene_path.is_file() or manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError("scene and manifest must be regular files")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scene = bpy.context.scene
    errors = []
    from scripts.rendering.render_job_contract import EXPECTED_SOURCE_DOCUMENTS
    expected_sources = [{"path": path, "blob_sha": sha} for path, sha in EXPECTED_SOURCE_DOCUMENTS.items()]
    if manifest.get("source_documents") != expected_sources:
        errors.append("manifest does not contain the exact nine canonical source pins")
    if manifest.get("profile", {}).get("name") != profile:
        errors.append("manifest profile does not match the selected render profile")
    if manifest.get("object_names") != sorted(obj.name for obj in scene.objects):
        errors.append("manifest object inventory does not match the saved Blender scene")
    if scene.get("animolume_source_commit") != "5589a6a6e19e3818b6782d1f1538c43ff6eacaa7":
        errors.append("scene is not bound to the pinned AV-0001 source commit")
    if profile not in {"preview", "final"}:
        errors.append("unsupported profile")
    if manifest.get("film_id") != "AV-0001" or scene.get("animolume_film_id") != "AV-0001":
        errors.append("film identity mismatch")
    if manifest.get("scene_sha256") != _sha256(scene_path):
        errors.append("saved Blender scene hash does not match its manifest")
    if manifest.get("render", {}).get("engine") != scene.render.engine:
        errors.append("manifest render engine does not match the saved scene")
    if manifest.get("authoring_script_sha256") != _sha256(ROOT / "scripts/rendering/author_av0001.py"):
        errors.append("authoring script fingerprint mismatch")
    if scene.get("animolume_scene_spec_sha256") != manifest.get("scene_spec_fingerprint_sha256"):
        errors.append("scene specification fingerprint mismatch")
    if manifest.get("source_documents") is None or len(manifest["source_documents"]) != 9:
        errors.append("nine canonical source pins are not recorded")
    if manifest.get("timeline", {}).get("frame_count") != 144:
        errors.append("manifest frame count is not 144")
    if scene.frame_start != 1 or scene.frame_end != 144 or scene.render.fps != 24 or scene.render.fps_base != 1.0:
        errors.append("scene timeline is not frames 1–144 at 24 FPS")
    expected_size = (640, 360) if profile == "preview" else (1920, 1080)
    if (scene.render.resolution_x, scene.render.resolution_y) != expected_size or scene.render.resolution_percentage != 100:
        errors.append("scene resolution does not match the selected profile")
    if scene.render.image_settings.file_format != "PNG" or scene.render.image_settings.color_mode != "RGB" or scene.render.image_settings.color_depth != "8":
        errors.append("scene output is not lossless RGB8 PNG")
    if scene.render.image_settings.compression != 100 or scene.render.film_transparent is not False:
        errors.append("scene PNG compression/transparency settings differ from the approved profile")
    if scene.view_settings.view_transform != "Standard":
        errors.append("scene color management is not pinned to Standard")
    if scene.camera is None or abs(scene.camera.data.lens - 45.0) > 1e-4:
        errors.append("scene camera is missing or not 45 mm")
    elif not 0.32 <= float(scene.camera.matrix_world.translation.z) <= 0.40:
        errors.append("camera height is outside the specified 0.32–0.40 m low-angle range")
    if scene.render.engine == "CYCLES":
        if scene.cycles.device != "CPU" or scene.cycles.samples != 16:
            errors.append("Cycles must use the benchmarked CPU/16-sample profile")
        expected_denoising = profile == "final"
        if scene.cycles.use_denoising is not expected_denoising or scene.cycles.use_adaptive_sampling is not False:
            errors.append("Cycles denoising/adaptive-sampling settings differ from the selected profile")

    names = {obj.name for obj in scene.objects}
    required = {
        "AV-0001-CHAR-001_ROOT",
        "AV-0001-RIG-CHAR-001_TORSO",
        "AV-0001-RIG-CHAR-001_HEAD_YAW",
        "AV-0001-RIG-CHAR-001_HEAD_PITCH",
        "AV-0001-RIG-CHAR-001_LAMP_SHOULDER",
        "AV-0001-RIG-CHAR-001_LAMP_ELBOW",
        "AV-0001-RIG-CHAR-001_LAMP_PITCH",
        "AV-0001-RIG-CHAR-001_LAMP_HOUSING",
        "AV1_Maintenance_Lamp_Spot",
        "AV1_Lamp_Aim_Target",
        "AV-0001-CAM-001_Master_Camera",
        "AV-0001-PROP-POT-001_Terracotta_Pot",
    }
    if not required.issubset(names):
        errors.append(f"scene is missing required objects: {sorted(required - names)}")
    leaf_names = [name for name in names if name.startswith("AV1_Seedling_Leaf_") and not name.endswith("_Midrib")]
    if not 3 <= len(leaf_names) <= 5:
        errors.append("seedling must contain three to five individually modeled leaves")

    def obj(name):
        return bpy.data.objects.get(name)

    root = obj("AV-0001-CHAR-001_ROOT")
    torso = obj("AV-0001-RIG-CHAR-001_TORSO")
    head_yaw = obj("AV-0001-RIG-CHAR-001_HEAD_YAW")
    head_pitch = obj("AV-0001-RIG-CHAR-001_HEAD_PITCH")
    shoulder = obj("AV-0001-RIG-CHAR-001_LAMP_SHOULDER")
    elbow = obj("AV-0001-RIG-CHAR-001_LAMP_ELBOW")
    lamp_pitch = obj("AV-0001-RIG-CHAR-001_LAMP_PITCH")
    lamp_housing = obj("AV-0001-RIG-CHAR-001_LAMP_HOUSING")
    camera = scene.camera
    if all((root, torso, head_yaw, head_pitch, shoulder, elbow, lamp_pitch, lamp_housing)):
        parent_pairs = [
            (torso, root), (head_yaw, torso), (head_pitch, head_yaw),
            (shoulder, torso), (elbow, shoulder), (lamp_pitch, elbow),
            (lamp_housing, lamp_pitch),
        ]
        if any(child.parent != parent for child, parent in parent_pairs):
            errors.append("mechanical rig parent hierarchy does not match the canonical pivots")
        feet = [obj("AV1_Foot_L"), obj("AV1_Foot_R")]
        if any(foot is None or foot.parent != root for foot in feet):
            errors.append("both feet must be fixed children of the root")

    inspection_frames = [1, 36, 48, 72, 84, 96, 120, 144]
    fixed_objects = [root, obj("AV1_Foot_L"), obj("AV1_Foot_R"), camera, obj("AV1_Lamp_Aim_Target")]
    fixed_objects = [item for item in fixed_objects if item is not None]
    baseline = {}
    for frame in inspection_frames:
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        for item in fixed_objects:
            current = _matrix_values(item.matrix_world)
            if item.name not in baseline:
                baseline[item.name] = current
            elif not _matrices_close(baseline[item.name], current):
                errors.append(f"{item.name} moved despite its fixed-transform requirement")
                break

    if head_yaw and head_pitch and shoulder and elbow:
        scene.frame_set(36)
        yaw_discovery = math.degrees(head_yaw.rotation_euler.z)
        pitch_discovery = math.degrees(head_pitch.rotation_euler.x)
        scene.frame_set(120)
        yaw_return = math.degrees(head_yaw.rotation_euler.z)
        if not 8.0 <= yaw_discovery <= 14.0 or not 0.0 <= yaw_return <= 4.0:
            errors.append("head discovery/return animation does not match the storyboard")
        if not 3.0 <= pitch_discovery <= 6.0:
            errors.append("head pitch does not lower its gaze toward the seedling")
        scene.frame_set(72)
        shoulder_72 = abs(math.degrees(shoulder.rotation_euler.y))
        elbow_72 = abs(math.degrees(elbow.rotation_euler.y))
        scene.frame_set(96)
        shoulder_96 = abs(math.degrees(shoulder.rotation_euler.y))
        elbow_96 = abs(math.degrees(elbow.rotation_euler.y))
        if shoulder_72 < 10.0 or shoulder_96 <= shoulder_72 or elbow_72 < 15.0 or elbow_96 < 35.0:
            errors.append("lamp arm does not reach the specified first and final aim poses")

    spot = obj("AV1_Maintenance_Lamp_Spot")
    target = obj("AV1_Lamp_Aim_Target")
    if spot and target:
        for frame in (72, 84, 96, 120):
            scene.frame_set(frame)
            bpy.context.view_layer.update()
            direction = spot.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))
            target_direction = (target.matrix_world.translation - spot.matrix_world.translation).normalized()
            if direction.dot(target_direction) < 0.97:
                errors.append(f"maintenance spotlight does not aim at the seedling at frame {frame}")
                break
        light_data = spot.data
        scene.frame_set(72)
        energy_72 = light_data.energy
        scene.frame_set(73)
        energy_73 = light_data.energy
        scene.frame_set(96)
        energy_96 = light_data.energy
        if not energy_72 < energy_73 < energy_96:
            errors.append("warm lamp energy ramp does not begin at frame 73 and rise through frame 96")

    camera_matrix = _matrix_values(camera.matrix_world) if camera else None
    if camera:
        scene.frame_set(1)
        bpy.context.view_layer.update()
        framing_objects = [
            obj("AV1_Rounded_Rectangular_Head"),
            obj("AV-0001-RIG-CHAR-001_LAMP_HOUSING"),
            obj("AV-0001-PROP-POT-001_Terracotta_Pot"),
        ] + [obj(name) for name in leaf_names]
        for item in (entry for entry in framing_objects if entry is not None):
            for corner in item.bound_box:
                projected = world_to_camera_view(scene, camera, item.matrix_world @ Vector(corner))
                if projected.z <= 0 or not 0.01 <= projected.x <= 0.99 or not 0.01 <= projected.y <= 0.99:
                    errors.append(f"critical object {item.name} falls outside the camera frame")
                    break

    for name in ("AV1_Foot_L", "AV1_Foot_R", "AV-0001-CHAR-001_ROOT", "AV-0001-CAM-001_Master_Camera"):
        item = obj(name)
        if item and item.animation_data is not None:
            errors.append(f"{name} must not contain animation curves")
    for name in leaf_names:
        item = obj(name)
        if item and item.animation_data is not None:
            errors.append(f"{name} must not have growth or transform animation")
    if scene.sequence_editor and any(strip.type == "SOUND" for strip in scene.sequence_editor.strips_all):
        errors.append("silent AV-0001 scene must not contain audio strips")
    external_images = [
        image.filepath for image in bpy.data.images
        if image.source == "FILE" and image.filepath and not image.packed_file
    ]
    if external_images:
        errors.append("scene contains unpinned external image textures")

    for material_name in ("AV1_Sage_Enamel", "AV1_Chipped_Terracotta", "AV1_Matte_Leaf_Green"):
        material = bpy.data.materials.get(material_name)
        if not material or not material.use_nodes:
            errors.append(f"required procedural PBR material is missing: {material_name}")
            continue
        node_types = {node.type for node in material.node_tree.nodes}
        if "TEX_NOISE" not in node_types or "BUMP" not in node_types:
            errors.append(f"controlled surface microdetail is missing: {material_name}")
    glass = bpy.data.materials.get("AV1_Greenhouse_Glass")
    if glass and glass.use_nodes:
        shader = glass.node_tree.nodes.get("Principled BSDF")
        transmission = shader.inputs.get("Transmission Weight") or shader.inputs.get("Transmission") if shader else None
        if transmission is None or float(transmission.default_value) < 0.2:
            errors.append("greenhouse glass must use restrained transmission")

    if errors:
        raise ValueError("AV-0001 scene inspection failed: " + "; ".join(errors))
    return {
        "status": "scene_inspection_passed",
        "profile": profile,
        "resolution": list(expected_size),
        "frame_count": 144,
        "camera_height_m": round(float(camera.matrix_world.translation.z), 4) if camera else None,
        "camera_lens_mm": float(camera.data.lens) if camera else None,
        "leaf_count": len(leaf_names),
        "fixed_objects": [item.name for item in fixed_objects],
        "inspection_frames": inspection_frames,
        "lamp_target_alignment": "passed",
        "head_discovery_and_return": "passed",
        "root_and_feet_stability": "passed",
        "procedural_surface_detail": "passed",
        "audio_streams": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Independently inspect the saved AV-0001 Blender scene.")
    parser.add_argument("--scene", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--profile", choices=("preview", "final"), required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(args.scene.resolve()), load_ui=False, use_scripts=False)
    print(json.dumps(inspect_scene(args.scene, args.manifest, args.profile), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
