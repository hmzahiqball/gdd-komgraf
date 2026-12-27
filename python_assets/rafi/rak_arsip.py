"""
R-02 · Rak Arsip Ruang Staf
Proyek  : Lorong Senja (Tim Not'Okeh - Kelas 2B)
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


def build_rak_arsip():
    clear_scene()

    # Material rak besi & map dokumen arsip
    mat_steel = make_material("Mat_BesiRak", (0.20, 0.23, 0.26), roughness=0.42, metallic=0.75)
    mat_shelf = make_material("Mat_AmbalanRak", (0.28, 0.31, 0.35), roughness=0.48, metallic=0.60)
    mat_rubber = make_material("Mat_KaretKaki", (0.06, 0.06, 0.07), roughness=0.90)
    mat_box_brown = make_material("Mat_KardusArsip", (0.52, 0.36, 0.20), roughness=0.85)
    mat_label = make_material("Mat_LabelPutih", (0.92, 0.91, 0.87), roughness=0.80)

    folder_mats = [
        make_material("Mat_MapBiru", (0.14, 0.34, 0.56), roughness=0.70),
        make_material("Mat_MapMerah", (0.58, 0.16, 0.15), roughness=0.70),
        make_material("Mat_MapHijau", (0.13, 0.42, 0.34), roughness=0.70),
        make_material("Mat_MapKuning", (0.72, 0.55, 0.16), roughness=0.70),
    ]

    parts = []

    # Dimensi metrik rak (lebar 1.10 m, dalam 0.42 m, tinggi 1.85 m)
    rack_w = 1.10
    rack_d = 0.42
    rack_h = 1.85
    post_w = 0.038

    # 1. Empat tiang besi penyangga sudut + alas karet kaki
    for ix, sx in enumerate((-1, 1)):
        for iy, sy in enumerate((-1, 1)):
            px = sx * (rack_w / 2.0 - post_w / 2.0)
            py = sy * (rack_d / 2.0 - post_w / 2.0)
            post = add_box(
                f"Tiang_Sudut_{ix}_{iy}",
                (post_w, post_w, rack_h),
                (px, py, rack_h / 2.0),
                material=mat_steel,
                bevel_width=0.003,
            )
            foot = add_box(
                f"Alas_Kaki_{ix}_{iy}",
                (post_w + 0.010, post_w + 0.010, 0.025),
                (px, py, 0.0125),
                material=mat_rubber,
            )
            parts.extend([post, foot])

    # Palang silang penguat di sisi belakang rak (Y positif)
    diag_len = math.sqrt((rack_w - 0.06) ** 2 + (rack_h - 0.30) ** 2)
    diag_ang = math.degrees(math.atan2(rack_h - 0.30, rack_w - 0.06))
    for s_ang in (-1, 1):
        brace = add_box(
            f"Palang_Silang_{s_ang}",
            (diag_len, 0.008, 0.022),
            (0.0, rack_d / 2.0 - 0.012, rack_h / 2.0 + 0.02),
            rot_deg=(0.0, s_ang * diag_ang, 0.0),
            material=mat_steel,
        )
        parts.append(brace)

    # 2. Perulangan (loop) 4 tingkat ambalan rak + 1 penutup atas
    shelf_heights = [0.16, 0.66, 1.16, 1.64]
    shelf_t = 0.028
    for idx, sz in enumerate(shelf_heights + [1.83], start=1):
        shelf = add_box(
            f"Ambalan_Rak_{idx}",
            (rack_w - 0.01, rack_d - 0.01, shelf_t),
            (0.0, 0.0, sz),
            material=mat_shelf,
            bevel_width=0.003,
        )
        parts.append(shelf)

    # 3. Perulangan deretan map binder arsip pada 3 tingkat bawah
    for s_idx, base_z in enumerate(shelf_heights[:3]):
        top_surface = base_z + shelf_t / 2.0
        start_x = -0.44
        for b_idx in range(11):
            # Kosongkan beberapa slot agar susunan tampak alami
            if (s_idx == 0 and b_idx in (4, 5)) or (s_idx == 1 and b_idx in (2, 8)) or (s_idx == 2 and b_idx in (6, 7)):
                continue

            bw = 0.062
            bd = 0.27
            bh = 0.31 + (b_idx % 3) * 0.012
            bx = start_x + b_idx * 0.086
            by = -0.02 + (b_idx % 2) * 0.015
            tilt = -4.0 if (s_idx == 1 and b_idx == 3) else 0.0

            fmat = folder_mats[(s_idx + b_idx) % len(folder_mats)]
            binder = add_box(
                f"Map_Arsip_{s_idx}_{b_idx}",
                (bw, bd, bh),
                (bx, by, top_surface + bh / 2.0),
                rot_deg=(0.0, tilt, 0.0),
                material=fmat,
                bevel_width=0.002,
            )
            # Stiker label putih di punggung depan map (-Y)
            lbl = add_box(
                f"Label_Map_{s_idx}_{b_idx}",
                (bw * 0.72, 0.004, 0.08),
                (bx, by - bd / 2.0 - 0.001, top_surface + bh * 0.65),
                rot_deg=(0.0, tilt, 0.0),
                material=mat_label,
            )
            parts.extend([binder, lbl])

    # 4. Kotak kardus dokumen besar pada ambalan ke-4 (tingkat atas)
    top_s4 = shelf_heights[3] + shelf_t / 2.0
    for c_idx, cx in enumerate((-0.30, 0.05, 0.36)):
        box_h = 0.14
        cbox = add_box(
            f"Kotak_Dokumen_{c_idx+1}",
            (0.26, 0.31, box_h),
            (cx, -0.01, top_s4 + box_h / 2.0),
            rot_deg=(0.0, 0.0, (-2.5 + c_idx * 2.5)),
            material=mat_box_brown,
            bevel_width=0.003,
        )
        lid = add_box(
            f"Tutup_Kotak_{c_idx+1}",
            (0.272, 0.322, 0.024),
            (cx, -0.01, top_s4 + box_h + 0.004),
            rot_deg=(0.0, 0.0, (-2.5 + c_idx * 2.5)),
            material=mat_box_brown,
            bevel_width=0.002,
        )
        parts.extend([cbox, lid])

    # Gabungkan seluruh bagian menjadi 1 objek & atur origin di dasar alas (0, 0, 0)
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    rack_obj = bpy.context.active_object
    rack_obj.name = "Rak_Arsip_Staf"

    saved_cursor = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = saved_cursor
    return rack_obj


def setup_viewport_preview():
    if bpy.app.background:
        return
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'


def export_glb(filename="rak_arsip.glb"):
    # Deteksi path asli skrip baik saat di-Run lewat tombol GUI Blender maupun terminal
    script_path = ""
    space = getattr(bpy.context, "space_data", None)
    if space and getattr(space, "text", None) and space.text.filepath:
        script_path = bpy.path.abspath(space.text.filepath)
    elif "__file__" in globals():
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
    print(f"[R-02] Berhasil mengekspor GLB ke: {out_path}")


if __name__ == "__main__":
    build_rak_arsip()
    export_glb("rak_arsip.glb")
    setup_viewport_preview()