"""
H-06 · Kursi Kuliah Lipat Mahasiswa (Model FTR 747) — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk kursi kuliah rangka pipa krom dengan bantalan hitam, meja tulis samping kanan
berlekuk ergonomis (boolean), penyangga segitiga, dan rak kawat kolong tas.

Penggunaan:
    blender --background --python python_assets/hilmi/kursi_kuliah.py
"""

import math
import os
import bpy


def get_repo_root():
    if "__file__" in globals():
        script_dir = os.path.dirname(os.path.abspath(__file__))
        candidate = os.path.abspath(os.path.join(script_dir, "..", ".."))
        if os.path.isdir(os.path.join(candidate, "godot_project")):
            return candidate
    return os.getcwd()


REPO_ROOT = get_repo_root()
DEFAULT_GLB = os.path.join(
    REPO_ROOT, "godot_project", "assets", "models", "hilmi", "kursi_kuliah.glb"
)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)


def make_material(name, base_color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def assign_material(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_bevel(obj, width=0.004, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def set_smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def build_kursi_kuliah():
    # Material khas kursi kuliah FTR 747
    mat_chrome = make_material("Mat_PipaKrom", (0.82, 0.84, 0.87), metallic=0.92, roughness=0.18)
    mat_pad = make_material("Mat_BusaKulitHitam", (0.08, 0.085, 0.095), roughness=0.42)
    mat_rubber = make_material("Mat_KaretKaki", (0.05, 0.05, 0.05), roughness=0.75)
    mat_wood_edge = make_material("Mat_LisKayuMeja", (0.28, 0.15, 0.08), roughness=0.45)
    mat_formica = make_material("Mat_FormikaPutih", (0.87, 0.86, 0.83), roughness=0.25)

    parts = []

    # 1. RANGKA UTAMA KAKI DEPAN MIRING KE TIANG SANDARAN (x = ±0.22)
    front_angle = -math.atan2(0.46, 0.80)
    front_len = math.hypot(0.46, 0.80)
    rear_angle = math.atan2(0.19, 0.48)
    rear_len = math.hypot(0.19, 0.48)

    for sx in (-0.22, 0.22):
        # Pipa utama depan -> sandaran atas
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=20,
            radius=0.012,
            depth=front_len,
            rotation=(front_angle, 0.0, 0.0),
            location=(sx, 0.0, 0.42),
        )
        main_leg = bpy.context.active_object
        assign_material(main_leg, mat_chrome)
        set_smooth(main_leg)
        parts.append(main_leg)

        # Sepatu karet kaki depan (menyentuh Z = 0)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=0.015, depth=0.036, location=(sx, -0.23, 0.018)
        )
        foot_f = bpy.context.active_object
        assign_material(foot_f, mat_rubber)
        parts.append(foot_f)

    # Palang pipa atas penghubung sandaran
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=20,
        radius=0.012,
        depth=0.44,
        rotation=(0.0, math.radians(90), 0.0),
        location=(0.0, 0.23, 0.82),
    )
    top_bar = bpy.context.active_object
    assign_material(top_bar, mat_chrome)
    set_smooth(top_bar)
    parts.append(top_bar)

    # 2. KAKI LIPAT BELAKANG (x = ±0.206)
    for rx in (-0.206, 0.206):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=20,
            radius=0.0115,
            depth=rear_len,
            rotation=(rear_angle, 0.0, 0.0),
            location=(rx, 0.155, 0.26),
        )
        rear_leg = bpy.context.active_object
        assign_material(rear_leg, mat_chrome)
        set_smooth(rear_leg)
        parts.append(rear_leg)

        # Sepatu karet kaki belakang (menyentuh Z = 0)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, radius=0.0145, depth=0.036, location=(rx, 0.25, 0.018)
        )
        foot_r = bpy.context.active_object
        assign_material(foot_r, mat_rubber)
        parts.append(foot_r)

    # 3. RANGKA SABUK KROM & BANTALAN DUDUKAN + SANDARAN BUSA HITAM
    for sx in (-0.205, 0.205):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.010,
            depth=0.38,
            rotation=(math.radians(90), 0.0, 0.0),
            location=(sx, 0.0, 0.425),
        )
        rail = bpy.context.active_object
        assign_material(rail, mat_chrome)
        set_smooth(rail)
        parts.append(rail)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.010,
        depth=0.41,
        rotation=(0.0, math.radians(90), 0.0),
        location=(0.0, -0.19, 0.425),
    )
    front_rail = bpy.context.active_object
    assign_material(front_rail, mat_chrome)
    set_smooth(front_rail)
    parts.append(front_rail)

    # Bantalan dudukan
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.452))
    seat = bpy.context.active_object
    seat.scale = (0.40, 0.39, 0.046)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(seat, width=0.014, segments=3)
    assign_material(seat, mat_pad)
    parts.append(seat)

    # Bantalan sandaran punggung
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(0.0, 0.178, 0.73),
        rotation=(front_angle, 0.0, 0.0),
    )
    backrest = bpy.context.active_object
    backrest.scale = (0.41, 0.042, 0.20)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(backrest, width=0.018, segments=3)
    assign_material(backrest, mat_pad)
    parts.append(backrest)

    # 4. RAK KAWAT BESI KOLONG TAS DI BAWAH KURSI (z = 0.17 m)
    for sx in (-0.208, 0.208):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=14,
            radius=0.007,
            depth=0.335,
            rotation=(math.radians(90), 0.0, 0.0),
            location=(sx, 0.0235, 0.17),
        )
        rack_side = bpy.context.active_object
        assign_material(rack_side, mat_chrome)
        parts.append(rack_side)

    for ry in (-0.144, 0.191):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=14,
            radius=0.007,
            depth=0.42,
            rotation=(0.0, math.radians(90), 0.0),
            location=(0.0, ry, 0.17),
        )
        rack_cross = bpy.context.active_object
        assign_material(rack_cross, mat_chrome)
        parts.append(rack_cross)

    for wx in (-0.14, -0.07, 0.0, 0.07, 0.14):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12,
            radius=0.0035,
            depth=0.335,
            rotation=(math.radians(90), 0.0, 0.0),
            location=(wx, 0.0235, 0.17),
        )
        wire = bpy.context.active_object
        assign_material(wire, mat_chrome)
        parts.append(wire)

    # 5. PIPA PENYANGGA & PAPAN MEJA TULIS SAMPING KANAN (x < 0 saat menghadap -Y / Godot +Z)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=18,
        radius=0.0095,
        depth=0.51,
        rotation=(math.radians(90), 0.0, 0.0),
        location=(-0.22, -0.127, 0.638),
    )
    arm_top = bpy.context.active_object
    assign_material(arm_top, mat_chrome)
    set_smooth(arm_top)
    parts.append(arm_top)

    strut_angle = math.atan2(0.22, 0.213)
    strut_len = math.hypot(0.22, 0.213)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=18,
        radius=0.0095,
        depth=strut_len,
        rotation=(strut_angle, 0.0, 0.0),
        location=(-0.22, -0.27, 0.5315),
    )
    arm_strut = bpy.context.active_object
    assign_material(arm_strut, mat_chrome)
    set_smooth(arm_strut)
    parts.append(arm_strut)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.0085,
        depth=0.22,
        rotation=(0.0, math.radians(90), 0.0),
        location=(-0.11, -0.30, 0.638),
    )
    arm_bracket = bpy.context.active_object
    assign_material(arm_bracket, mat_chrome)
    parts.append(arm_bracket)

    # Papan dasar meja (lis pinggir kayu cokelat) + lapisan atas formika putih berlekuk Boolean
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28, radius=0.16, depth=0.10, location=(0.04, 0.01, 0.655)
    )
    belly_cutter = bpy.context.active_object

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.11, -0.23, 0.654))
    tablet_wood = bpy.context.active_object
    tablet_wood.scale = (0.34, 0.46, 0.018)
    bpy.ops.object.transform_apply(scale=True)

    bool_wood = tablet_wood.modifiers.new(name="CutCurveWood", type="BOOLEAN")
    bool_wood.operation = "DIFFERENCE"
    bool_wood.object = belly_cutter
    bpy.context.view_layer.objects.active = tablet_wood
    bpy.ops.object.modifier_apply(modifier=bool_wood.name)
    add_bevel(tablet_wood, width=0.004, segments=2)
    assign_material(tablet_wood, mat_wood_edge)
    parts.append(tablet_wood)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.11, -0.23, 0.663))
    tablet_top = bpy.context.active_object
    tablet_top.scale = (0.332, 0.452, 0.004)
    bpy.ops.object.transform_apply(scale=True)

    bool_top = tablet_top.modifiers.new(name="CutCurveTop", type="BOOLEAN")
    bool_top.operation = "DIFFERENCE"
    bool_top.object = belly_cutter
    bpy.context.view_layer.objects.active = tablet_top
    bpy.ops.object.modifier_apply(modifier=bool_top.name)
    assign_material(tablet_top, mat_formica)
    parts.append(tablet_top)

    bpy.data.objects.remove(belly_cutter, do_unlink=True)

    # Gabungkan menjadi satu objek utuh dengan origin di lantai (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    chair_desk = bpy.context.active_object
    chair_desk.name = "KursiKuliahMahasiswa"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return chair_desk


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
    clear_scene()
    build_kursi_kuliah()
    export_glb(DEFAULT_GLB)


if __name__ == "__main__":
    main()