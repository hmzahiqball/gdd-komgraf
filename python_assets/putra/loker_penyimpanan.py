"""
P-05 · Loker Penyimpanan — Lorong Senja (Putra Suyapratama / 251511056)
Skrip Blender 4.3 Python (bpy) prosedural untuk membentuk lemari loker besi berongga
dengan 3 rak bagian dalam, kaki alas, kisi ventilasi atas/bawah, bingkai label nomor,
gagang krom, engsel, serta OBJEK DAUN PINTU TERPISAH ('DaunPintuLoker') dengan titik
asal (origin) tepat pada sumbu engsel kiri depan agar dapat diputar terbuka 90 derajat
secara halus lewat skrip C# (LockerDoor.cs).

Orientasi:
  - Berdiri di atas Z = 0, bagian depan menghadap -Y di Blender (+Z di Godot).
  - Ukuran metrik nyata: lebar 0.50 m, kedalaman 0.48 m, tinggi 1.75 m.

Penggunaan:
    blender --background --python python_assets/putra/loker_penyimpanan.py
"""

import math
import os
import sys
import bpy
from mathutils import Vector


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
DEFAULT_GLB = os.path.join(
    REPO_ROOT, "godot_project", "assets", "models", "putra", "loker_penyimpanan.glb"
)


def parse_args():
    argv = sys.argv
    args = argv[argv.index("--") + 1 :] if "--" in argv else []
    out_glb = DEFAULT_GLB
    i = 0
    while i < len(args):
        if args[i] == "--out" and i + 1 < len(args):
            out_glb = args[i + 1]
            i += 2
        else:
            i += 1
    return out_glb


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, base_color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*base_color, 1.0)
    mat.metallic = metallic
    mat.roughness = roughness
    return mat


