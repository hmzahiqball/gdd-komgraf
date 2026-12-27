"""
R-04 · Siluet / Totem Penunggu
Proyek  : Lorong Senja (Tim Not'Okeh - Kelas 2B)
Pembuat : Muhammad Rafi Ardiyansyah (251511051)
Deskripsi:
  Membuat model 3D Siluet / Totem Penunggu secara prosedural menggunakan bpy:
  - Figur siluet jangkung bertudung (~2.06 m) dari gabungan mesh primitif
  - Material hitam pekat tanpa kilap (Roughness = 1.0, Metallic = 0.0)
  - 2 bola mata kecil terpisah bermaterial Emission merah menyala di dalam rongga tudung
  - Titik asal (origin) diatur di dasar alas (0, 0, 0) agar langsung berdiri di lantai Godot
  - Ekspor otomatis ke siluet_penunggu.glb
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


def make_shadow_material(name="Mat_SiluetHitamPekat"):
    """Material hitam pekat menyerap cahaya tanpa pantulan (roughness 1.0)."""
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.012, 0.012, 0.015, 1.0)
        bsdf.inputs["Roughness"].default_value = 1.0
        bsdf.inputs["Metallic"].default_value = 0.0
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
        elif "Specular" in bsdf.inputs:
            bsdf.inputs["Specular"].default_value = 0.0
    return mat


def make_red_eye_material(name="Mat_EmisiMataMerah"):
    """Material emisi merah terang menyala untuk sepasang bola mata penunggu."""
    mat = bpy.data.materials.new(name=name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.95, 0.01, 0.01, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.2
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.0, 0.0, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 5.5
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = (1.0, 0.0, 0.0, 1.0)
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = 5.5
    return mat


def shade_smooth(obj):
    """Haluskan permukaan mesh."""
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()


def build_siluet_penunggu():
    clear_scene()

    mat_shadow = make_shadow_material()
    mat_red_eye = make_red_eye_material()

    body_parts = []

    # Figur menghadap ke arah -Y (depan), berdiri dari Z = 0.0 m hingga ~2.06 m
    # 1. Jubah panjang menyatu dari lantai hingga dada (tinggi 1.54 m)
    bpy.ops.mesh.primitive_cone_add(
        vertices=32,
        radius1=0.38,
        radius2=0.20,
        depth=1.54,
        location=(0.0, 0.0, 0.77),
    )
    robe_lower = bpy.context.active_object
    robe_lower.name = "Jubah_Bawah"
    robe_lower.scale = (1.05, 0.76, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    robe_lower.data.materials.append(mat_shadow)
    body_parts.append(robe_lower)

    # Lipatan kain vertikal di sekeliling jubah menggunakan perulangan sudut (loop)
    num_folds = 8
    for i in range(num_folds):
        angle = (2.0 * math.pi * i) / num_folds + 0.20
        fx = math.cos(angle) * 0.25
        fy = math.sin(angle) * 0.18
        bpy.ops.mesh.primitive_cone_add(
            vertices=16,
            radius1=0.095,
            radius2=0.028,
            depth=1.42,
            location=(fx, fy, 0.71),
        )
        fold = bpy.context.active_object
        fold.name = f"Lipatan_Jubah_{i+1}"
        fold.rotation_euler = (math.sin(angle) * 0.09, -math.cos(angle) * 0.09, 0.0)
        fold.data.materials.append(mat_shadow)
        body_parts.append(fold)

    # 2. Badan atas (torso) sedikit membungkuk ke depan (-Y)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24,
        ring_count=16,
        radius=0.23,
        location=(0.0, -0.02, 1.44),
    )
    torso = bpy.context.active_object
    torso.name = "Torso_Siluet"
    torso.scale = (1.08, 0.75, 1.45)
    torso.rotation_euler = (math.radians(6.0), 0.0, 0.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    torso.data.materials.append(mat_shadow)
    body_parts.append(torso)

    # 3. Mantel bahu lebar agar siluet tampak mengintimidasi di lorong gelap
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24,
        ring_count=16,
        radius=0.33,
        location=(0.0, -0.02, 1.60),
    )
    shoulders = bpy.context.active_object
    shoulders.name = "Mantel_Bahu"
    shoulders.scale = (1.10, 0.65, 0.50)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    shoulders.data.materials.append(mat_shadow)
    body_parts.append(shoulders)

    # 4. Sepasang lengan jubah lebar menjuntai (draped phantom sleeves) + jari bayangan
    for side, sx in (("Kiri", -1.0), ("Kanan", 1.0)):
        bpy.ops.mesh.primitive_cone_add(
            vertices=20,
            radius1=0.115,
            radius2=0.068,
            depth=0.82,
            location=(sx * 0.33, -0.05, 1.18),
            rotation=(math.radians(8.0), sx * math.radians(-10.0), 0.0),
        )
        arm = bpy.context.active_object
        arm.name = f"Lengan_Jubah_{side}"
        arm.scale = (0.72, 1.18, 1.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        arm.data.materials.append(mat_shadow)
        body_parts.append(arm)

        # Tiga jari cakar bayangan ramping keluar dari lengan jubah
        for f_idx, f_off in enumerate((-0.03, 0.0, 0.03)):
            bpy.ops.mesh.primitive_cone_add(
                vertices=10,
                radius1=0.016,
                radius2=0.003,
                depth=0.18,
                location=(sx * 0.39 + sx * 0.01, -0.09 + f_off, 0.72),
                rotation=(math.radians(172.0), sx * math.radians(8.0), 0.0),
            )
            claw = bpy.context.active_object
            claw.name = f"Jari_{side}_{f_idx+1}"
            claw.data.materials.append(mat_shadow)
            body_parts.append(claw)

    # 5. Tudung kepala (hood) meruncing sedikit menunduk ke arah pemain
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24,
        ring_count=16,
        radius=0.175,
        location=(0.0, -0.05, 1.82),
    )
    head_hood = bpy.context.active_object
    head_hood.name = "Tudung_Kepala"
    head_hood.scale = (0.96, 1.08, 1.24)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    head_hood.data.materials.append(mat_shadow)
    body_parts.append(head_hood)

    bpy.ops.mesh.primitive_cone_add(
        vertices=20,
        radius1=0.15,
        radius2=0.02,
        depth=0.26,
        location=(0.0, 0.02, 1.98),
        rotation=(math.radians(-18.0), 0.0, 0.0),
    )
    hood_tip = bpy.context.active_object
    hood_tip.name = "Puncak_Tudung"
    hood_tip.data.materials.append(mat_shadow)
    body_parts.append(hood_tip)

    # Gabungkan seluruh bagian tubuh siluet menjadi satu mesh utama
    bpy.ops.object.select_all(action='DESELECT')
    for part in body_parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = robe_lower
    bpy.ops.object.join()

    body_obj = bpy.context.active_object
    body_obj.name = "Siluet_Penunggu"
    shade_smooth(body_obj)

    # Set titik asal (origin) tubuh tepat di dasar lantai (0, 0, 0)
    saved_cursor = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = saved_cursor

    # 6. Dua bola mata kecil TERPISAH bermaterial Emission merah menyala
    eyes = []
    for side, sx in (("Kiri", -1.0), ("Kanan", 1.0)):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=16,
            ring_count=12,
            radius=0.022,
            location=(sx * 0.055, -0.215, 1.83),
        )
        eye = bpy.context.active_object
        eye.name = f"Mata_Merah_{side}"
        # Pipihkan sedikit dan miringkan agar tatapan tampak tajam mengancam
        eye.scale = (1.25, 0.55, 0.68)
        eye.rotation_euler = (0.0, sx * math.radians(14.0), 0.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        eye.data.materials.append(mat_red_eye)
        shade_smooth(eye)

        # Jadikan child dari Siluet_Penunggu namun tetap objek mesh terpisah
        eye.parent = body_obj
        eye.matrix_parent_inverse = body_obj.matrix_world.inverted()
        eyes.append(eye)

    return body_obj, eyes


def setup_viewport_preview():
    """Aktifkan Material Preview dan latar viewport agak gelap agar emisi mata merah terlihat jelas."""
    if bpy.app.background:
        return
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'


def export_glb(filename="siluet_penunggu.glb"):
    """Ekspor Siluet_Penunggu beserta 2 mesh bola mata merah terpisah ke .glb."""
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

    bpy.ops.object.select_all(action='DESELECT')
    for obj_name in ("Siluet_Penunggu", "Mata_Merah_Kiri", "Mata_Merah_Kanan"):
        obj = bpy.data.objects.get(obj_name)
        if obj:
            obj.select_set(True)
            if obj_name == "Siluet_Penunggu":
                bpy.context.view_layer.objects.active = obj

    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
    )

    print(f"[R-04] Berhasil mengekspor GLB ke: {out_path}")
    return out_path


if __name__ == "__main__":
    build_siluet_penunggu()
    export_glb("siluet_penunggu.glb")
    setup_viewport_preview()
