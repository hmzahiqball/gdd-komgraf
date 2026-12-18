"""
P-02 · Kartu Akses Ruang Staf — Lorong Senja (Putra Suyapratama / 251511056)
Skrip Blender 4.3 Python (bpy) prosedural untuk membentuk kartu akses ID staf
ber-bevel dengan strip identitas, chip emas, foto profil, strip magnetik belakang,
klip logam, dan tali lanyard kontras, lalu mengekspor ke .glb.

Penggunaan:
    blender --background --python python_assets/putra/kartu_akses.py
    blender --background --python python_assets/putra/kartu_akses.py -- --preview docs/assets_list/previews/P02_kartu_akses_blender.png
"""

import math
import os
import sys
import bpy
from mathutils import Vector


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
DEFAULT_GLB = os.path.join(
    REPO_ROOT, "godot_project", "assets", "models", "putra", "kartu_akses.glb"
)


def parse_args():
    argv = sys.argv
    args = argv[argv.index("--") + 1 :] if "--" in argv else []
    out_glb = DEFAULT_GLB
    preview_path = None
    i = 0
    while i < len(args):
        if args[i] == "--out" and i + 1 < len(args):
            out_glb = args[i + 1]
            i += 2
        elif args[i] == "--preview" and i + 1 < len(args):
            preview_path = args[i + 1]
            i += 2
        else:
            i += 1
    return out_glb, preview_path


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, base_color, metallic=0.0, roughness=0.4, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def assign_material(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_bevel(obj, width=0.001, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_kartu_akses():
    """Bangun Kartu Akses Ruang Staf (berbaring di atas meja, skala realistis ~0.12 m)."""
    mat_card_white = make_material("Mat_KartuPutih", (0.94, 0.95, 0.97), metallic=0.0, roughness=0.22)
    mat_header_teal = make_material("Mat_HeaderStaf", (0.03, 0.24, 0.28), metallic=0.05, roughness=0.30)
    mat_accent_amber = make_material(
        "Mat_AksenJingga",
        (0.88, 0.40, 0.06),
        metallic=0.0,
        roughness=0.32,
        emission=(0.95, 0.45, 0.08),
        emission_strength=0.2,
    )
    mat_chip_gold = make_material("Mat_ChipEmas", (0.90, 0.72, 0.25), metallic=0.90, roughness=0.22)
    mat_magstrip = make_material("Mat_StripMagnetik", (0.06, 0.06, 0.07), metallic=0.15, roughness=0.35)
    mat_clip_metal = make_material("Mat_KlipLogam", (0.80, 0.82, 0.85), metallic=0.92, roughness=0.24)
    mat_lanyard = make_material("Mat_TaliLanyard", (0.04, 0.16, 0.30), metallic=0.0, roughness=0.72)
    mat_photo_bg = make_material("Mat_FotoBg", (0.76, 0.82, 0.88), metallic=0.0, roughness=0.45)
    mat_text_bar = make_material("Mat_TeksBar", (0.20, 0.24, 0.30), metallic=0.0, roughness=0.40)

    parts = []
    card_w = 0.072  # X
    card_h = 0.106  # Y
    card_t = 0.0032  # Z
    card_z = 0.0022

    # 1. Pelat kartu utama ber-bevel
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, card_z))
    card = bpy.context.active_object
    card.name = "PelatKartu"
    card.scale = (card_w, card_h, card_t)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(card, width=0.001, segments=2)
    assign_material(card, mat_card_white)
    parts.append(card)

    top_z = card_z + card_t * 0.5 + 0.00035

    # 2. Strip header atas (identitas Ruang Staf)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.036, top_z))
    header = bpy.context.active_object
    header.scale = (card_w - 0.003, 0.028, 0.0007)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(header, mat_header_teal)
    parts.append(header)

    # Garis aksen jingga senja di bawah header
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.020, top_z))
    accent = bpy.context.active_object
    accent.scale = (card_w - 0.003, 0.0045, 0.0007)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(accent, mat_accent_amber)
    parts.append(accent)

    # 3. Kotak foto profil + siluet sederhana
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.017, -0.006, top_z))
    photo = bpy.context.active_object
    photo.scale = (0.026, 0.032, 0.0007)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(photo, mat_photo_bg)
    parts.append(photo)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0055, depth=0.0008, location=(-0.017, 0.000, top_z + 0.0003))
    head_icon = bpy.context.active_object
    assign_material(head_icon, mat_header_teal)
    parts.append(head_icon)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.017, -0.013, top_z + 0.0003))
    body_icon = bpy.context.active_object
    body_icon.scale = (0.016, 0.011, 0.0008)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(body_icon, mat_header_teal)
    parts.append(body_icon)

    # 4. Chip RFID emas di sisi kanan
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.016, 0.002, top_z + 0.0001))
    chip = bpy.context.active_object
    chip.scale = (0.015, 0.012, 0.0009)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(chip, width=0.0003, segments=1)
    assign_material(chip, mat_chip_gold)
    parts.append(chip)

    # Baris teks identitas di bawah chip & foto
    bar_specs = [
        (0.016, -0.012, 0.026, 0.0032),
        (0.013, -0.019, 0.020, 0.0026),
        (0.000, -0.036, 0.056, 0.0040),
        (0.000, -0.044, 0.042, 0.0025),
    ]
    for bx, by, bw, bh in bar_specs:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, top_z))
        bar = bpy.context.active_object
        bar.scale = (bw, bh, 0.0006)
        bpy.ops.object.transform_apply(scale=True)
        assign_material(bar, mat_text_bar)
        parts.append(bar)

    # 5. Strip magnetik di sisi belakang kartu
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.026, card_z - card_t * 0.5 - 0.00025))
    mag = bpy.context.active_object
    mag.scale = (card_w - 0.003, 0.014, 0.0005)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(mag, mat_magstrip)
    parts.append(mag)

    # 6. Klip penjepit logam di ujung atas kartu
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.056, card_z + 0.0005))
    clip = bpy.context.active_object
    clip.scale = (0.014, 0.014, 0.0055)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(clip, width=0.001, segments=2)
    assign_material(clip, mat_clip_metal)
    parts.append(clip)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.007,
        minor_radius=0.0015,
        major_segments=24,
        minor_segments=10,
        location=(0.0, 0.068, card_z + 0.0005),
    )
    clip_ring = bpy.context.active_object
    assign_material(clip_ring, mat_clip_metal)
    parts.append(clip_ring)

    # 7. Tali lanyard melengkung rapi di belakang kartu (Bezier Curve -> Mesh)
    curve_data = bpy.data.curves.new(name="LanyardCurve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.extrude = 0.0055
    curve_data.bevel_depth = 0.0009
    curve_data.resolution_u = 16

    spline = curve_data.splines.new("NURBS")
    spline.use_endpoint_u = True
    pts = [
        (0.0, 0.072, card_z + 0.001),
        (0.018, 0.095, card_z + 0.002),
        (0.048, 0.106, card_z + 0.0015),
        (0.064, 0.082, card_z + 0.0015),
        (0.055, 0.048, card_z + 0.0015),
        (0.025, 0.090, card_z + 0.0045),
        (-0.022, 0.112, card_z + 0.002),
        (-0.052, 0.092, card_z + 0.0015),
        (-0.032, 0.074, card_z + 0.0015),
        (0.0, 0.072, card_z + 0.001),
    ]
    spline.points.add(len(pts) - 1)
    for idx, (px, py, pz) in enumerate(pts):
        spline.points[idx].co = (px, py, pz, 1.0)
        spline.points[idx].tilt = math.radians(90)

    lanyard_curve_obj = bpy.data.objects.new("TaliLanyard", curve_data)
    bpy.context.collection.objects.link(lanyard_curve_obj)
    bpy.ops.object.select_all(action="DESELECT")
    lanyard_curve_obj.select_set(True)
    bpy.context.view_layer.objects.active = lanyard_curve_obj
    bpy.ops.object.convert(target="MESH")
    lanyard_mesh = bpy.context.active_object
    assign_material(lanyard_mesh, mat_lanyard)
    parts.append(lanyard_mesh)

    # Gabungkan semua bagian menjadi satu objek
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    badge_obj = bpy.context.active_object
    badge_obj.name = "KartuAksesStaf"

    # Posisikan alas tepat di Z = 0 dan pusat X/Y di (0, 0)
    bbox = [badge_obj.matrix_world @ Vector(c) for c in badge_obj.bound_box]
    min_x, max_x = min(v.x for v in bbox), max(v.x for v in bbox)
    min_y, max_y = min(v.y for v in bbox), max(v.y for v in bbox)
    min_z = min(v.z for v in bbox)

    badge_obj.location = Vector((-(min_x + max_x) * 0.5, -(min_y + max_y) * 0.5, -min_z))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    return badge_obj


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
    )
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def render_studio_preview(target_obj, preview_path):
    os.makedirs(os.path.dirname(preview_path), exist_ok=True)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.resolution_x = 800
    scene.render.resolution_y = 540
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.045, 0.052, 0.072, 1.0)
    bg.inputs["Strength"].default_value = 0.75

    # Alas meja dosen kayu
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    mat_floor = make_material("Mat_MejaDosen", (0.17, 0.12, 0.085), metallic=0.0, roughness=0.58)
    assign_material(floor, mat_floor)

    # Key light hangat senja
    bpy.ops.object.light_add(type="AREA", location=(0.24, -0.22, 0.30))
    key_light = bpy.context.active_object
    key_light.data.energy = 15.0
    key_light.data.size = 0.30
    key_light.data.color = (1.0, 0.88, 0.72)
    key_light.rotation_euler = (math.radians(40), math.radians(10), math.radians(38))

    # Fill light sejuk
    bpy.ops.object.light_add(type="AREA", location=(-0.26, 0.22, 0.24))
    rim_light = bpy.context.active_object
    rim_light.data.energy = 7.0
    rim_light.data.size = 0.35
    rim_light.data.color = (0.68, 0.82, 1.0)
    rim_light.rotation_euler = (math.radians(-45), math.radians(-12), math.radians(-145))

    bbox = [target_obj.matrix_world @ Vector(c) for c in target_obj.bound_box]
    center = sum(bbox, Vector()) / 8.0

    bpy.ops.object.camera_add(location=(0.14, -0.22, 0.21))
    cam = bpy.context.active_object
    cam.data.lens = 55
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    scene.render.filepath = preview_path
    bpy.ops.render.render(write_still=True)
    print(f"[OK] Pratinjau PNG selesai: {preview_path}")


def main():
    out_glb, preview_path = parse_args()
    clear_scene()
    badge_obj = build_kartu_akses()
    export_glb(out_glb)
    if preview_path:
        render_studio_preview(badge_obj, preview_path)


if __name__ == "__main__":
    main()
