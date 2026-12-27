"""
R-05 · Bangku Lorong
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


def build_bangku_lorong():
    clear_scene()

    # Material kayu bilah bangku & besi rangka hitam doff
    mat_wood_slat = make_material("Mat_KayuBangku", (0.40, 0.23, 0.11), roughness=0.50)
    mat_iron_frame = make_material("Mat_BesiRangka", (0.12, 0.13, 0.15), roughness=0.45, metallic=0.80)
    mat_bolt = make_material("Mat_BautLogam", (0.52, 0.54, 0.57), roughness=0.35, metallic=0.90)
    mat_rubber = make_material("Mat_SepatuKaret", (0.05, 0.05, 0.06), roughness=0.90)

    parts = []

    # Dimensi bangku koridor (panjang 1.80 m, menghadap ke -Y, sandaran di +Y)
    bench_len = 1.80
    frame_xs = (-0.76, 0.0, 0.76)
    back_tilt_deg = 11.0
    ang = math.radians(back_tilt_deg)

    # 1. Perulangan rangka kaki besi (kiri, tengah, kanan)
    for idx, fx in enumerate(frame_xs):
        # Kaki depan & kaki belakang vertikal
        for side_name, fy in (("Depan", -0.20), ("Belakang", 0.18)):
            parts.append(add_box(
                f"Kaki_{side_name}_{idx}", (0.042, 0.042, 0.42), (fx, fy, 0.22),
                material=mat_iron_frame, bevel_width=0.003,
            ))
            parts.append(add_box(
                f"Karet_{side_name}_{idx}", (0.052, 0.052, 0.02), (fx, fy, 0.01),
                material=mat_rubber,
            ))

        # Palang tumpuan dudukan & palang penguat bawah
        parts.append(add_box(
            f"Tumpuan_Duduk_{idx}", (0.042, 0.44, 0.034), (fx, -0.01, 0.422),
            material=mat_iron_frame, bevel_width=0.003,
        ))
        parts.append(add_box(
            f"Palang_Kaki_{idx}", (0.034, 0.36, 0.028), (fx, -0.01, 0.14),
            material=mat_iron_frame,
        ))

        # Tiang besi sandaran punggung miring ke belakang (+Y) sebesar 11 derajat
        post_len = 0.44
        py_center = 0.18 + (post_len / 2.0) * math.sin(ang)
        pz_center = 0.42 + (post_len / 2.0) * math.cos(ang)
        parts.append(add_box(
            f"Tiang_Sandaran_{idx}", (0.040, 0.034, post_len), (fx, py_center, pz_center),
            rot_deg=(-back_tilt_deg, 0.0, 0.0), material=mat_iron_frame, bevel_width=0.003,
        ))

        # Sandaran tangan (armrest) khusus di ujung kiri & kanan saja
        if idx in (0, 2):
            parts.append(add_box(
                f"Tiang_Tangan_{idx}", (0.038, 0.038, 0.18), (fx, -0.20, 0.51),
                material=mat_iron_frame, bevel_width=0.003,
            ))
            parts.append(add_box(
                f"Sandaran_Tangan_{idx}", (0.052, 0.44, 0.028), (fx, 0.00, 0.605),
                material=mat_wood_slat, bevel_width=0.004,
            ))

    # Palang besi memanjang pengikat ketiga rangka di bagian bawah
    parts.append(add_box(
        "Palang_Memanjang_Bawah", (1.56, 0.034, 0.034), (0.0, -0.01, 0.14),
        material=mat_iron_frame,
    ))

    # 2. Perulangan 5 bilah papan kayu dudukan panjang + kepala baut
    for s_idx in range(5):
        sy = -0.195 + s_idx * 0.088
        parts.append(add_box(
            f"Bilah_Duduk_{s_idx+1}", (bench_len, 0.072, 0.026), (0.0, sy, 0.452),
            material=mat_wood_slat, bevel_width=0.004,
        ))
        for b_idx, fx in enumerate(frame_xs):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=12, radius=0.006, depth=0.006, location=(fx, sy, 0.466),
            )
            bolt = bpy.context.active_object
            bolt.name = f"Baut_Duduk_{s_idx}_{b_idx}"
            bolt.data.materials.append(mat_bolt)
            parts.append(bolt)

    # 3. Perulangan 3 bilah papan kayu sandaran punggung mengikuti kemiringan tiang
    for b_idx, dist in enumerate((0.14, 0.25, 0.36), start=1):
        y_axis = 0.18 + dist * math.sin(ang)
        z_axis = 0.42 + dist * math.cos(ang)
        offset_front = 0.028
        slat_y = y_axis - offset_front * math.cos(ang)
        slat_z = z_axis + offset_front * math.sin(ang)

        parts.append(add_box(
            f"Bilah_Sandaran_{b_idx}", (bench_len, 0.024, 0.086), (0.0, slat_y, slat_z),
            rot_deg=(-back_tilt_deg, 0.0, 0.0), material=mat_wood_slat, bevel_width=0.004,
        ))

    # Gabungkan seluruh bagian & atur origin di dasar lantai (0, 0, 0)
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    bench_obj = bpy.context.active_object
    bench_obj.name = "Bangku_Lorong"

    saved_cursor = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.context.scene.cursor.location = saved_cursor
    return bench_obj


def setup_viewport_preview():
    if bpy.app.background:
        return
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'


def export_glb(filename="bangku_lorong.glb"):
    script_path = ""
    space = getattr(bpy.context, "space_data", None)
    if space and getattr(space, "text", None) and space.text.filepath:
        script_path = bpy.path.abspath(space.text.filepath)
    else:
        for txt in bpy.data.texts:
            if txt.filepath and txt.filepath.endswith("bangku_lorong.py"):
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
    print(f"[R-05] Berhasil mengekspor GLB ke: {out_path}")


if __name__ == "__main__":
    build_bangku_lorong()
    export_glb("bangku_lorong.glb")
    setup_viewport_preview()