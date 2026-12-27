"""
R-01 · Papan Pengumuman Lorong
Proyek  : Lorong Senja (Tim Not'Okeh - Kelas 2B)
Pembuat : Muhammad Rafi Ardiyansyah (251511051)
Deskripsi:
  Membuat model 3D Papan Pengumuman Lorong secara prosedural menggunakan bpy:
  - Bingkai papan kayu persegi panjang ber-bevel (1.40 m x 0.92 m)
  - Bidang papan gabus (corkboard) di bagian tengah & strip tajuk atas
  - Beberapa pelat tipis kertas pengumuman/denah tempel dengan variasi rotasi kecil
    beserta paku pin warna-warni
  - Titik asal (origin) diatur tepat di bidang tempel belakang (Y = 0) agar langsung
    menempel rata pada dinding koridor di Godot (level_utama.tscn)
  - Ekspor otomatis ke papan_pengumuman.glb
"""

import os
import math
import bpy


def clear_scene():
    """Bersihkan seluruh objek, mesh, dan material dari adegan kosong."""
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


def make_material(name, base_color, roughness=0.6, metallic=0.0, emission_color=None, emission_strength=0.0):
    """Buat material Principled BSDF kompatibel Blender 4.x / 5.x."""
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission_color is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif emission_color is not None and "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (*emission_color, 1.0)
    return mat


def add_box(name, size_xyz, loc_xyz, rot_deg=(0.0, 0.0, 0.0), material=None, bevel_width=0.0):
    """Buat objek balok dengan ukuran metrik nyata (meter) dan modifikator bevel opsional."""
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
        if obj.data.materials:
            obj.data.materials[0] = material
        else:
            obj.data.materials.append(material)
    return obj


