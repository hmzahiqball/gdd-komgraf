"""
H-01 · Pintu Ganda Gedung dan Kusen — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk KusenPintu hitam doff serta dua daun pintu kayu (DaunPintu & DaunPintuKanan)
lengkap dengan jendela kaca intip persegi, pelat gagang dorong putih vertikal,
dan pelat pelindung bawah logam perak-kebiruan dengan origin masing-masing pada sumbu engsel.

Penggunaan:
    blender --background --python python_assets/hilmi/pintu_gedung.py
    blender --background --python python_assets/hilmi/pintu_gedung.py -- --preview docs/assets_list/previews/H01_pintu_gedung_blender.png
"""

import os
import sys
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


def make_material(name, base_color, metallic=0.0, roughness=0.5, alpha=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, alpha)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 0.999:
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    return mat


def assign_material(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_bevel(obj, width=0.0025, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_door_leaf(
    name,
    side_sign,
    mat_wood,
    mat_dark_trim,
    mat_glass,
    mat_handle_white,
    mat_kickplate,
):
    """
    Membangun satu daun pintu (kiri: side_sign=-1, kanan: side_sign=+1).
    Lebar total bukaan dalam kusen: X in [-0.705, +0.705] (1.41 m), tinggi Z in [0.0, 2.245].
    Engsel kiri di X = -0.700, engsel kanan di X = +0.700.
    """
    hinge_x = 0.700 * side_sign
    # Daun pintu kayu membentang dari X = 0.014..0.702 (lebar 0.688 m) + lis tengah hitam X = 0.002..0.014
    leaf_center_x = 0.358 * side_sign
    leaf_width = 0.688
    leaf_depth = 0.046
    leaf_height = 2.236
    leaf_center_z = 1.122  # Z: 0.004 .. 2.240

    win_center_x = 0.365 * side_sign
    win_center_z = 1.520
    win_width = 0.350
    win_height = 0.680

    parts = []

    # 1. Badan utama daun pintu kayu dengan lubang jendela kaca (Boolean Difference)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(leaf_center_x, 0.0, leaf_center_z))
    wood_body = bpy.context.active_object
    wood_body.scale = (leaf_width, leaf_depth, leaf_height)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(win_center_x, 0.0, win_center_z))
    win_cutter = bpy.context.active_object
    win_cutter.scale = (win_width, 0.16, win_height)
    bpy.ops.object.transform_apply(scale=True)

    bool_mod = wood_body.modifiers.new(name="CutWindow", type="BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.object = win_cutter
    bpy.context.view_layer.objects.active = wood_body
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(win_cutter, do_unlink=True)

    add_bevel(wood_body, width=0.002, segments=2)
    assign_material(wood_body, mat_wood)
    parts.append(wood_body)

    # 2. Lis penutup celah tengah berwarna hitam doff (astragal tengah seperti referensi)
    trim_x = 0.008 * side_sign
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(trim_x, 0.0, leaf_center_z))
    center_trim = bpy.context.active_object
    center_trim.scale = (0.014, leaf_depth + 0.004, leaf_height)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(center_trim, mat_dark_trim)
    parts.append(center_trim)

    # 3. Kaca intip biru muda semi-transparan di bagian atas daun pintu
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(win_center_x, 0.0, win_center_z))
    glass_pane = bpy.context.active_object
    glass_pane.scale = (win_width - 0.004, 0.010, win_height - 0.004)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(glass_pane, mat_glass)
    parts.append(glass_pane)

    # 4. Pelat gagang dorong vertikal berwarna putih bersih di tepi tengah (depan & belakang)
    handle_x = 0.056 * side_sign
    handle_z = 1.060
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(handle_x, 0.0, handle_z))
    push_plate = bpy.context.active_object
    push_plate.scale = (0.068, leaf_depth + 0.014, 0.460)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(push_plate, width=0.002, segments=2)
    assign_material(push_plate, mat_handle_white)
    parts.append(push_plate)

    # Pegangan tarik vertikal tipis di atas pelat putih (depan & belakang)
    for face_y in (-0.036, 0.036):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(handle_x, face_y, handle_z))
        grip = bpy.context.active_object
        grip.scale = (0.020, 0.014, 0.300)
        bpy.ops.object.transform_apply(scale=True)
        add_bevel(grip, width=0.002, segments=2)
        assign_material(grip, mat_handle_white)
        parts.append(grip)

    # 5. Pelat besi pelindung bawah (kickplate) perak-kebiruan
    kick_z = 0.084  # Z: 0.004 .. 0.164 (tinggi 16 cm)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(leaf_center_x, 0.0, kick_z))
    kick_plate = bpy.context.active_object
    kick_plate.scale = (leaf_width + 0.002, leaf_depth + 0.006, 0.160)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(kick_plate, width=0.0015, segments=2)
    assign_material(kick_plate, mat_kickplate)
    parts.append(kick_plate)

    # Gabungkan seluruh bagian daun pintu menjadi satu objek mesh
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()

    leaf_obj = bpy.context.active_object
    leaf_obj.name = name

    # Setel origin tepat di sumbu engsel samping (hinge_x, 0, 0)
    bpy.context.scene.cursor.location = (hinge_x, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return leaf_obj


def build_pintu_gedung():
    mat_frame = make_material("Mat_KusenHitamGedung", (0.065, 0.068, 0.075), metallic=0.22, roughness=0.46)
    mat_wood = make_material("Mat_DaunPintuKayuCoklat", (0.42, 0.20, 0.095), metallic=0.0, roughness=0.48)
    mat_glass = make_material("Mat_KacaIntipBiru", (0.48, 0.74, 0.96), metallic=0.10, roughness=0.08, alpha=0.40)
    mat_handle = make_material("Mat_PelatGagangPutih", (0.93, 0.94, 0.96), metallic=0.08, roughness=0.24)
    mat_kick = make_material("Mat_PelatBawahPerakBiru", (0.50, 0.60, 0.74), metallic=0.72, roughness=0.28)

    # 1. KUSEN PINTU HITAM DOFF (Boolean: luar 1.56 x 0.16 x 2.32 m, bukaan dalam 1.41 x 2.245 m)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.16))
    frame = bpy.context.active_object
    frame.name = "KusenPintu"
    frame.scale = (1.56, 0.16, 2.32)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.115))
    cutter = bpy.context.active_object
    cutter.scale = (1.41, 0.34, 2.26)
    bpy.ops.object.transform_apply(scale=True)

    bool_mod = frame.modifiers.new(name="CutOpening", type="BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.object = cutter
    bpy.context.view_layer.objects.active = frame
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

    add_bevel(frame, width=0.003, segments=2)
    assign_material(frame, mat_frame)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.context.view_layer.objects.active = frame
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # 2. DAUN PINTU KIRI ('DaunPintu') & KANAN ('DaunPintuKanan')
    left_leaf = build_door_leaf(
        name="DaunPintu",
        side_sign=-1.0,
        mat_wood=mat_wood,
        mat_dark_trim=mat_frame,
        mat_glass=mat_glass,
        mat_handle_white=mat_handle,
        mat_kickplate=mat_kick,
    )
    right_leaf = build_door_leaf(
        name="DaunPintuKanan",
        side_sign=1.0,
        mat_wood=mat_wood,
        mat_dark_trim=mat_frame,
        mat_glass=mat_glass,
        mat_handle_white=mat_handle,
        mat_kickplate=mat_kick,
    )

    return frame, left_leaf, right_leaf


def render_preview(preview_path):
    os.makedirs(os.path.dirname(os.path.abspath(preview_path)), exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = (
        "BLENDER_EEVEE_NEXT"
        if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
        else "BLENDER_EEVEE"
    )
    scene.render.resolution_x = 900
    scene.render.resolution_y = 960
    scene.render.filepath = os.path.abspath(preview_path)

    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.86, 0.89, 0.93, 1.0)
        bg.inputs[1].default_value = 1.0
    scene.world = world

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 55
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = (0.0, -3.45, 1.18)

    target = bpy.data.objects.new("CamTarget", None)
    target.location = (0.0, 0.0, 1.16)
    bpy.context.collection.objects.link(target)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    scene.camera = cam_obj

    key_data = bpy.data.lights.new(name="KeyLight", type="AREA")
    key_data.energy = 140.0
    key_data.size = 2.6
    key_obj = bpy.data.objects.new(name="KeyLight", object_data=key_data)
    key_obj.location = (1.3, -2.6, 2.4)
    bpy.context.collection.objects.link(key_obj)

    bpy.ops.render.render(write_still=True)
    print(f"[OK] Render preview selesai: {preview_path}")


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
    )
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def parse_preview_arg():
    if "--" in sys.argv:
        extra = sys.argv[sys.argv.index("--") + 1 :]
        if "--preview" in extra:
            idx = extra.index("--preview")
            if idx + 1 < len(extra):
                return extra[idx + 1]
    return None


def main():
    clear_scene()
    build_pintu_gedung()
    export_glb(DEFAULT_GLB)
    preview_arg = parse_preview_arg()
    if preview_arg:
        preview_full = preview_arg if os.path.isabs(preview_arg) else os.path.join(REPO_ROOT, preview_arg)
        render_preview(preview_full)


if __name__ == "__main__":
    main()
