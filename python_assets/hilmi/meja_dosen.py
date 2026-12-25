"""
H-02 · Meja Dosen dan Staf — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk meja kayu kontras untuk Ruang Kelas (tempat Kartu Akses) dan Ruang Staf (tempat Kunci Lobi).

Penggunaan:
    blender --background --python python_assets/hilmi/meja_dosen.py
    blender --background --python python_assets/hilmi/meja_dosen.py -- --preview docs/assets_list/previews/H02_meja_dosen_blender.png
"""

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
    REPO_ROOT, "godot_project", "assets", "models", "hilmi", "meja_dosen.glb"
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


def build_meja_dosen():
    mat_top = make_material("Mat_KayuMejaTerang", (0.44, 0.28, 0.16), roughness=0.42)
    mat_body = make_material("Mat_KayuPanelGelap", (0.24, 0.15, 0.09), roughness=0.52)
    mat_leg = make_material("Mat_RangkaKaki", (0.16, 0.14, 0.13), metallic=0.4, roughness=0.45)
    mat_handle = make_material("Mat_TarikanLaci", (0.80, 0.78, 0.72), metallic=0.85, roughness=0.25)

    parts = []

    # 1. Papan permukaan meja utama (1.40 x 0.75 x 0.04 m, tinggi permukaan Z = 0.78 m)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.76))
    top = bpy.context.active_object
    top.scale = (1.40, 0.75, 0.04)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(top, width=0.005, segments=3)
    assign_material(top, mat_top)
    parts.append(top)

    # 2. Panel penutup depan (modesty panel)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.30, 0.52))
    modesty = bpy.context.active_object
    modesty.scale = (1.24, 0.025, 0.44)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(modesty, width=0.002, segments=2)
    assign_material(modesty, mat_body)
    parts.append(modesty)

    # 3. Kabinet laci samping kanan + 2 muka laci & gagang
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.43, 0.0, 0.53))
    drawer_box = bpy.context.active_object
    drawer_box.scale = (0.38, 0.62, 0.42)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(drawer_box, width=0.003, segments=2)
    assign_material(drawer_box, mat_body)
    parts.append(drawer_box)

    for dz in (0.63, 0.44):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.43, -0.315, dz))
        face = bpy.context.active_object
        face.scale = (0.34, 0.018, 0.16)
        bpy.ops.object.transform_apply(scale=True)
        add_bevel(face, width=0.002, segments=2)
        assign_material(face, mat_top)
        parts.append(face)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.43, -0.332, dz))
        pull = bpy.context.active_object
        pull.scale = (0.10, 0.014, 0.016)
        bpy.ops.object.transform_apply(scale=True)
        assign_material(pull, mat_handle)
        parts.append(pull)

    # 4. Empat kaki balok (menyentuh Z = 0)
    for lx in (-0.62, 0.62):
        for ly in (-0.31, 0.31):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, ly, 0.37))
            leg = bpy.context.active_object
            leg.scale = (0.055, 0.055, 0.74)
            bpy.ops.object.transform_apply(scale=True)
            add_bevel(leg, width=0.002, segments=2)
            assign_material(leg, mat_leg)
            parts.append(leg)

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    desk = bpy.context.active_object
    desk.name = "MejaDosen"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return desk


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB", use_selection=False, export_apply=True)
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def main():
    clear_scene()
    build_meja_dosen()
    export_glb(DEFAULT_GLB)


if __name__ == "__main__":
    main()