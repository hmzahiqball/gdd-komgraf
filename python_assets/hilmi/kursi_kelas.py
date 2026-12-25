"""
H-04 · Kursi Kelas dan Lab — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk kursi kuliah dengan dudukan, sandaran miring, 4 kaki pipa silinder, dan palang penyangga.

Penggunaan:
    blender --background --python python_assets/hilmi/kursi_kelas.py
    blender --background --python python_assets/hilmi/kursi_kelas.py -- --preview docs/assets_list/previews/H04_kursi_kelas_blender.png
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
    REPO_ROOT, "godot_project", "assets", "models", "hilmi", "kursi_kelas.glb"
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


def add_bevel(obj, width=0.003, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_kursi_kelas():
    mat_wood = make_material("Mat_KayuKursi", (0.40, 0.25, 0.14), roughness=0.45)
    mat_pipe = make_material("Mat_PipaBesiKursi", (0.18, 0.19, 0.21), metallic=0.75, roughness=0.35)

    parts = []

    # 1. Papan dudukan (tinggi Z = 0.45 m)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.44))
    seat = bpy.context.active_object
    seat.scale = (0.45, 0.44, 0.032)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(seat, width=0.005, segments=3)
    assign_material(seat, mat_wood)
    parts.append(seat)

    # 2. Sandaran punggung sedikit miring (~8 derajat) di sisi belakang (+Y)
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(0.0, 0.205, 0.72),
        rotation=(math.radians(-8), 0.0, 0.0),
    )
    back = bpy.context.active_object
    back.scale = (0.44, 0.026, 0.22)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(back, width=0.004, segments=2)
    assign_material(back, mat_wood)
    parts.append(back)

    # 3. Empat kaki pipa silinder + 2 tiang penyangga sandaran
    for lx in (-0.185, 0.185):
        for ly in (-0.18, 0.18):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.014, depth=0.44, location=(lx, ly, 0.22))
            leg = bpy.context.active_object
            assign_material(leg, mat_pipe)
            parts.append(leg)

        bpy.ops.mesh.primitive_cylinder_add(
            vertices=20,
            radius=0.013,
            depth=0.34,
            rotation=(math.radians(-6), 0.0, 0.0),
            location=(lx, 0.192, 0.59),
        )
        post = bpy.context.active_object
        assign_material(post, mat_pipe)
        parts.append(post)

        # Palang penyangga samping bawah (kiri & kanan)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16,
            radius=0.010,
            depth=0.36,
            rotation=(math.radians(90), 0.0, 0.0),
            location=(lx, 0.0, 0.14),
        )
        side_bar = bpy.context.active_object
        assign_material(side_bar, mat_pipe)
        parts.append(side_bar)

    # Palang melintang belakang bawah
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.010,
        depth=0.37,
        rotation=(0.0, math.radians(90), 0.0),
        location=(0.0, 0.18, 0.14),
    )
    rear_bar = bpy.context.active_object
    assign_material(rear_bar, mat_pipe)
    parts.append(rear_bar)

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    chair = bpy.context.active_object
    chair.name = "KursiKelas"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return chair


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB", use_selection=False, export_apply=True)
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def main():
    clear_scene()
    build_kursi_kelas()
    export_glb(DEFAULT_GLB)


if __name__ == "__main__":
    main()