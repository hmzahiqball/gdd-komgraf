"""
P-01 · Kunci Lobi Utama — Lorong Senja (Putra Suyapratama / 251511056)
Skrip Blender 4.3 Python (bpy) prosedural untuk membentuk kunci logam kuningan
dengan kepala kunci berlubang, batang silinder, bahu pembatas, 3 gerigi bertingkat,
cincin gantungan, dan tag penanda "LOBI", lalu mengekspor ke .glb.

Penggunaan:
    blender --background --python python_assets/putra/kunci_lobi.py
    blender --background --python python_assets/putra/kunci_lobi.py -- --preview docs/assets_list/previews/P01_kunci_lobi_blender.png
"""

import math
import os
import sys
import bpy
from mathutils import Vector


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
DEFAULT_GLB = os.path.join(
    REPO_ROOT, "godot_project", "assets", "models", "putra", "kunci_lobi.glb"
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


def add_bevel(obj, width=0.0012, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def set_smooth_auto(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def build_kunci_lobi():
    """Bangun Kunci Lobi Utama dengan skala metrik nyata (panjang ~0.16 m) berbaring di atas Z = 0."""
    mat_brass = make_material(
        "Mat_KuninganTerang",
        base_color=(0.92, 0.72, 0.22),
        metallic=0.88,
        roughness=0.22,
    )
    mat_brass_dark = make_material(
        "Mat_KuninganGelap",
        base_color=(0.68, 0.48, 0.14),
        metallic=0.85,
        roughness=0.35,
    )
    mat_tag = make_material(
        "Mat_TagLobi",
        base_color=(0.40, 0.035, 0.035),
        metallic=0.05,
        roughness=0.42,
    )
    mat_ring = make_material(
        "Mat_CincinBaja",
        base_color=(0.78, 0.80, 0.83),
        metallic=0.92,
        roughness=0.25,
    )

    parts = []
    center_z = 0.0065  # Ketengah batang kunci agar alas menyentuh Z=0

    # 1. Kepala kunci (bow) — silinder pipih + lubang boolean
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=0.024, depth=0.006, location=(-0.052, 0.0, center_z)
    )
    bow = bpy.context.active_object
    bow.name = "KepalaKunci"
    bow.scale = (1.15, 0.92, 1.0)
    bpy.ops.object.transform_apply(scale=True)

    # Lubang tengah kepala kunci
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=0.0095, depth=0.02, location=(-0.060, 0.0, center_z)
    )
    hole = bpy.context.active_object
    hole.scale = (1.1, 0.85, 1.0)
    bpy.ops.object.transform_apply(scale=True)

    bool_mod = bow.modifiers.new(name="CutHole", type="BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.object = hole
    bpy.context.view_layer.objects.active = bow
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(hole, do_unlink=True)

    add_bevel(bow, width=0.001, segments=2)
    assign_material(bow, mat_brass)
    parts.append(bow)

    # Cincin dekoratif tipis di sisi kepala kunci
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.020,
        minor_radius=0.0022,
        major_segments=32,
        minor_segments=12,
        location=(-0.052, 0.0, center_z),
    )
    rim = bpy.context.active_object
    rim.scale = (1.12, 0.90, 1.2)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(rim, mat_brass_dark)
    set_smooth_auto(rim)
    parts.append(rim)

    # 2. Leher / Bahu pembatas (collar)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=0.0072,
        depth=0.008,
        rotation=(0.0, math.radians(90), 0.0),
        location=(-0.022, 0.0, center_z),
    )
    collar = bpy.context.active_object
    assign_material(collar, mat_brass_dark)
    set_smooth_auto(collar)
    parts.append(collar)

    # 3. Batang silinder utama kunci
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=0.0046,
        depth=0.095,
        rotation=(0.0, math.radians(90), 0.0),
        location=(0.026, 0.0, center_z),
    )
    shaft = bpy.context.active_object
    assign_material(shaft, mat_brass)
    set_smooth_auto(shaft)
    parts.append(shaft)

    # Alur penguat di atas batang
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.024, 0.0, center_z + 0.0038))
    ridge = bpy.context.active_object
    ridge.scale = (0.082, 0.0032, 0.0022)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(ridge, mat_brass_dark)
    parts.append(ridge)

    # Ujung tumpul batang kunci
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=10, radius=0.0046, location=(0.0735, 0.0, center_z)
    )
    tip = bpy.context.active_object
    assign_material(tip, mat_brass)
    set_smooth_auto(tip)
    parts.append(tip)

    # 4. Tiga gerigi kunci bertingkat (bitting)
    teeth_specs = [
        (0.032, 0.015, 0.009),
        (0.048, 0.020, 0.011),
        (0.064, 0.017, 0.008),
    ]
    for idx, (tx, depth_y, width_x) in enumerate(teeth_specs):
        bpy.ops.mesh.primitive_cube_add(
            size=1.0, location=(tx, -(0.004 + depth_y * 0.5), center_z)
        )
        tooth = bpy.context.active_object
        tooth.name = f"Gerigi_{idx + 1}"
        tooth.scale = (width_x, depth_y, 0.0048)
        bpy.ops.object.transform_apply(scale=True)
        add_bevel(tooth, width=0.0007, segments=2)
        assign_material(tooth, mat_brass)
        parts.append(tooth)

    # 5. Cincin gantungan & Tag penanda merah "LOBI" agar mencolok di meja Ruang Staf
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.012,
        minor_radius=0.0016,
        major_segments=28,
        minor_segments=10,
        location=(-0.080, 0.006, center_z + 0.001),
        rotation=(math.radians(12), 0.0, math.radians(15)),
    )
    keyring = bpy.context.active_object
    assign_material(keyring, mat_ring)
    set_smooth_auto(keyring)
    parts.append(keyring)

    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(-0.106, 0.016, center_z),
        rotation=(0.0, 0.0, math.radians(-18)),
    )
    tag = bpy.context.active_object
    tag.scale = (0.036, 0.019, 0.0045)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(tag, width=0.0012, segments=2)
    assign_material(tag, mat_tag)
    parts.append(tag)

    # Gabungkan semua komponen menjadi satu objek bersih
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    key_obj = bpy.context.active_object
    key_obj.name = "KunciLobiUtama"

    # Geser agar titik terendah tepat di Z = 0 dan pusat X/Y di (0, 0)
    bbox = [key_obj.matrix_world @ Vector(corner) for corner in key_obj.bound_box]
    min_x = min(v.x for v in bbox)
    max_x = max(v.x for v in bbox)
    min_y = min(v.y for v in bbox)
    max_y = max(v.y for v in bbox)
    min_z = min(v.z for v in bbox)

    key_obj.location = Vector((-(min_x + max_x) * 0.5, -(min_y + max_y) * 0.5, -min_z))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Origin tepat di (0, 0, 0) (alas tengah)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    return key_obj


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
    """Tambahkan studio floor, kamera, dan lighting senja-hangat khusus untuk pratinjau PNG."""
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

    # World background gelap-hangat ala Lorong Senja
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.045, 0.052, 0.072, 1.0)
    bg.inputs["Strength"].default_value = 0.7

    # Alas meja kayu gelap
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    mat_floor = make_material("Mat_AlasStudio", (0.14, 0.11, 0.09), metallic=0.0, roughness=0.55)
    assign_material(floor, mat_floor)

    # Key light hangat (lampu meja senja)
    bpy.ops.object.light_add(type="AREA", location=(0.22, -0.22, 0.28))
    key_light = bpy.context.active_object
    key_light.data.energy = 14.0
    key_light.data.size = 0.25
    key_light.data.color = (1.0, 0.86, 0.65)
    key_light.rotation_euler = (math.radians(42), math.radians(10), math.radians(38))

    # Rim light kebiruan dingin untuk kontras logam
    bpy.ops.object.light_add(type="AREA", location=(-0.25, 0.24, 0.20))
    rim_light = bpy.context.active_object
    rim_light.data.energy = 8.0
    rim_light.data.size = 0.30
    rim_light.data.color = (0.62, 0.78, 1.0)
    rim_light.rotation_euler = (math.radians(-50), math.radians(-15), math.radians(-140))

    # Kamera close-up 3/4 mengarah tepat ke pusat objek
    bbox = [target_obj.matrix_world @ Vector(c) for c in target_obj.bound_box]
    center = sum(bbox, Vector()) / 8.0

    bpy.ops.object.camera_add(location=(0.18, -0.26, 0.21))
    cam = bpy.context.active_object
    cam.data.lens = 50
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    scene.render.filepath = preview_path
    bpy.ops.render.render(write_still=True)
    print(f"[OK] Pratinjau PNG selesai: {preview_path}")


def main():
    out_glb, preview_path = parse_args()
    clear_scene()
    key_obj = build_kunci_lobi()
    export_glb(out_glb)
    if preview_path:
        render_studio_preview(key_obj, preview_path)


if __name__ == "__main__":
    main()
