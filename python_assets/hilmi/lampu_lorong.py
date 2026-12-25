"""
H-05 · Lampu Dinding Lorong — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk pelat dudukan dinding, cincin pelindung luar, dan BohlamLampu terpisah beremisi kuning hangat.

Penggunaan:
    blender --background --python python_assets/hilmi/lampu_lorong.py
    blender --background --python python_assets/hilmi/lampu_lorong.py -- --preview docs/assets_list/previews/H05_lampu_lorong_blender.png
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
    REPO_ROOT, "godot_project", "assets", "models", "hilmi", "lampu_lorong.glb"
)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)


def make_material(name, base_color, metallic=0.0, roughness=0.4, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and emission_strength > 0.0:
        em_key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        bsdf.inputs[em_key].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def assign_material(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_bevel(obj, width=0.002, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_lampu_lorong():
    mat_iron = make_material("Mat_BesiLampuLorong", (0.14, 0.15, 0.17), metallic=0.82, roughness=0.38)
    mat_bulb = make_material(
        "Mat_BohlamSenja",
        (1.0, 0.85, 0.50),
        roughness=0.15,
        emission=(1.0, 0.78, 0.36),
        emission_strength=4.0,
    )

    frame_parts = []

    # 1. Pelat dudukan tempel dinding (belakang tepat di Y = 0.0, menonjol ke -Y)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.010, 0.0))
    plate = bpy.context.active_object
    plate.scale = (0.15, 0.020, 0.34)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(plate, width=0.003)
    assign_material(plate, mat_iron)
    frame_parts.append(plate)

    # Soket penopang atas & bawah
    for sz in (-0.11, 0.11):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.055, sz))
        arm = bpy.context.active_object
        arm.scale = (0.045, 0.09, 0.024)
        bpy.ops.object.transform_apply(scale=True)
        assign_material(arm, mat_iron)
        frame_parts.append(arm)

        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.044, depth=0.022, location=(0.0, -0.085, sz))
        cap = bpy.context.active_object
        assign_material(cap, mat_iron)
        frame_parts.append(cap)

    # 3 Cincin pelindung luar (cage rings)
    for rz in (-0.055, 0.0, 0.055):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.054,
            minor_radius=0.0045,
            major_segments=28,
            minor_segments=10,
            location=(0.0, -0.085, rz),
        )
        ring = bpy.context.active_object
        assign_material(ring, mat_iron)
        frame_parts.append(ring)

    bpy.ops.object.select_all(action="DESELECT")
    for p in frame_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = frame_parts[0]
    bpy.ops.object.join()

    frame_obj = bpy.context.active_object
    frame_obj.name = "RangkaLampu"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # 2. MESH BOHLAM TERPISAH (agar material emisinya bisa diakses/dikedipkan skrip C#)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.036, depth=0.19, location=(0.0, -0.085, 0.0))
    bulb_obj = bpy.context.active_object
    bulb_obj.name = "BohlamLampu"
    assign_material(bulb_obj, mat_bulb)
    for poly in bulb_obj.data.polygons:
        poly.use_smooth = True
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    return frame_obj, bulb_obj


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB", use_selection=False, export_apply=True)
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def main():
    clear_scene()
    build_lampu_lorong()
    export_glb(DEFAULT_GLB)


if __name__ == "__main__":
    main()