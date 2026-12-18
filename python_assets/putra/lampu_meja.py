"""
P-04 · Lampu Meja Interaktif — Lorong Senja (Putra Suyapratama / 251511056)
Skrip Blender 4.3 Python (bpy) prosedural untuk membentuk lampu meja belajar/staf
dengan alas berundak, tombol sakelar, tiang penyangga miring berengsel, kap kerucut
terpancung, serta MESH BOHLAM TERPISAH ('Bohlam') bermaterial emisi untuk umpan balik
nyala/padam di Godot C# (ToggleLamp.cs).

Penggunaan:
    blender --background --python python_assets/putra/lampu_meja.py
    blender --background --python python_assets/putra/lampu_meja.py -- --preview docs/assets_list/previews/P04_lampu_meja_blender.png
"""

import math
import os
import sys
import bpy
from mathutils import Vector


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
DEFAULT_GLB = os.path.join(
    REPO_ROOT, "godot_project", "assets", "models", "putra", "lampu_meja.glb"
)


def parse_args():
    argv = sys.argv
    args = argv[argv.index("--") + 1 :] if "--" in argv else []
    out_glb = DEFAULT_GLB
    preview_path = None
    i = 0
    while i < len(args):
        if args[i] == "--out" and i + 1 < len(args):
            out_glb = args[i + 1]
            i += 2
        elif args[i] == "--preview" and i + 1 < len(args):
            preview_path = args[i + 1]
            i += 2
        else:
            i += 1
    return out_glb, preview_path


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name, base_color, metallic=0.0, roughness=0.4, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def assign_material(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def set_smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def add_bevel(obj, width=0.002, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def build_lampu_meja():
    """
    Bangun Lampu Meja Interaktif (tinggi ~0.44 m, origin di alas Z=0).
    Menghasilkan 2 mesh dalam satu root hierarchy:
      - BadanLampu (alas, sakelar, tiang, engsel, kap luar & dalam)
      - Bohlam (mesh terpisah bermaterial emisi agar dapat diubah dinamis oleh ToggleLamp.cs)
    """
    mat_body = make_material("Mat_BodiLampu", (0.10, 0.22, 0.20), metallic=0.35, roughness=0.34)
    mat_metal = make_material("Mat_TiangLogam", (0.72, 0.64, 0.44), metallic=0.88, roughness=0.26)
    mat_shade_inner = make_material("Mat_KapDalam", (0.95, 0.93, 0.88), metallic=0.0, roughness=0.50)
    mat_switch = make_material("Mat_SakelarMerah", (0.76, 0.14, 0.12), metallic=0.05, roughness=0.38)
    mat_bulb = make_material(
        "Mat_BohlamEmisi",
        base_color=(1.0, 0.94, 0.76),
        metallic=0.0,
        roughness=0.15,
        emission=(1.0, 0.82, 0.45),
        emission_strength=6.0,
    )

    body_parts = []

    # 1. Alas silinder berundak (Z = 0 .. 0.032)
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.090, depth=0.018, location=(0.0, 0.0, 0.009))
    base_low = bpy.context.active_object
    add_bevel(base_low, width=0.0025, segments=2)
    assign_material(base_low, mat_body)
    set_smooth(base_low)
    body_parts.append(base_low)

    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.072, depth=0.014, location=(0.0, 0.0, 0.024))
    base_top = bpy.context.active_object
    add_bevel(base_top, width=0.002, segments=2)
    assign_material(base_top, mat_body)
    set_smooth(base_top)
    body_parts.append(base_top)

    # Tombol sakelar kecil di depan alas
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.048, 0.034))
    sw = bpy.context.active_object
    sw.scale = (0.018, 0.024, 0.009)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(sw, width=0.0015, segments=2)
    assign_material(sw, mat_switch)
    body_parts.append(sw)

    # 2. Dudukan & Tiang bawah miring ke belakang
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.015, depth=0.022, location=(0.0, 0.032, 0.038))
    mount = bpy.context.active_object
    assign_material(mount, mat_metal)
    set_smooth(mount)
    body_parts.append(mount)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=20,
        radius=0.0075,
        depth=0.22,
        location=(0.0, 0.064, 0.145),
        rotation=(math.radians(-16), 0.0, 0.0),
    )
    arm_lower = bpy.context.active_object
    assign_material(arm_lower, mat_metal)
    set_smooth(arm_lower)
    body_parts.append(arm_lower)

    # Engsel tengah (knuckle)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=0.013,
        depth=0.026,
        location=(0.0, 0.094, 0.248),
        rotation=(0.0, math.radians(90), 0.0),
    )
    joint_mid = bpy.context.active_object
    assign_material(joint_mid, mat_metal)
    set_smooth(joint_mid)
    body_parts.append(joint_mid)

    # 3. Tiang atas condong ke depan menuju area meja
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=20,
        radius=0.0068,
        depth=0.20,
        location=(0.0, 0.040, 0.330),
        rotation=(math.radians(33), 0.0, 0.0),
    )
    arm_upper = bpy.context.active_object
    assign_material(arm_upper, mat_metal)
    set_smooth(arm_upper)
    body_parts.append(arm_upper)

    # Engsel leher kap lampu
    head_pivot = Vector((0.0, -0.015, 0.412))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.013, location=head_pivot)
    joint_head = bpy.context.active_object
    assign_material(joint_head, mat_metal)
    set_smooth(joint_head)
    body_parts.append(joint_head)

    # 4. Kap kerucut terpancung (miring menghadap ke bawah depan untuk menyorot meja/kunci)
    shade_rot_x = math.radians(-26)
    # Top cap belakang kap
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28,
        radius=0.032,
        depth=0.042,
        location=(0.0, -0.025, 0.398),
        rotation=(shade_rot_x, 0.0, 0.0),
    )
    cap_neck = bpy.context.active_object
    assign_material(cap_neck, mat_body)
    set_smooth(cap_neck)
    body_parts.append(cap_neck)

    # Kap luar berongga (kerucut terpancung + solidify)
    bpy.ops.mesh.primitive_cone_add(
        vertices=36,
        radius1=0.088,
        radius2=0.032,
        depth=0.115,
        end_fill_type="NOTHING",
        location=(0.0, -0.058, 0.335),
        rotation=(shade_rot_x, 0.0, 0.0),
    )
    shade = bpy.context.active_object
    solid = shade.modifiers.new(name="Solidify", type="SOLIDIFY")
    solid.thickness = 0.005
    solid.offset = -1.0
    bpy.context.view_layer.objects.active = shade
    bpy.ops.object.modifier_apply(modifier=solid.name)
    assign_material(shade, mat_body)
    set_smooth(shade)
    body_parts.append(shade)

    # Reflektor dalam warna krem putih
    bpy.ops.mesh.primitive_cone_add(
        vertices=32,
        radius1=0.081,
        radius2=0.029,
        depth=0.105,
        end_fill_type="NOTHING",
        location=(0.0, -0.056, 0.338),
        rotation=(shade_rot_x, 0.0, 0.0),
    )
    reflector = bpy.context.active_object
    assign_material(reflector, mat_shade_inner)
    set_smooth(reflector)
    body_parts.append(reflector)

    # Gabungkan seluruh bagian non-emisi menjadi BadanLampu
    bpy.ops.object.select_all(action="DESELECT")
    for obj in body_parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = body_parts[0]
    bpy.ops.object.join()
    body_obj = bpy.context.active_object
    body_obj.name = "BadanLampu"

    # 5. MESH BOHLAM TERPISAH ('Bohlam') bermaterial emisi untuk ToggleLamp.cs di Godot
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24,
        ring_count=16,
        radius=0.028,
        location=(0.0, -0.054, 0.332),
    )
    bulb_obj = bpy.context.active_object
    bulb_obj.name = "Bohlam"
    bulb_obj.scale = (1.0, 1.0, 1.18)
    bulb_obj.rotation_euler = (shade_rot_x, 0.0, 0.0)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(bulb_obj, mat_bulb)
    set_smooth(bulb_obj)

    # Set origin kedua objek di (0, 0, 0) tepat di tengah alas lampu
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    for obj in (body_obj, bulb_obj):
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # Jadikan Bohlam sebagai child dari BadanLampu agar rapi saat diimpor di Godot
    bulb_obj.parent = body_obj

    return body_obj, bulb_obj


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=False,
        export_apply=True,
    )
    print(f"[OK] Ekspor GLB selesai: {filepath}")