def add_pin(name, loc_xyz, material):
    """Buat paku pin kecil penahan kertas pengumuman."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=14,
        radius=0.011,
        depth=0.010,
        location=loc_xyz,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    pin = bpy.context.active_object
    pin.name = name
    pin.data.materials.append(material)
    return pin


def build_papan_pengumuman():
    clear_scene()

    # Palet material kontras senja
    mat_wood_dark = make_material("Mat_KayuBingkai", (0.18, 0.10, 0.05), roughness=0.55)
    mat_cork = make_material("Mat_GabusTengah", (0.58, 0.39, 0.21), roughness=0.88)
    mat_header = make_material("Mat_HeaderJurusan", (0.07, 0.26, 0.25), roughness=0.45)
    mat_paper_white = make_material("Mat_KertasPutih", (0.93, 0.91, 0.86), roughness=0.80)
    mat_paper_cream = make_material("Mat_KertasDenah", (0.95, 0.88, 0.70), roughness=0.82)
    mat_paper_yellow = make_material("Mat_MemoKuning", (0.96, 0.82, 0.28), roughness=0.78)
    mat_paper_blue = make_material("Mat_InfoBiru", (0.72, 0.85, 0.95), roughness=0.80)
    mat_brass = make_material("Mat_LogamSudut", (0.72, 0.56, 0.22), roughness=0.35, metallic=0.85)
    mat_pin_red = make_material("Mat_PinMerah", (0.85, 0.14, 0.14), roughness=0.35)
    mat_pin_teal = make_material("Mat_PinHijau", (0.12, 0.62, 0.55), roughness=0.35)

    parts = []

    # Ukuran utama papan (lebar 1.40 m, tinggi 0.92 m)
    # Bidang belakang papan berada tepat pada Y = 0, menghadap ke arah -Y (depan)
    board_w = 1.40
    board_h = 0.92
    frame_t = 0.055  # tebal bingkai dari dinding
    border = 0.055   # lebar list kayu keliling

    # 1. Panel punggung belakang & bidang papan gabus tengah
    back_panel = add_box(
        "Panel_Belakang",
        (board_w - 0.02, 0.016, board_h - 0.02),
        (0.0, -0.008, 0.0),
        material=mat_wood_dark,
    )
    cork_panel = add_box(
        "Bidang_Gabus",
        (board_w - 2 * border, 0.014, board_h - 2 * border),
        (0.0, -0.022, 0.0),
        material=mat_cork,
    )
    parts.extend([back_panel, cork_panel])

    # 2. Empat batang bingkai kayu persegi panjang ber-bevel
    top_frame = add_box(
        "Bingkai_Atas",
        (board_w, frame_t, border),
        (0.0, -frame_t / 2.0, (board_h - border) / 2.0),
        material=mat_wood_dark,
        bevel_width=0.005,
    )
    bot_frame = add_box(
        "Bingkai_Bawah",
        (board_w, frame_t + 0.012, border),
        (0.0, -(frame_t + 0.012) / 2.0, -(board_h - border) / 2.0),
        material=mat_wood_dark,
        bevel_width=0.005,
    )
    left_frame = add_box(
        "Bingkai_Kiri",
        (border, frame_t, board_h - 2 * border),
        (-(board_w - border) / 2.0, -frame_t / 2.0, 0.0),
        material=mat_wood_dark,
        bevel_width=0.005,
    )
    right_frame = add_box(
        "Bingkai_Kanan",
        (border, frame_t, board_h - 2 * border),
        ((board_w - border) / 2.0, -frame_t / 2.0, 0.0),
        material=mat_wood_dark,
        bevel_width=0.005,
    )
    parts.extend([top_frame, bot_frame, left_frame, right_frame])

    # Plat siku kuningan di 4 sudut bingkai
    for sx in (-1, 1):
        for sz in (-1, 1):
            y_front = -(frame_t + 0.012) - 0.002 if sz == -1 else -frame_t - 0.002
            corner = add_box(
                f"Plat_Sudut_{sx}_{sz}",
                (0.075, 0.006, 0.075),
                (sx * (board_w / 2.0 - 0.038), y_front, sz * (board_h / 2.0 - 0.038)),
                material=mat_brass,
                bevel_width=0.002,
            )
            parts.append(corner)

    # Tambahkan beberapa garis teks simulasi di atas kertas agar tampak lebih detail dari dekat
    mat_ink = make_material("Mat_TintaTeks", (0.22, 0.24, 0.27), roughness=0.9)
    for line_i in range(4):
        txt_bar = add_box(
            f"Baris_Teks_Jadwal_{line_i+1}",
            (0.17, 0.002, 0.014),
            (0.00, -0.037, 0.11 - line_i * 0.045),
            rot_deg=(0.0, 1.8, 0.0),
            material=mat_ink,
        )
        parts.append(txt_bar)
    denah_box = add_box(
        "Garis_Denah_Koridor",
        (0.26, 0.002, 0.15),
        (-0.38, -0.036, 0.01),
        rot_deg=(0.0, -2.5, 0.0),
        material=mat_header,
    )
    parts.append(denah_box)

    # 3. Strip tajuk papan pengumuman jurusan di sisi atas gabus
    header_bar = add_box(
        "Strip_Tajuk_Atas",
        (board_w - 2 * border - 0.08, 0.008, 0.085),
        (0.0, -0.032, board_h / 2.0 - border - 0.065),
        material=mat_header,
        bevel_width=0.002,
    )
    parts.append(header_bar)

    # 4. Lembaran kertas pengumuman & denah ruang (R-101 s.d. R-104) dengan variasi rotasi kecil
    # Format: (nama, lebar, tinggi, pos_x, pos_z, rotasi_y_derajat, material_kertas, material_pin)
    papers_spec = [
        ("Kertas_Denah_Utama", 0.36, 0.27, -0.38, 0.03, -2.5, mat_paper_cream, mat_pin_red),
        ("Kertas_Jadwal_Lab", 0.24, 0.32, 0.00, 0.02, 1.8, mat_paper_white, mat_pin_teal),
        ("Kertas_Pengumuman_Staf", 0.25, 0.31, 0.36, 0.05, -3.2, mat_paper_blue, mat_pin_red),
        ("Kertas_Aturan_Kelas", 0.23, 0.19, -0.41, -0.24, 3.5, mat_paper_white, mat_pin_teal),
        ("Memo_Kuning_1", 0.15, 0.15, -0.06, -0.24, -5.0, mat_paper_yellow, mat_pin_red),
        ("Memo_Kuning_2", 0.16, 0.14, 0.28, -0.23, 4.2, mat_paper_yellow, mat_pin_teal),
    ]

    for idx, (pname, pw, ph, px, pz, rot_y, pmat, pin_mat) in enumerate(papers_spec, start=1):
        paper = add_box(
            pname,
            (pw, 0.004, ph),
            (px, -0.032 - (idx % 2) * 0.002, pz),
            rot_deg=(0.0, rot_y, 0.0),
            material=pmat,
        )
        pin = add_pin(
            f"Pin_{idx}",
            (px, -0.038, pz + ph / 2.0 - 0.022),
            material=pin_mat,
        )
        parts.extend([paper, pin])

    # Gabungkan seluruh bagian menjadi satu objek utuh R-01
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = back_panel
    bpy.ops.object.join()

    board_obj = bpy.context.active_object
    board_obj.name = "Papan_Pengumuman_Lorong"

    # Pastikan titik asal (origin) tepat berada di tengah bidang tempel belakang (0, 0, 0)
    saved_cursor = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = saved_cursor

    # Angkat posisi tampilan di adegan ke tinggi pandangan mata koridor (Z = 1.50 m)
    # Catatan: Origin lokal tetap di belakang tengah papan untuk kemudahan pasang di dinding Godot
    board_obj.location = (0.0, 0.0, 1.45)

    return board_obj


def setup_viewport_preview():
    """Aktifkan mode Material Preview di 3D Viewport jika dijalankan dari antarmuka Blender."""
    if bpy.app.background:
        return
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'


def export_glb(filename="papan_pengumuman.glb"):
    """Ekspor model ke format .glb pada folder assets/models/rafi/."""
    default_dir = r"C:\Users\User\.gemini\antigravity\scratch\lorong-senja\assets\models\rafi"
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if os.path.isdir(script_dir) and "assets" in script_dir.lower():
            out_dir = os.path.normpath(os.path.join(script_dir, "..", "..", "models", "rafi"))
        else:
            out_dir = default_dir
    except NameError:
        out_dir = default_dir

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, filename)

    # Reset lokasi sementara ke (0, 0, 0) saat ekspor GLB agar pivot di Godot presisi
    obj = bpy.data.objects.get("Papan_Pengumuman_Lorong")
    prev_loc = obj.location.copy() if obj else None
    if obj:
        obj.location = (0.0, 0.0, 0.0)
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
    )

    if obj and prev_loc is not None:
        obj.location = prev_loc

    print(f"[R-01] Berhasil mengekspor GLB ke: {out_path}")
    return out_path


if __name__ == "__main__":
    build_papan_pengumuman()
    export_glb("papan_pengumuman.glb")
    setup_viewport_preview()
