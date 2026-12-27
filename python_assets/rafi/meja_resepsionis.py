"""
R-03 · Meja Resepsionis Lobi
Pembuat : Muhammad Rafi Ardiyansyah (251511051)
"""

import os
import math
import bpy


def clear_scene():
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)


def make_material(name, base_color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def add_box(name, size_xyz, loc_xyz, rot_deg=(0.0, 0.0, 0.0), material=None, bevel_width=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc_xyz)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size_xyz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    obj.rotation_euler = (
        math.radians(rot_deg[0]),
        math.radians(rot_deg[1]),
        math.radians(rot_deg[2]),
    )

    if bevel_width > 0.0:
        bev = obj.modifiers.new(name="Bevel", type='BEVEL')
        bev.width = bevel_width
        bev.segments = 2
        bpy.ops.object.modifier_apply(modifier=bev.name)

    if material is not None:
        obj.data.materials.append(material)
    return obj


def build_meja_resepsionis():
    clear_scene()

    # Material kayu hangat resepsionis, batu/marmer gelap meja atas, & aksen logam
    mat_wood_body = make_material("Mat_KayuPanelLobi", (0.26, 0.15, 0.08), roughness=0.52)
    mat_wood_light = make_material("Mat_KayuAksen", (0.44, 0.27, 0.14), roughness=0.48)
    mat_counter_top = make_material("Mat_PermukaanMeja", (0.14, 0.15, 0.17), roughness=0.32, metallic=0.15)
    mat_plinth = make_material("Mat_AlasBawah", (0.09, 0.10, 0.11), roughness=0.60, metallic=0.40)
    mat_metal_trim = make_material("Mat_ListLogam", (0.68, 0.70, 0.72), roughness=0.30, metallic=0.85)
    mat_sign_teal = make_material("Mat_PlakatLobi", (0.07, 0.28, 0.27), roughness=0.40)

    parts = []

    # Meja menghadap ke -Y (depan pengunjung lobi), sayap L memanjang ke +Y di sisi kanan (+X)
    # 1. Alas bawah (plinth) berbentuk L menapak tepat di lantai (Z = 0.00 s.d. 0.08 m)
    parts.append(add_box("Alas_Depan", (2.34, 0.59, 0.08), (0.0, -0.225, 0.04), material=mat_plinth))
    parts.append(add_box("Alas_Sayap_L", (0.59, 0.84, 0.08), (0.875, 0.49, 0.04), material=mat_plinth))

    # 2. Panel penutup depan tinggi & sayap kanan berbentuk L (tinggi s.d. Z = 1.06 m)
    parts.append(add_box(
        "Panel_Depan_Tinggi", (2.40, 0.08, 0.98), (0.0, -0.51, 0.57),
        material=mat_wood_body, bevel_width=0.004,
    ))
    parts.append(add_box(
        "Panel_Samping_Kanan_L", (0.08, 1.46, 0.98), (1.16, 0.18, 0.57),
        material=mat_wood_body, bevel_width=0.004,
    ))
    # Dinding penutup ujung kiri & ujung belakang sayap L (setinggi meja kerja)
    parts.append(add_box(
        "Dinding_Tutup_Kiri", (0.08, 0.65, 0.68), (-1.16, -0.225, 0.42),
        material=mat_wood_body, bevel_width=0.004,
    ))
    parts.append(add_box(
        "Dinding_Tutup_Belakang_L", (0.65, 0.08, 0.68), (0.875, 0.89, 0.42),
        material=mat_wood_body, bevel_width=0.004,
    ))

    # Panel aksen kayu terang + 2 list logam horizontal pada fasad depan meja
    parts.append(add_box(
        "Panel_Fasad_Depan", (2.06, 0.018, 0.62), (0.0, -0.555, 0.56),
        material=mat_wood_light, bevel_width=0.003,
    ))
    for tz in (0.34, 0.78):
        parts.append(add_box(
            f"List_Logam_Depan_{tz}", (2.14, 0.024, 0.018), (0.0, -0.558, tz),
            material=mat_metal_trim,
        ))

    # 3. Bidang meja kerja bagian dalam berbentuk L ber-bevel (Z = 0.75 m)
    parts.append(add_box(
        "Bidang_Kerja_Utama", (2.30, 0.60, 0.038), (0.0, -0.20, 0.75),
        material=mat_counter_top, bevel_width=0.005,
    ))
    parts.append(add_box(
        "Bidang_Kerja_Sayap_L", (0.60, 0.82, 0.038), (0.86, 0.48, 0.75),
        material=mat_counter_top, bevel_width=0.005,
    ))

    # 4. Bidang meja atas loket transaksi tinggi ber-bevel (Z = 1.08 m)
    parts.append(add_box(
        "Loket_Atas_Depan", (2.46, 0.26, 0.042), (0.0, -0.46, 1.08),
        material=mat_counter_top, bevel_width=0.006,
    ))
    parts.append(add_box(
        "Loket_Atas_Sudut_L", (0.26, 0.74, 0.042), (1.10, 0.02, 1.08),
        material=mat_counter_top, bevel_width=0.006,
    ))

    # 5. Kabinet 3 laci staf di kolong kiri meja + plakat tanda resepsionis di atas loket
    parts.append(add_box(
        "Kabinet_Dalam", (0.44, 0.52, 0.65), (-0.88, -0.20, 0.405),
        material=mat_wood_body, bevel_width=0.003,
    ))
    for d_idx in range(3):
        dz = 0.22 + d_idx * 0.19
        parts.append(add_box(
            f"Muka_Laci_{d_idx+1}", (0.39, 0.018, 0.16), (-0.88, 0.068, dz),
            material=mat_wood_light, bevel_width=0.002,
        ))
        parts.append(add_box(
            f"Tarikan_Laci_{d_idx+1}", (0.12, 0.022, 0.016), (-0.88, 0.084, dz),
            material=mat_metal_trim,
        ))

    # Plakat kecil "INFORMASI / RESEPSIONIS" di atas loket depan
    parts.append(add_box(
        "Alas_Plakat", (0.30, 0.07, 0.016), (-0.65, -0.46, 1.109),
        material=mat_metal_trim, bevel_width=0.002,
    ))
    parts.append(add_box(
        "Papan_Plakat_Lobi", (0.28, 0.016, 0.085), (-0.65, -0.46, 1.152),
        rot_deg=(-12.0, 0.0, 0.0), material=mat_sign_teal, bevel_width=0.002,
    ))

    # Gabungkan seluruh bagian & atur titik asal (origin) di dasar lantai (0, 0, 0)
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    desk_obj = bpy.context.active_object
    desk_obj.name = "Meja_Resepsionis_Lobi"

    saved_cursor = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = saved_cursor
    return desk_obj


def setup_viewport_preview():
    if bpy.app.background:
        return
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'


def export_glb(filename="meja_resepsionis.glb"):
    script_path = ""
    space = getattr(bpy.context, "space_data", None)
    if space and getattr(space, "text", None) and space.text.filepath:
        script_path = bpy.path.abspath(space.text.filepath)
    else:
        for txt in bpy.data.texts:
            if txt.filepath and txt.filepath.endswith("meja_resepsionis.py"):
                script_path = bpy.path.abspath(txt.filepath)
                break
        if not script_path and "__file__" in globals():
            script_path = os.path.abspath(__file__)

    script_dir = os.path.dirname(script_path)
    repo_root = os.path.abspath(os.path.join(script_dir, "..", ".."))
    out_dir = os.path.join(repo_root, "godot_project", "assets", "models", "rafi")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, filename)

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=False,
    )
    print(f"[R-03] Berhasil mengekspor GLB ke: {out_path}")


if __name__ == "__main__":
    build_meja_resepsionis()
    export_glb("meja_resepsionis.glb")
    setup_viewport_preview()