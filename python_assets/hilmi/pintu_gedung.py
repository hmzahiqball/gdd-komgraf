"""
H-01 · Pintu Gedung dan Kusen — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk KusenPintu (boolean) dan DaunPintu terpisah dengan origin pada sumbu engsel.

Penggunaan:
    blender --background --python python_assets/hilmi/pintu_gedung.py
    blender --background --python python_assets/hilmi/pintu_gedung.py -- --preview docs/assets_list/previews/H01_pintu_gedung_blender.png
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
    REPO_ROOT, "godot_project", "assets", "models", "hilmi", "pintu_gedung.glb"
)


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)


def make_material(name, base_color, metallic=0.0, roughness=0.5, emission=None, emission_strength=0.0):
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


def add_bevel(obj, width=0.003, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_pintu_gedung():
    mat_frame = make_material("Mat_KusenKayuTua", (0.20, 0.13, 0.09), roughness=0.55)
    mat_door = make_material("Mat_DaunPintuKayu", (0.36, 0.22, 0.13), roughness=0.48)
    mat_panel = make_material("Mat_PanelPintu", (0.28, 0.17, 0.10), roughness=0.52)
    mat_metal = make_material("Mat_GagangLogam", (0.78, 0.76, 0.72), metallic=0.88, roughness=0.25)

    # 1. KUSEN PINTU (Boolean: luar 1.26 x 0.14 x 2.28 m, lubang 1.10 x 2.20 m)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.14))
    frame = bpy.context.active_object
    frame.name = "KusenPintu"
    frame.scale = (1.26, 0.14, 2.28)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.09))
    cutter = bpy.context.active_object
    cutter.scale = (1.10, 0.30, 2.22)
    bpy.ops.object.transform_apply(scale=True)

    bool_mod = frame.modifiers.new(name="CutOpening", type="BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.object = cutter
    bpy.context.view_layer.objects.active = frame
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

    add_bevel(frame, width=0.004, segments=2)
    assign_material(frame, mat_frame)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.context.view_layer.objects.active = frame
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # 2. DAUN PINTU TERPISAH (Engsel kiri di X = -0.54, lebar 1.08 m, tinggi 2.18 m)
    hinge_x = -0.54
    door_parts = []

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.095))
    leaf = bpy.context.active_object
    leaf.scale = (1.08, 0.046, 2.18)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(leaf, width=0.003, segments=2)
    assign_material(leaf, mat_door)
    door_parts.append(leaf)

    # Panel dekoratif atas & bawah di kedua sisi pintu
    for pz, ph in [(1.58, 0.72), (0.62, 0.76)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, pz))
        pnl = bpy.context.active_object
        pnl.scale = (0.82, 0.058, ph)
        bpy.ops.object.transform_apply(scale=True)
        add_bevel(pnl, width=0.003, segments=2)
        assign_material(pnl, mat_panel)
        door_parts.append(pnl)

    # Gagang pintu silinder logam (depan & belakang di sisi kanan X = +0.43)
    handle_x = 0.43
    handle_z = 1.02
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=20,
        radius=0.012,
        depth=0.14,
        rotation=(math.radians(90), 0.0, 0.0),
        location=(handle_x, 0.0, handle_z),
    )
    spindle = bpy.context.active_object
    assign_material(spindle, mat_metal)
    door_parts.append(spindle)

    for side_y in (-0.068, 0.068):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=20,
            radius=0.011,
            depth=0.12,
            rotation=(0.0, math.radians(90), 0.0),
            location=(handle_x - 0.048, side_y, handle_z),
        )
        lever = bpy.context.active_object
        add_bevel(lever, width=0.002, segments=2)
        assign_material(lever, mat_metal)
        door_parts.append(lever)

    # Gabungkan komponen daun pintu + gagang (tetap terpisah dari KusenPintu)
    bpy.ops.object.select_all(action="DESELECT")
    for p in door_parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = door_parts[0]
    bpy.ops.object.join()

    door_obj = bpy.context.active_object
    door_obj.name = "DaunPintu"

    # Setel origin DaunPintu tepat pada sumbu engsel kiri (hinge_x, 0, 0)
    bpy.context.scene.cursor.location = (hinge_x, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    return frame, door_obj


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
    build_pintu_gedung()
    export_glb(DEFAULT_GLB)


if __name__ == "__main__":
    main()