def render_studio_preview(body_obj, preview_path):
    os.makedirs(os.path.dirname(preview_path), exist_ok=True)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.resolution_x = 800
    scene.render.resolution_y = 540
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.028, 0.035, 0.055, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    # Meja gelap Ruang Staf
    bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    mat_floor = make_material("Mat_MejaStaf", (0.14, 0.10, 0.075), metallic=0.0, roughness=0.52)
    assign_material(floor, mat_floor)

    # SpotLight di dalam kap lampu untuk mensimulasikan sorot lampu meja menyala di Ruang Staf
    bpy.ops.object.light_add(
        type="SPOT",
        location=(0.0, -0.060, 0.315),
        rotation=(math.radians(-26), 0.0, 0.0),
    )
    desk_spot = bpy.context.active_object
    desk_spot.data.energy = 28.0
    desk_spot.data.color = (1.0, 0.82, 0.48)
    desk_spot.data.spot_size = math.radians(78)
    desk_spot.data.spot_blend = 0.45
    desk_spot.data.shadow_soft_size = 0.03

    # Rim light senja kebiruan lembut
    bpy.ops.object.light_add(type="AREA", location=(-0.55, 0.45, 0.55))
    rim_light = bpy.context.active_object
    rim_light.data.energy = 22.0
    rim_light.data.size = 0.50
    rim_light.data.color = (0.60, 0.76, 1.0)
    rim_light.rotation_euler = (math.radians(-48), math.radians(-10), math.radians(-135))

    # Fill light depan lembut agar detail bodi dan sakelar terlihat jelas
    bpy.ops.object.light_add(type="AREA", location=(0.50, -0.55, 0.45))
    fill_light = bpy.context.active_object
    fill_light.data.energy = 16.0
    fill_light.data.size = 0.45
    fill_light.data.color = (1.0, 0.90, 0.78)
    fill_light.rotation_euler = (math.radians(52), math.radians(10), math.radians(42))

    # Kamera 3/4 menampilkan seluruh lampu dari alas + sakelar hingga puncak kap
    target = Vector((0.0, -0.01, 0.22))
    bpy.ops.object.camera_add(location=(0.56, -0.76, 0.36))
    cam = bpy.context.active_object
    cam.data.lens = 44
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    scene.render.filepath = preview_path
    bpy.ops.render.render(write_still=True)
    print(f"[OK] Pratinjau PNG selesai: {preview_path}")


def main():
    out_glb, preview_path = parse_args()
    clear_scene()
    body_obj, _ = build_lampu_meja()
    export_glb(out_glb)
    if preview_path:
        render_studio_preview(body_obj, preview_path)


if __name__ == "__main__":
    main()
