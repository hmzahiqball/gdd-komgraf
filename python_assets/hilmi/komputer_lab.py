"""
H-03 · Set Komputer Tugas Lab — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk monitor beremisi lembut, penyangga silinder, CPU, dan keyboard untuk Lab Komputer R-101.

Penggunaan:
    blender --background --python python_assets/hilmi/komputer_lab.py
    blender --background --python python_assets/hilmi/komputer_lab.py -- --preview docs/assets_list/previews/H03_komputer_lab_blender.png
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
    REPO_ROOT, "godot_project", "assets", "models", "hilmi", "komputer_lab.glb"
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


def build_komputer_lab():
    mat_dark = make_material("Mat_CasingHitam", (0.10, 0.11, 0.13), metallic=0.2, roughness=0.45)
    mat_gray = make_material("Mat_LogamStand", (0.28, 0.30, 0.33), metallic=0.65, roughness=0.35)
    mat_screen = make_material(
        "Mat_LayarTugas",
        (0.55, 0.78, 0.96),
        roughness=0.18,
        emission=(0.42, 0.70, 0.95),
        emission_strength=1.8,
    )
    mat_led = make_material(
        "Mat_PowerLED",
        (0.2, 0.95, 0.4),
        emission=(0.2, 0.95, 0.4),
        emission_strength=2.5,
    )

    parts = []

    # 1. Alas & leher silinder penyangga monitor (di X = -0.10)
    mx = -0.10
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mx, 0.04, 0.008))
    base = bpy.context.active_object
    base.scale = (0.22, 0.16, 0.016)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(base, width=0.002)
    assign_material(base, mat_gray)
    parts.append(base)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.020, depth=0.16, location=(mx, 0.07, 0.09))
    neck = bpy.context.active_object
    assign_material(neck, mat_gray)
    parts.append(neck)

    # 2. Bingkai monitor tipis + bidang layar beremisi lembut
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mx, 0.04, 0.27))
    bezel = bpy.context.active_object
    bezel.scale = (0.52, 0.028, 0.31)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(bezel, width=0.003)
    assign_material(bezel, mat_dark)
    parts.append(bezel)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mx, 0.024, 0.275))
    scr = bpy.context.active_object
    scr.scale = (0.485, 0.004, 0.275)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(scr, mat_screen)
    parts.append(scr)

    # 3. Balok unit CPU di sisi kanan (X = +0.29)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.29, 0.02, 0.19))
    cpu = bpy.context.active_object
    cpu.scale = (0.18, 0.38, 0.38)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(cpu, width=0.004)
    assign_material(cpu, mat_dark)
    parts.append(cpu)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16,
        radius=0.008,
        depth=0.006,
        rotation=(math.radians(90), 0.0, 0.0),
        location=(0.29, -0.171, 0.31),
    )
    pwr = bpy.context.active_object
    assign_material(pwr, mat_led)
    parts.append(pwr)

    # 4. Papan ketik (keyboard) di depan monitor
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(mx, -0.16, 0.011),
        rotation=(math.radians(5), 0.0, 0.0),
    )
    kb = bpy.context.active_object
    kb.scale = (0.42, 0.14, 0.016)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(kb, width=0.002)
    assign_material(kb, mat_dark)
    parts.append(kb)

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    pc = bpy.context.active_object
    pc.name = "SetKomputerLab"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return pc


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB", use_selection=False, export_apply=True)
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def main():
    clear_scene()
    build_komputer_lab()
    export_glb(DEFAULT_GLB)


if __name__ == "__main__":
    main()