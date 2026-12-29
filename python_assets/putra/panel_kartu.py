"""
P-03 · Panel Pembaca Kartu — Lorong Senja (Putra Suyapratama / 251511056)
Skrip Blender 4.3 Python (bpy) prosedural untuk membentuk boks panel pembaca kartu
RFID tempel dinding dengan bidang sensor miring, bingkai aksen, ikon gelombang kartu,
serta DUA MESH LAMPU INDIKATOR TERPISAH ('IndikatorMerah' dan 'IndikatorHijau')
bermaterial emisi agar dapat diubah dinamis oleh skrip C# (CardReaderPanel.cs).

Orientasi:
  - Pelat belakang rata pada Y = 0, menghadap -Y di Blender (+Z di Godot).
  - Titik asal (origin) berada di tengah pelat belakang (0, 0, 0) agar mudah
    ditempel tepat pada dinding samping Pintu Ruang Staf [5].

Penggunaan:
    blender --background --python python_assets/putra/panel_kartu.py
"""

import math
import os
import sys
import bpy
from mathutils import Vector


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
DEFAULT_GLB = os.path.join(
    REPO_ROOT, "godot_project", "assets", "models", "putra", "panel_kartu.glb"
)


def parse_args():
    argv = sys.argv
    args = argv[argv.index("--") + 1 :] if "--" in argv else []
    out_glb = DEFAULT_GLB
    i = 0
    while i < len(args):
        if args[i] == "--out" and i + 1 < len(args):
            out_glb = args[i + 1]
            i += 2
        else:
            i += 1
    return out_glb


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(
    name,
    base_color,
    metallic=0.0,
    roughness=0.4,
    emission=None,
    emission_strength=0.0,
):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    mat.diffuse_color = (*base_color, 1.0)
    mat.metallic = metallic
    mat.roughness = roughness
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


