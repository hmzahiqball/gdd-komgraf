"""
H-05 · Lampu Bohlam Plafon Lorong — Lorong Senja (Hilmi Kautsar / 251511041)
Membentuk fiting plafon bulat, ulir logam E27, leher plastik putih bohlam A60,
dan kubah kaca bulat BohlamLampu terpisah beremisi kuning-putih hangat untuk dipasang di langit-langit.

Penggunaan:
    blender --background --python python_assets/hilmi/lampu_lorong.py
    blender --background --python python_assets/hilmi/lampu_lorong.py -- --preview docs/assets_list/previews/H05_lampu_lorong_blender.png
"""

import math
import os
import sys
import bpy
import bmesh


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


def create_revolved_object(name, profile_rz, segments=36, smooth=True):
    """Membuat objek mesh hasil putaran profil (radius, z) mengelilingi sumbu Z."""
    bm = bmesh.new()
    rings = []

    for r, z in profile_rz:
        if r <= 1e-6:
            v = bm.verts.new((0.0, 0.0, z))
            rings.append([v])
        else:
            ring = []
            for j in range(segments):
                angle = (2.0 * math.pi * j) / segments
                ring.append(bm.verts.new((r * math.cos(angle), r * math.sin(angle), z)))
            rings.append(ring)

    bm.verts.ensure_lookup_table()

    for i in range(len(rings) - 1):
        top_ring = rings[i]
        bot_ring = rings[i + 1]
        if len(top_ring) == 1 and len(bot_ring) > 1:
            pole = top_ring[0]
            for j in range(segments):
                jn = (j + 1) % segments
                bm.faces.new((pole, bot_ring[jn], bot_ring[j]))
        elif len(top_ring) > 1 and len(bot_ring) == 1:
            pole = bot_ring[0]
            for j in range(segments):
                jn = (j + 1) % segments
                bm.faces.new((top_ring[j], pole, top_ring[jn]))
        elif len(top_ring) > 1 and len(bot_ring) > 1:
            for j in range(segments):
                jn = (j + 1) % segments
                bm.faces.new((top_ring[j], bot_ring[j], bot_ring[jn], top_ring[jn]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def build_lampu_lorong():
    # Material fiting plafon hitam doff, ulir logam E27 perak, leher putih bohlam A60, & kaca bohlam hangat
    mat_socket = make_material("Mat_FitingPlafon", (0.14, 0.15, 0.17), metallic=0.15, roughness=0.42)
    mat_thread = make_material("Mat_UlirLogamE27", (0.76, 0.78, 0.82), metallic=0.90, roughness=0.22)
    mat_collar = make_material("Mat_LeherBohlamPutih", (0.92, 0.93, 0.95), metallic=0.0, roughness=0.32)
    mat_bulb = make_material(
        "Mat_BohlamSenja",
        (1.0, 0.93, 0.78),
        roughness=0.18,
        emission=(1.0, 0.80, 0.40),
        emission_strength=4.0,
    )

    frame_parts = []

    # 1. Fiting plafon bulat (menempel rata di plafon Z = 0.0, menggantung ke bawah -Z)
    socket_profile = [
        (0.0, 0.0),
        (0.072, 0.0),
        (0.072, -0.009),
        (0.064, -0.015),
        (0.036, -0.019),
        (0.033, -0.043),
        (0.028, -0.046),
        (0.0, -0.046),
    ]
    socket_obj = create_revolved_object("FitingPlafon", socket_profile, segments=36, smooth=True)
    assign_material(socket_obj, mat_socket)
    frame_parts.append(socket_obj)

    # 2. Pangkal ulir logam E27 (terlihat di antara fiting dan leher putih bohlam)
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.0242, depth=0.032, location=(0.0, 0.0, -0.061))
    screw_cyl = bpy.context.active_object
    for poly in screw_cyl.data.polygons:
        poly.use_smooth = True
    assign_material(screw_cyl, mat_thread)
    frame_parts.append(screw_cyl)

    for tz in (-0.050, -0.057, -0.064, -0.071):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.0248,
            minor_radius=0.0021,
            major_segments=36,
            minor_segments=10,
            location=(0.0, 0.0, tz),
        )
        thread_ring = bpy.context.active_object
        for poly in thread_ring.data.polygons:
            poly.use_smooth = True
        assign_material(thread_ring, mat_thread)
        frame_parts.append(thread_ring)

    # 3. Leher plastik putih bohlam LED A60 (melebar mulus menuju kubah kaca di Z = -0.148)
    collar_profile = [
        (0.0, -0.075),
        (0.0235, -0.075),
        (0.0265, -0.080),
        (0.0288, -0.091),
        (0.0328, -0.105),
        (0.0398, -0.120),
        (0.0504, -0.134),
        (0.0577, -0.148),
        (0.0, -0.148),
    ]
    collar_obj = create_revolved_object("LeherBohlamA60", collar_profile, segments=36, smooth=True)
    assign_material(collar_obj, mat_collar)
    frame_parts.append(collar_obj)

    # Gabungkan bagian non-emisif menjadi RangkaLampu
    bpy.ops.object.select_all(action="DESELECT")
    for part in frame_parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = frame_parts[0]
    bpy.ops.object.join()

    frame_obj = bpy.context.active_object
    frame_obj.name = "RangkaLampu"
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    # 4. KUBAH BOHLAM BULAT TERPISAH (nama 'BohlamLampu' wajib dipertahankan untuk CorridorLightFlicker.cs)
    # Pusat bola di Z = -0.178 dengan jari-jari R = 0.065 m -> di Z = -0.148 jari-jarinya tepat 0.05766 m
    sphere_center_z = -0.178
    sphere_radius = 0.065
    start_angle = math.asin(0.030 / sphere_radius)  # +0.4799 rad pada Z = -0.148, turun ke -pi/2 di ujung bawah
    dome_steps = 18

    bulb_profile = [(0.0, -0.148)]
    for k in range(dome_steps):
        t = k / (dome_steps - 1)
        phi = start_angle * (1.0 - t) + (-0.5 * math.pi) * t
        r = max(0.0, sphere_radius * math.cos(phi))
        z = sphere_center_z + sphere_radius * math.sin(phi)
        bulb_profile.append((r, z))
    bulb_profile[-1] = (0.0, sphere_center_z - sphere_radius)

    bulb_obj = create_revolved_object("BohlamLampu", bulb_profile, segments=36, smooth=True)
    assign_material(bulb_obj, mat_bulb)
    bpy.ops.object.select_all(action="DESELECT")
    bulb_obj.select_set(True)
    bpy.context.view_layer.objects.active = bulb_obj
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")

    return frame_obj, bulb_obj