def assign_material(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_bevel(obj, width=0.0025, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def set_smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def add_box(name, loc, scale, mat, bevel_width=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bevel_width > 0.0:
        add_bevel(obj, width=bevel_width, segments=2)
    assign_material(obj, mat)
    return obj


def build_loker_penyimpanan():
    """
    Bangun Loker Penyimpanan berongga (lebar 0.50 m, dalam 0.48 m, tinggi 1.75 m).
    Menghasilkan 2 mesh dalam satu hierarki:
      - BadanLoker (dinding luar, rak dalam, kaki alas, bingkai depan) — origin di (0, 0, 0)
      - DaunPintuLoker (daun pintu, kisi ventilasi, plat nomor, gagang & rumah kunci)
        — origin tepat di sumbu engsel kiri depan (-0.228, -0.232, 0.040)
    """
    mat_body = make_material("Mat_BesiLoker", (0.24, 0.30, 0.36), metallic=0.45, roughness=0.42)
    mat_inner = make_material("Mat_InteriorLoker", (0.16, 0.20, 0.24), metallic=0.35, roughness=0.52)
    mat_door = make_material("Mat_PintuLoker", (0.30, 0.37, 0.44), metallic=0.48, roughness=0.36)
    mat_vent = make_material("Mat_KisiVentilasi", (0.07, 0.09, 0.11), metallic=0.25, roughness=0.55)
    mat_chrome = make_material("Mat_LogamKrom", (0.82, 0.85, 0.88), metallic=0.92, roughness=0.20)
    mat_label = make_material("Mat_LabelNomor", (0.88, 0.86, 0.78), metallic=0.0, roughness=0.48)
    mat_foot = make_material("Mat_KakiKaret", (0.07, 0.07, 0.08), metallic=0.05, roughness=0.72)

    width = 0.50
    depth = 0.48
    height = 1.75
    wall_t = 0.022
    foot_h = 0.040
    body_h = height - foot_h  # 1.71 m
    body_z0 = foot_h
    body_z_mid = body_z0 + body_h * 0.5

    body_parts = []

    # 1. Empat kaki karet/alas di sudut bawah (Z = 0 .. 0.04)
    for fx in (-width * 0.5 + 0.045, width * 0.5 - 0.045):
        for fy in (-depth * 0.5 + 0.045, depth * 0.5 - 0.045):
            body_parts.append(
                add_box("KakiLoker", (fx, fy, foot_h * 0.5), (0.055, 0.055, foot_h), mat_foot, 0.002)
            )

    # 2. Badan lemari berongga: pelat bawah, atas, belakang, dinding kiri, dinding kanan
    body_parts.append(
        add_box(
            "PelatBawah",
            (0.0, 0.0, body_z0 + wall_t * 0.5),
            (width, depth, wall_t),
            mat_body,
            0.002,
        )
    )
    body_parts.append(
        add_box(
            "PelatAtas",
            (0.0, 0.0, height - wall_t * 0.5),
            (width, depth, wall_t),
            mat_body,
            0.002,
        )
    )
    body_parts.append(
        add_box(
            "DindingBelakang",
            (0.0, depth * 0.5 - wall_t * 0.5, body_z_mid),
            (width, wall_t, body_h),
            mat_body,
            0.0015,
        )
    )
    body_parts.append(
        add_box(
            "DindingKiri",
            (-width * 0.5 + wall_t * 0.5, 0.0, body_z_mid),
            (wall_t, depth, body_h),
            mat_body,
            0.0015,
        )
    )
    body_parts.append(
        add_box(
            "DindingKanan",
            (width * 0.5 - wall_t * 0.5, 0.0, body_z_mid),
            (wall_t, depth, body_h),
            mat_body,
            0.0015,
        )
    )

    # 3. Tiga rak penyimpanan bagian dalam (termasuk rak di Z = 1.12 m untuk Surat Petunjuk)
    inner_w = width - 2.0 * wall_t - 0.004
    inner_d = depth - wall_t - 0.040
    for idx, shelf_z in enumerate((0.52, 1.08, 1.42)):
        body_parts.append(
            add_box(
                f"RakDalam_{idx + 1}",
                (0.0, 0.012, shelf_z),
                (inner_w, inner_d, 0.018),
                mat_inner,
                0.0015,
            )
        )

    # 4. Dua silinder engsel tetap di bingkai kiri depan
    hinge_x = -width * 0.5 + wall_t  # -0.228
    hinge_y = -depth * 0.5 + 0.008   # -0.232
    for hz in (0.36, 1.42):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.0085,
            depth=0.055,
            location=(hinge_x, hinge_y, hz),
        )
        hinge_pin = bpy.context.active_object
        assign_material(hinge_pin, mat_chrome)
        set_smooth(hinge_pin)
        body_parts.append(hinge_pin)

    # Gabungkan badan lemari menjadi satu objek 'BadanLoker'
    bpy.ops.object.select_all(action="DESELECT")
    for obj in body_parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = body_parts[0]
    bpy.ops.object.join()
    body_obj = bpy.context.active_object
    body_obj.name = "BadanLoker"

    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # =========================================================================
    # 5. OBJEK DAUN PINTU TERPISAH ('DaunPintuLoker') — origin di engsel kiri!
    # =========================================================================
    door_parts = []
    door_w = width - 2.0 * wall_t - 0.006    # ~0.450 m
    door_h = body_h - 2.0 * wall_t - 0.006   # ~1.660 m
    door_t = 0.020
    door_y = -depth * 0.5 + 0.012            # sejajar dengan bingkai depan (-0.228)
    door_z_mid = body_z_mid                  # 0.895

    # Pelat utama daun pintu
    door_parts.append(
        add_box(
            "PelatPintu",
            (0.0, door_y, door_z_mid),
            (door_w, door_t, door_h),
            mat_door,
            0.003,
        )
    )

    # Kisi ventilasi atas (5 bilah louvre) dan bawah (4 bilah louvre)
    front_face_y = door_y - door_t * 0.5 - 0.0025
    for i in range(5):
        vz = 1.54 - i * 0.028
        door_parts.append(
            add_box(
                f"VentAtas_{i}",
                (0.0, front_face_y, vz),
                (0.28, 0.007, 0.011),
                mat_vent,
                0.001,
            )
        )
    for i in range(4):
        vz = 0.28 - i * 0.028
        door_parts.append(
            add_box(
                f"VentBawah_{i}",
                (0.0, front_face_y, vz),
                (0.28, 0.007, 0.011),
                mat_vent,
                0.001,
            )
        )

    # Bingkai + kartu label nomor loker di bagian atas pintu
    door_parts.append(
        add_box("BingkaiLabel", (0.0, front_face_y, 1.32), (0.115, 0.006, 0.056), mat_chrome, 0.001)
    )
    door_parts.append(
        add_box("KartuLabel", (0.0, front_face_y - 0.002, 1.32), (0.098, 0.004, 0.042), mat_label)
    )

    # Gagang tarik logam krom + pelat rumah kunci di sisi kanan pintu
    handle_x = door_w * 0.5 - 0.055  # +0.170
    door_parts.append(
        add_box("PelatGagang", (handle_x, front_face_y, 0.96), (0.042, 0.008, 0.17), mat_chrome, 0.0015)
    )
    # Pegangan bentuk C menonjol keluar ke -Y
    door_parts.append(
        add_box("GagangAtas", (handle_x, front_face_y - 0.016, 1.015), (0.014, 0.028, 0.014), mat_chrome, 0.0015)
    )
    door_parts.append(
        add_box("GagangBawah", (handle_x, front_face_y - 0.016, 0.915), (0.014, 0.028, 0.014), mat_chrome, 0.0015)
    )
    door_parts.append(
        add_box("GagangBatang", (handle_x, front_face_y - 0.028, 0.965), (0.014, 0.014, 0.114), mat_chrome, 0.002)
    )

    # Lubang kunci silinder kecil di bawah gagang
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=18,
        radius=0.011,
        depth=0.008,
        rotation=(math.radians(90), 0.0, 0.0),
        location=(handle_x, front_face_y - 0.003, 0.855),
    )
    lock_cyl = bpy.context.active_object
    assign_material(lock_cyl, mat_vent)
    set_smooth(lock_cyl)
    door_parts.append(lock_cyl)

    # Gabungkan seluruh komponen daun pintu menjadi 'DaunPintuLoker'
    bpy.ops.object.select_all(action="DESELECT")
    for obj in door_parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = door_parts[0]
    bpy.ops.object.join()
    door_obj = bpy.context.active_object
    door_obj.name = "DaunPintuLoker"

    # Set ORIGIN DaunPintuLoker tepat pada sumbu engsel kiri depan!
    bpy.context.scene.cursor.location = (hinge_x, hinge_y, body_z0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # Jadikan DaunPintuLoker child dari BadanLoker
    door_obj.parent = body_obj
    door_obj.matrix_parent_inverse = body_obj.matrix_world.inverted()

    return body_obj, door_obj


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
    )
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def main():
    out_glb = parse_args()
    clear_scene()
    build_loker_penyimpanan()
    export_glb(out_glb)


if __name__ == "__main__":
    main()