def set_smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def build_panel_kartu():
    """
    Bangun Panel Pembaca Kartu (lebar 0.14 m, tinggi 0.22 m, tebal ~0.048 m).
    Menghasilkan 3 mesh dalam satu hierarki:
      - BadanPanel (boks tempel dinding, pelat belakang, bidang sensor miring, detail ikon & bezel)
      - IndikatorMerah (mesh terpisah bermaterial emisi merah — status terkunci/ditolak)
      - IndikatorHijau (mesh terpisah bermaterial emisi hijau — status akses diterima)
    """
    mat_backplate = make_material("Mat_PelatDinding", (0.14, 0.16, 0.19), metallic=0.75, roughness=0.35)
    mat_housing = make_material("Mat_BoksPanel", (0.10, 0.12, 0.14), metallic=0.18, roughness=0.38)
    mat_accent = make_material("Mat_AksenTeal", (0.05, 0.30, 0.34), metallic=0.20, roughness=0.32)
    mat_sensor = make_material("Mat_SensorKaca", (0.03, 0.04, 0.06), metallic=0.10, roughness=0.14)
    mat_icon = make_material("Mat_IkonRFID", (0.78, 0.86, 0.92), metallic=0.25, roughness=0.25)
    mat_bezel = make_material("Mat_BezelLogam", (0.72, 0.75, 0.78), metallic=0.90, roughness=0.24)

    mat_led_red = make_material(
        "Mat_LedMerah",
        base_color=(0.95, 0.12, 0.10),
        metallic=0.0,
        roughness=0.18,
        emission=(1.0, 0.10, 0.08),
        emission_strength=4.5,
    )
    mat_led_green = make_material(
        "Mat_LedHijau",
        base_color=(0.12, 0.92, 0.32),
        metallic=0.0,
        roughness=0.18,
        emission=(0.10, 1.0, 0.30),
        emission_strength=4.5,
    )

    body_parts = []

    # 1. Pelat dudukan tempel dinding (rata di Y = 0 .. -0.008)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.004, 0.0))
    backplate = bpy.context.active_object
    backplate.name = "PelatBelakang"
    backplate.scale = (0.142, 0.008, 0.222)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(backplate, width=0.002, segments=2)
    assign_material(backplate, mat_backplate)
    body_parts.append(backplate)

    # 4 sekrup sudut kecil pada pelat belakang
    for sx in (-0.060, 0.060):
        for sz in (-0.098, 0.098):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=14,
                radius=0.004,
                depth=0.004,
                rotation=(math.radians(90), 0.0, 0.0),
                location=(sx, -0.009, sz),
            )
            screw = bpy.context.active_object
            assign_material(screw, mat_bezel)
            set_smooth(screw)
            body_parts.append(screw)

    # 2. Boks utama panel (Y = -0.008 .. -0.036)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.022, 0.0))
    housing = bpy.context.active_object
    housing.scale = (0.122, 0.028, 0.196)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(housing, width=0.004, segments=3)
    assign_material(housing, mat_housing)
    body_parts.append(housing)

    # Bingkai aksen teal tipis di bagian atas boks
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.036, 0.064))
    top_strip = bpy.context.active_object
    top_strip.scale = (0.106, 0.004, 0.042)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(top_strip, width=0.0012, segments=2)
    assign_material(top_strip, mat_accent)
    body_parts.append(top_strip)

    # 3. Dudukan miring + Bidang sensor RFID di bagian bawah (miring 14 derajat menghadap pemain)
    tilt_rad = math.radians(-14.0)
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(0.0, -0.041, -0.028),
        rotation=(tilt_rad, 0.0, 0.0),
    )
    wedge = bpy.context.active_object
    wedge.scale = (0.104, 0.018, 0.112)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(wedge, width=0.0025, segments=2)
    assign_material(wedge, mat_housing)
    body_parts.append(wedge)

    # Permukaan kaca sensor gelap mengkilap di atas wedge miring
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(0.0, -0.050, -0.026),
        rotation=(tilt_rad, 0.0, 0.0),
    )
    sensor_pad = bpy.context.active_object
    sensor_pad.scale = (0.090, 0.003, 0.096)
    bpy.ops.object.transform_apply(scale=True)
    add_bevel(sensor_pad, width=0.001, segments=2)
    assign_material(sensor_pad, mat_sensor)
    body_parts.append(sensor_pad)

    # Ikon siluet kartu & gelombang RFID kecil pada permukaan sensor
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(-0.015, -0.0542, -0.032),
        rotation=(tilt_rad, 0.0, 0.0),
    )
    card_icon = bpy.context.active_object
    card_icon.scale = (0.028, 0.0018, 0.038)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(card_icon, mat_icon)
    body_parts.append(card_icon)

    for idx in range(3):
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(0.010 + idx * 0.0075, -0.0532, -0.024),
            rotation=(tilt_rad, 0.0, 0.0),
        )
        wave_bar = bpy.context.active_object
        wave_bar.scale = (0.0032, 0.0018, 0.012 + idx * 0.008)
        bpy.ops.object.transform_apply(scale=True)
        assign_material(wave_bar, mat_icon)
        body_parts.append(wave_bar)

    # Bezel logam untuk dua lampu indikator LED di bagian atas panel
    led_y = -0.039
    led_z = 0.064
    for lx in (-0.026, 0.026):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24,
            radius=0.013,
            depth=0.006,
            rotation=(math.radians(90), 0.0, 0.0),
            location=(lx, led_y, led_z),
        )
        bezel = bpy.context.active_object
        assign_material(bezel, mat_bezel)
        set_smooth(bezel)
        body_parts.append(bezel)

    # Gabungkan seluruh komponen badan panel
    bpy.ops.object.select_all(action="DESELECT")
    for obj in body_parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = body_parts[0]
    bpy.ops.object.join()
    body_obj = bpy.context.active_object
    body_obj.name = "BadanPanel"

    # 4. MESH TERPISAH 1: IndikatorMerah (kiri — status terkunci / akses ditolak)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24,
        ring_count=14,
        radius=0.0095,
        location=(-0.026, led_y - 0.003, led_z),
    )
    red_led = bpy.context.active_object
    red_led.name = "IndikatorMerah"
    red_led.scale = (1.0, 0.65, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(red_led, mat_led_red)
    set_smooth(red_led)

    # 5. MESH TERPISAH 2: IndikatorHijau (kanan — status kartu valid / akses diterima)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24,
        ring_count=14,
        radius=0.0095,
        location=(0.026, led_y - 0.003, led_z),
    )
    green_led = bpy.context.active_object
    green_led.name = "IndikatorHijau"
    green_led.scale = (1.0, 0.65, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    assign_material(green_led, mat_led_green)
    set_smooth(green_led)

    # Origin BadanPanel tepat di tengah pelat belakang (0, 0, 0)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action="DESELECT")
    body_obj.select_set(True)
    bpy.context.view_layer.objects.active = body_obj
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # Jadikan kedua LED sebagai child dari BadanPanel
    red_led.parent = body_obj
    green_led.parent = body_obj

    return body_obj, red_led, green_led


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
    out_glb = parse_args()
    clear_scene()
    build_panel_kartu()
    export_glb(out_glb)


if __name__ == "__main__":
    main()