def render_preview(preview_path):
    os.makedirs(os.path.dirname(os.path.abspath(preview_path)), exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x = 800
    scene.render.resolution_y = 800
    scene.render.filepath = os.path.abspath(preview_path)

    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.16, 0.17, 0.20, 1.0)
        bg.inputs[1].default_value = 0.9
    scene.world = world

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 65
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = (0.34, -0.34, -0.05)

    target = bpy.data.objects.new("CamTarget", None)
    target.location = (0.0, 0.0, -0.125)
    bpy.context.collection.objects.link(target)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    scene.camera = cam_obj

    key_data = bpy.data.lights.new(name="KeyLight", type="AREA")
    key_data.energy = 18.0
    key_data.size = 0.6
    key_obj = bpy.data.objects.new(name="KeyLight", object_data=key_data)
    key_obj.location = (0.4, -0.5, 0.25)
    bpy.context.collection.objects.link(key_obj)

    bpy.ops.render.render(write_still=True)
    print(f"[OK] Render preview selesai: {preview_path}")


def export_glb(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=filepath, export_format="GLB", use_selection=False, export_apply=True)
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
    build_lampu_lorong()
    export_glb(DEFAULT_GLB)
    preview_arg = parse_preview_arg()
    if preview_arg:
        preview_full = preview_arg if os.path.isabs(preview_arg) else os.path.join(REPO_ROOT, preview_arg)
        render_preview(preview_full)


if __name__ == "__main__":
    main()
