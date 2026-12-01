"""Build the Capsule Club web asset and its five-second GLB pull animation."""

import bmesh
import bpy
import math
import random
from mathutils import Vector
from pathlib import Path


if "__file__" in globals():
    ROOT = Path(__file__).resolve().parent.parent
else:
    blend_path = Path(bpy.data.filepath).resolve() if bpy.data.filepath else Path.cwd()
    ROOT = blend_path.parent.parent if blend_path.suffix.lower() == ".blend" else blend_path
BLEND_OUT = ROOT / "assets" / "CapsuleClub.blend"
GLB_OUT = ROOT / "public" / "models" / "capsule-club.glb"
PREVIEW_OUT = ROOT / "assets" / "capsule-club-blender-preview.png"

random.seed(18)

# Use a dedicated scene in interactive Blender; reuse the current scene in headless mode.
has_window = bpy.context.window is not None
old_scene = bpy.data.scenes.get("Capsule Club | Web Asset")
if old_scene:
    if has_window:
        fallback_scene = bpy.data.scenes.get("Scene") or next(scene for scene in bpy.data.scenes if scene != old_scene)
        bpy.context.window.scene = fallback_scene
    bpy.data.scenes.remove(old_scene, do_unlink=True)
for old_collection_name in ("Capsule Club | GLB Asset", "Render Rig | excluded from GLB"):
    old_collection = bpy.data.collections.get(old_collection_name)
    if old_collection:
        bpy.data.collections.remove(old_collection, do_unlink=True)
for orphan in list(bpy.data.objects):
    if not orphan.users_collection:
        bpy.data.objects.remove(orphan, do_unlink=True)
asset_scene = bpy.data.scenes.new("Capsule Club | Web Asset") if has_window else bpy.context.scene
asset_scene.name = "Capsule Club | Web Asset"
asset_collection = bpy.data.collections.new("Capsule Club | GLB Asset")
rig_collection = bpy.data.collections.new("Render Rig | excluded from GLB")
asset_scene.collection.children.link(asset_collection)
asset_scene.collection.children.link(rig_collection)
if has_window:
    bpy.context.window.scene = asset_scene

view_layer = bpy.context.view_layer


def activate_collection(collection):
    def find_layer(layer, name):
        if layer.collection.name == name:
            return layer
        for child in layer.children:
            found = find_layer(child, name)
            if found:
                return found
        return None

    layer = find_layer(view_layer.layer_collection, collection.name)
    if layer:
        view_layer.active_layer_collection = layer


def link_to_asset(obj):
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    asset_collection.objects.link(obj)
    return obj


def make_mat(name, color, roughness=0.35, metallic=0.0, emission=None, emission_strength=0.0, alpha=1.0):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.diffuse_color = (*color, alpha)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, alpha)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Alpha"].default_value = alpha
    if emission:
        emission_socket = shader.inputs.get("Emission Color") or shader.inputs.get("Emission")
        if emission_socket:
            emission_socket.default_value = (*emission, 1.0)
        strength_socket = shader.inputs.get("Emission Strength")
        if strength_socket:
            strength_socket.default_value = emission_strength
    if alpha < 1:
        try:
            material.surface_render_method = "DITHERED"
        except Exception:
            pass
    return material


def smooth(obj):
    if obj.type == "MESH":
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def add_bevel(obj, width=0.025, segments=3):
    if width <= 0:
        return obj
    bevel = obj.modifiers.new("Soft machined edges", "BEVEL")
    bevel.width = width
    bevel.segments = segments
    bevel.limit_method = "ANGLE"
    normal = obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    normal.keep_sharp = True
    return obj


def add_cylinder(name, radius, depth, location, material, vertices=64, bevel=0.025, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = link_to_asset(bpy.context.object)
    obj.name = name
    smooth(obj)
    if material:
        obj.data.materials.append(material)
    add_bevel(obj, bevel)
    return obj


def add_box(name, location, scale, material, bevel=0.025, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = link_to_asset(bpy.context.object)
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        obj.data.materials.append(material)
    add_bevel(obj, bevel)
    return obj


def add_sphere(name, location, scale, material, segments=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=location)
    obj = link_to_asset(bpy.context.object)
    obj.name = name
    obj.scale = scale if isinstance(scale, tuple) else (scale, scale, scale)
    if material:
        obj.data.materials.append(material)
    smooth(obj)
    return obj


def add_torus(name, location, major_radius, minor_radius, material, rotation=(0, 0, 0), major_segments=64):
    bpy.ops.mesh.primitive_torus_add(major_segments=major_segments, minor_segments=12, major_radius=major_radius, minor_radius=minor_radius, location=location, rotation=rotation)
    obj = link_to_asset(bpy.context.object)
    obj.name = name
    if material:
        obj.data.materials.append(material)
    smooth(obj)
    return obj


def add_curve(name, points, material, bevel=0.018):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 16
    data.bevel_depth = bevel
    data.bevel_resolution = 3
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, data)
    asset_collection.objects.link(obj)
    if material:
        obj.data.materials.append(material)
    return obj


def add_empty(name, location=(0, 0, 0), display="PLAIN_AXES", size=0.22):
    obj = bpy.data.objects.new(name, None)
    asset_collection.objects.link(obj)
    obj.location = location
    obj.empty_display_type = display
    obj.empty_display_size = size
    return obj


def parent_keep_world(obj, parent):
    bpy.context.view_layer.update()
    matrix = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = matrix
    bpy.context.view_layer.update()


def create_hemisphere(name, material, upper=True, radius=0.4, segments=40, rings=24):
    mesh = bpy.data.meshes.new(name + " Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius)
    to_delete = []
    for face in bm.faces:
        z = face.calc_center_median().z
        if (upper and z < -0.00001) or ((not upper) and z > 0.00001):
            to_delete.append(face)
    bmesh.ops.delete(bm, geom=to_delete, context="FACES")
    loose = [vertex for vertex in bm.verts if not vertex.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    asset_collection.objects.link(obj)
    obj.data.materials.append(material)
    smooth(obj)
    return obj


def set_keys(obj, name, location_keys=None, rotation_keys=None, scale_keys=None):
    action = bpy.data.actions.new(name + " | " + obj.name)
    obj.animation_data_create()
    obj.animation_data.action = action
    if location_keys:
        for frame, value in location_keys:
            obj.location = value
            obj.keyframe_insert(data_path="location", frame=frame, group=name)
    if rotation_keys:
        for frame, value in rotation_keys:
            obj.rotation_euler = value
            obj.keyframe_insert(data_path="rotation_euler", frame=frame, group=name)
    if scale_keys:
        for frame, value in scale_keys:
            obj.scale = value
            obj.keyframe_insert(data_path="scale", frame=frame, group=name)
    obj.animation_data.action = None
    track = obj.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, action)
    strip.blend_type = "REPLACE"
    strip.extrapolation = "NOTHING"
    return action


activate_collection(asset_collection)

porcelain = make_mat("Imperial vermilion enamel", (0.62, 0.025, 0.018), 0.16, 0.25)
porcelain_light = make_mat("Warm ivory porcelain", (0.87, 0.68, 0.40), 0.22, 0.10)
gold = make_mat("Brushed antique gold", (0.78, 0.40, 0.07), 0.20, 0.72)
gold_light = make_mat("Polished champagne gold", (0.97, 0.59, 0.17), 0.17, 0.75)
ink = make_mat("Deep midnight teal", (0.018, 0.075, 0.075), 0.32, 0.42)
dark = make_mat("Shadowed brass", (0.095, 0.055, 0.026), 0.33, 0.72)
glass = make_mat("Globe clear glass", (0.72, 0.86, 0.82), 0.09, 0.08, emission=(0.22, 0.39, 0.35), emission_strength=0.08, alpha=0.18)
pink = make_mat("Sakura blush", (0.95, 0.48, 0.53), 0.31, 0.06)
pink_light = make_mat("Sakura petal light", (1.0, 0.72, 0.69), 0.31, 0.04)
white = make_mat("Moon fox porcelain", (0.91, 0.83, 0.68), 0.26, 0.08)
white_highlight = make_mat("Fox cream highlight", (1.0, 0.94, 0.82), 0.24, 0.02)
black = make_mat("Ink black", (0.018, 0.016, 0.02), 0.19, 0.12)
red = make_mat("Cinnabar lacquer", (0.78, 0.035, 0.018), 0.17, 0.22)
green = make_mat("Jade green", (0.015, 0.48, 0.32), 0.18, 0.12)
blue = make_mat("Lantern blue", (0.035, 0.27, 0.72), 0.18, 0.12)
violet = make_mat("Amethyst", (0.42, 0.07, 0.68), 0.18, 0.18, emission=(0.17, 0.05, 0.34), emission_strength=0.12)
amber = make_mat("Amber light", (0.95, 0.47, 0.08), 0.2, 0.22, emission=(0.95, 0.25, 0.035), emission_strength=0.48)
moon_mat = make_mat("Moon warm emission", (0.91, 0.77, 0.54), 0.58, 0.02, emission=(0.66, 0.48, 0.24), emission_strength=1.25)

# Japanese-inspired night stage and subtle props.
stage = add_cylinder("Display plinth | dark jade", 2.78, 0.13, (0.02, 0.1, -0.07), ink, bevel=0.05)
stage_trim = add_torus("Display plinth | gold inlay", (0.02, 0.1, 0.01), 2.72, 0.022, gold_light)
add_cylinder("Stage floor | shadow", 4.7, 0.1, (0, 0.3, -0.19), make_mat("Night floor", (0.015, 0.055, 0.056), 0.32, 0.28), bevel=0.02)
moon = add_sphere("Moon | soft glow", (2.65, 1.7, 3.75), (0.52, 0.52, 0.52), moon_mat, 40, 26)
moon_ring = add_torus("Moon halo", (2.65, 1.7, 3.75), 0.64, 0.012, gold_light, rotation=(math.pi / 2, 0, 0))

# Branch silhouettes and dimensional sakura blooms.
branch_mat = make_mat("Sakura branch", (0.13, 0.062, 0.042), 0.43, 0.08)
for side in (-1, 1):
    x0 = side * 2.1
    add_curve(f"Sakura branch {side}", [(x0, 0.25, 3.25), (x0 + side * 0.55, 0.25, 3.75), (x0 + side * 0.9, 0.2, 4.35), (x0 + side * 1.2, 0.15, 4.55)], branch_mat, 0.025)
    add_curve(f"Sakura branch fork {side}", [(x0 + side * 0.45, 0.25, 3.65), (x0 + side * 0.82, 0.25, 3.86), (x0 + side * 1.05, 0.2, 4.12)], branch_mat, 0.016)


def add_blossom(name, center, radius=0.13, petal_material=None):
    petal_material = petal_material or pink_light
    cx, cy, cz = center
    objects = []
    for i in range(5):
        angle = i * math.tau / 5
        x = cx + math.cos(angle) * radius * 0.56
        z = cz + math.sin(angle) * radius * 0.56
        objects.append(add_sphere(f"{name} petal {i+1}", (x, cy, z), (radius * 0.46, 0.055, radius * 0.3), petal_material, 16, 12))
    objects.append(add_sphere(f"{name} heart", (cx, cy - 0.065, cz), (0.045, 0.035, 0.045), gold_light, 16, 10))
    return objects


for index, center in enumerate([
    (-3.0, 0.1, 3.8), (-2.65, 0.12, 4.2), (-2.25, 0.13, 4.45),
    (-1.7, 0.15, 4.25), (2.2, 0.1, 4.2), (2.55, 0.12, 4.5),
    (3.05, 0.12, 4.2), (3.35, 0.12, 3.8),
]):
    add_blossom(f"Sakura bloom {index+1}", center, 0.12 + (index % 3) * 0.018, pink if index % 2 else pink_light)

# Vintage capsule machine: satin gold hardware, lacquer, globe, and a side crank.
machine_root = add_empty("Machine_Root", (0.0, 0.0, 0.0), display="CUBE", size=0.55)
machine_objects = []

def machine_object(obj):
    machine_objects.append(obj)
    return obj


machine_object(add_cylinder("Base foot | brass", 1.13, 0.22, (0, 0, 0.16), porcelain, bevel=0.035))
machine_object(add_cylinder("Base dark reveal", 1.075, 0.09, (0, 0, 0.31), dark, bevel=0.02))
machine_object(add_cylinder("Lacquer body", 1.02, 1.32, (0, 0, 0.97), porcelain_light, bevel=0.055))
machine_object(add_cylinder("Lower red lacquer skirt", 1.035, 0.32, (0, 0, 0.49), porcelain, bevel=0.025))
machine_object(add_torus("Skirt gold piping", (0, 0, 0.65), 1.035, 0.018, gold_light))
machine_object(add_cylinder("Lower gold belt", 1.055, 0.095, (0, 0, 0.46), gold_light, bevel=0.018))
machine_object(add_cylinder("Upper red lacquer band", 1.026, 0.14, (0, 0, 1.54), porcelain, bevel=0.012))
machine_object(add_torus("Body upper reveal", (0, 0, 1.61), 1.03, 0.045, gold))
machine_object(add_cylinder("Globe seat", 1.09, 0.19, (0, 0, 1.69), gold, bevel=0.028))
machine_object(add_torus("Globe seat bright line", (0, 0, 1.79), 1.08, 0.025, gold_light))

globe_center_z = 1.82
globe_radius = 1.14
globe_mesh = bpy.data.meshes.new("Globe half shell mesh")
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=globe_radius)
faces = [face for face in bm.faces if face.calc_center_median().z < -0.00001]
bmesh.ops.delete(bm, geom=faces, context="FACES")
loose = [vertex for vertex in bm.verts if not vertex.link_faces]
if loose:
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
bm.to_mesh(globe_mesh)
bm.free()
globe_shell = bpy.data.objects.new("Globe_Glass | clear dome", globe_mesh)
asset_collection.objects.link(globe_shell)
globe_shell.location = (0, 0, globe_center_z)
globe_shell.scale = (1.0, 1.0, 1.15)
globe_shell.data.materials.append(glass)
smooth(globe_shell)
machine_objects.append(globe_shell)
machine_object(add_torus("Globe brass rim", (0, 0, globe_center_z), 1.14, 0.052, gold_light))
machine_object(add_torus("Globe inner pinstripe", (0, 0, 1.83), 1.09, 0.018, porcelain_light))
machine_object(add_cylinder("Crown collar", 0.17, 0.12, (0, 0, 3.21), gold, bevel=0.02))
machine_object(add_sphere("Crown finial", (0, 0, 3.34), (0.12, 0.12, 0.12), gold_light, 24, 16))

# Domed porcelain crown and layered metal rim.
machine_object(add_sphere("Ivory canopy", (0, 0, 3.00), (0.87, 0.87, 0.28), porcelain_light, 48, 24))
machine_object(add_cylinder("Canopy red lower lip", 0.91, 0.075, (0, 0, 3.00), porcelain, bevel=0.018))
machine_object(add_torus("Canopy gold lip", (0, 0, 3.03), 0.89, 0.037, gold_light))
machine_object(add_torus("Canopy fine pinstripe", (0, 0, 3.10), 0.8, 0.012, gold))
for index, center in enumerate([(0, -0.815, 3.17)]):
    machine_objects.extend(add_blossom(f"Canopy sakura {index}", center, 0.12, red))

# Front display, coin mechanism, and a recessed capsule delivery bay.
machine_object(add_box("Front panel | inset", (0, -0.985, 0.98), (0.78, 0.07, 0.31), dark, 0.06))
machine_object(add_box("Front panel | jade enamel", (0, -1.029, 0.98), (0.64, 0.035, 0.2), ink, 0.035))
machine_object(add_box("Coin bezel | brass", (0.63, -0.94, 1.27), (0.26, 0.055, 0.24), gold, 0.055))
machine_object(add_box("Coin bezel | shadow", (0.63, -0.975, 1.27), (0.18, 0.026, 0.16), dark, 0.04))
machine_object(add_box("Coin slot | slit", (0.63, -0.994, 1.27), (0.12, 0.018, 0.025), gold_light, 0.012))
machine_object(add_box("Machine emblem plaque", (0.0, -1.015, 1.35), (0.40, 0.06, 0.16), porcelain_light, 0.04))
machine_object(add_sphere("Emblem flower", (0.0, -1.055, 1.35), (0.07, 0.025, 0.07), red, 20, 12))

# Recessed output bay: dark depth, rounded brass arch, sloped guide and receiving tray.
machine_object(add_box("Dispense bay | interior liner", (0.0, -0.70, 0.49), (0.56, 0.045, 0.34), dark, 0.04))
machine_object(add_box("Dispense bay | inner shadow", (0.0, -0.735, 0.50), (0.43, 0.024, 0.22), black, 0.03))
machine_object(add_box("Dispense bay | warm guide", (0.0, -0.76, 0.40), (0.34, 0.018, 0.035), amber, 0.012))
machine_object(add_curve("Dispense bay | brass arch", [(-0.36, -1.09, 0.32), (-0.36, -1.09, 0.52), (-0.29, -1.09, 0.66), (0.0, -1.09, 0.70), (0.29, -1.09, 0.66), (0.36, -1.09, 0.52), (0.36, -1.09, 0.32)], gold_light, 0.025))
machine_object(add_box("Dispense tray | sloped guide", (0.0, -1.13, 0.34), (0.54, 0.22, 0.055), gold, 0.025, rotation=(math.radians(-8), 0, 0)))
machine_object(add_box("Dispense tray | dark liner", (0.0, -1.145, 0.373), (0.43, 0.15, 0.025), dark, 0.012, rotation=(math.radians(-8), 0, 0)))
machine_object(add_box("Dispense tray | front lip", (0.0, -1.255, 0.39), (0.54, 0.035, 0.08), gold_light, 0.022))
for side in (-1, 1):
    machine_object(add_cylinder(f"Dispense tray | hinge {side}", 0.035, 0.055, (side * 0.34, -1.12, 0.61), gold_light, vertices=24, bevel=0.008, rotation=(math.pi / 2, 0, 0)))


def cut_arch_through_front(target, name, radius=0.34, spring_z=0.53, bottom_z=0.29):
    outline = [(-radius, bottom_z), (radius, bottom_z), (radius, spring_z)]
    outline.extend((radius * math.cos(math.radians(degree)), spring_z + radius * math.sin(math.radians(degree))) for degree in range(15, 181, 15))
    front_y, inner_y = -1.48, -0.48
    vertices = [(x, front_y, z) for x, z in outline] + [(x, inner_y, z) for x, z in outline]
    count = len(outline)
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    faces.extend((index, (index + 1) % count, (index + 1) % count + count, index + count) for index in range(count))
    mesh = bpy.data.meshes.new(f"{name} cutter mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    cutter = bpy.data.objects.new(f"{name} temporary cutter", mesh)
    asset_collection.objects.link(cutter)
    for obj in list(bpy.context.selected_objects):
        obj.select_set(False)
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    for modifier in list(target.modifiers):
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    boolean = target.modifiers.new(f"{name} arched outlet", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.solver = "EXACT"
    boolean.object = cutter
    bpy.ops.object.modifier_apply(modifier=boolean.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    add_bevel(target, width=0.012, segments=3)


cut_arch_through_front(bpy.data.objects["Lacquer body"], "Ivory body")
cut_arch_through_front(bpy.data.objects["Lower red lacquer skirt"], "Red skirt")

# Articulated crank, with a parent pivot that the web animation can play.
lever_pivot = add_empty("Lever_Pivot", (-0.44, -1.08, 1.13), display="SPHERE", size=0.17)
machine_object(add_cylinder("Lever rosette | dark", 0.32, 0.13, (-0.44, -1.03, 1.13), dark, rotation=(math.pi / 2, 0, 0), bevel=0.03))
machine_object(add_cylinder("Lever rosette | gold", 0.25, 0.16, (-0.44, -1.13, 1.13), gold, rotation=(math.pi / 2, 0, 0), bevel=0.025))
machine_object(add_torus("Lever rosette | line", (-0.44, -1.225, 1.13), 0.18, 0.018, gold_light, rotation=(math.pi / 2, 0, 0)))
arm = add_cylinder("Lever_Arm", 0.055, 0.72, (-0.08, -1.23, 1.13), gold_light, vertices=32, bevel=0.015, rotation=(0, math.pi / 2, 0))
knob = add_sphere("Lever_Knob", (0.3, -1.23, 1.13), (0.14, 0.14, 0.14), gold_light, 32, 20)
machine_object(arm)
machine_object(knob)
parent_keep_world(arm, lever_pivot)
parent_keep_world(knob, lever_pivot)
parent_keep_world(lever_pivot, machine_root)

# Raised screw heads and concentric machining around the crank.
for index in range(8):
    angle = index * math.tau / 8
    machine_object(add_sphere(f"Crank bolt {index}", (-0.44 + 0.265 * math.cos(angle), -1.222, 1.13 + 0.265 * math.sin(angle)), (0.018, 0.009, 0.018), gold_light, 12, 8))
machine_object(add_torus("Crank concentric rim", (-0.44, -1.235, 1.13), 0.235, 0.012, gold_light, rotation=(math.pi / 2, 0, 0)))

# Ornamental branches and lacquer blossoms on the exposed ivory front.
def front_surface(x, radius=1.02):
    return -math.sqrt(max(0.01, radius * radius - x * x)) - 0.035

machine_object(add_torus("Ivory body | upper gold pinstripe", (0, 0, 1.30), 1.02, 0.012, gold_light))
machine_object(add_torus("Ivory body | lower gold pinstripe", (0, 0, 0.78), 1.02, 0.012, gold_light))

branch = [(0.28, 0.76), (0.46, 0.89), (0.61, 1.04), (0.76, 1.22), (0.84, 1.40)]
machine_object(add_curve("Gold sakura bough", [(x, front_surface(x), z) for x, z in branch], gold, 0.016))
for index, (x, z, size) in enumerate([(0.68, 1.18, 0.12), (0.80, 1.37, 0.10), (0.48, 0.91, 0.095)]):
    y = front_surface(x) - 0.02
    machine_objects.extend(add_blossom(f"Front red blossom {index+1}", (x, y, z), size, red if index == 0 else pink_light))
    machine_object(add_curve(f"Gold blossom stem {index}", [(x - 0.1, front_surface(x - 0.1), z - 0.1), (x, y, z)], gold, 0.008))

# Small relief flowers turn around the visible sides of the cylindrical body.
def add_wrap_blossom(name, theta, z, size, petal_material):
    radius = 1.035
    center = Vector((radius * math.cos(theta), radius * math.sin(theta), z))
    pivot = add_empty(f"{name} | mount", tuple(center))
    pivot.rotation_euler.z = theta + math.pi / 2
    machine_object(pivot)
    for petal_index in range(5):
        angle = petal_index * math.tau / 5
        local = Vector((math.cos(angle) * size * 0.56, -0.028, math.sin(angle) * size * 0.56))
        petal = add_sphere(f"{name} | petal {petal_index+1}", tuple(center + local), (size * 0.43, 0.028, size * 0.27), petal_material, 16, 12)
        petal.parent = pivot
        petal.location = local
        machine_object(petal)
    heart = add_sphere(f"{name} | gold heart", tuple(center), (size * 0.18, 0.025, size * 0.18), gold_light, 16, 10)
    heart.parent = pivot
    heart.location = (0, -0.055, 0)
    machine_object(heart)


add_wrap_blossom("Left wrap sakura", -2.38, 1.20, 0.09, pink_light)
add_wrap_blossom("Right wrap sakura", -0.72, 1.22, 0.09, pink_light)

# Restrained seigaiha arcs keep the lower lacquer skirt detailed without crowding it.
for row in range(2):
    for col in range(5):
        center_x = -0.72 + col * 0.36 + (row % 2) * 0.12
        if abs(center_x) < 0.46:
            continue
        for arc in range(2):
            r = 0.08 + arc * 0.035
            points = []
            for j in range(9):
                theta = math.pi * j / 8
                x = center_x + r * math.cos(theta)
                if abs(x) < 0.99:
                    points.append((x, front_surface(x, 1.035), 0.36 + row * 0.10 + r * math.sin(theta)))
            if len(points) >= 3:
                machine_object(add_curve(f"Gold wave {row} {col} {arc}", points, gold_light, 0.009))

# Capsule carousel in the glass globe.
capsule_orbit = add_empty("Capsule_Orbit", (0, 0, 0), display="CIRCLE", size=1.0)
capsule_colors = [porcelain, green, blue, red, violet, amber, pink, porcelain_light]
capsule_bottom_colors = [blue, porcelain_light, amber, porcelain, green, pink_light, porcelain_light, amber]
for index in range(16):
    angle = index * 2.399963
    ring = index // 5
    radius = 0.22 + ring * 0.18
    x = math.cos(angle) * radius
    y = math.sin(angle) * radius * 0.58
    z = 1.98 + (index % 4) * 0.15
    color = capsule_colors[index % len(capsule_colors)]
    top_shell = create_hemisphere(f"Inner capsule {index+1:02d} | top", color, upper=True, radius=0.18, segments=24, rings=16)
    bottom_shell = create_hemisphere(f"Inner capsule {index+1:02d} | bottom", capsule_bottom_colors[index % len(capsule_bottom_colors)], upper=False, radius=0.18, segments=24, rings=16)
    top_shell.location = (x, y, z)
    bottom_shell.location = (x, y, z)
    band = add_torus(f"Inner capsule band {index+1:02d}", (x, y, z), 0.177, 0.012, gold_light, major_segments=32)
    parent_keep_world(top_shell, capsule_orbit)
    parent_keep_world(bottom_shell, capsule_orbit)
    parent_keep_world(band, capsule_orbit)
machine_objects.append(capsule_orbit)

for obj in machine_objects:
    if obj != lever_pivot and obj.parent is None:
        parent_keep_world(obj, machine_root)
parent_keep_world(capsule_orbit, machine_root)

# Separate capsule that moves from the machine outlet into the reveal position.
capsule_start = Vector((0, 0, 2.04))
drop_root = add_empty("DropCapsule_Root", capsule_start, display="CUBE", size=0.4)
drop_root["role"] = "Animated capsule root; exported as GLB node"
top_pivot = add_empty("Capsule_Top_Pivot", capsule_start, display="CIRCLE", size=0.28)
bottom_pivot = add_empty("Capsule_Bottom_Pivot", capsule_start, display="CIRCLE", size=0.28)
parent_keep_world(top_pivot, drop_root)
parent_keep_world(bottom_pivot, drop_root)
cap_red = make_mat("Capsule shell | cinnabar", (0.65, 0.07, 0.045), 0.16, 0.18)
cap_cream = make_mat("Capsule shell | porcelain", (0.94, 0.83, 0.61), 0.18, 0.11)
top_half = create_hemisphere("Capsule_Top_Shell", cap_red, upper=True, radius=0.4)
bottom_half = create_hemisphere("Capsule_Bottom_Shell", cap_cream, upper=False, radius=0.4)
top_half.location = capsule_start + Vector((0, 0, 0.08))
bottom_half.location = capsule_start + Vector((0, 0, -0.08))
parent_keep_world(top_half, top_pivot)
parent_keep_world(bottom_half, bottom_pivot)
capsule_seam = add_torus("Capsule_Gold_Seam", capsule_start, 0.39, 0.026, gold_light, major_segments=48)
parent_keep_world(capsule_seam, top_pivot)
capsule_highlight = add_sphere("Capsule highlight", capsule_start + Vector((-0.12, -0.35, 0.12)), (0.045, 0.025, 0.105), white_highlight, 20, 12)
parent_keep_world(capsule_highlight, drop_root)

# Five collectible models sharing one animated holder. The web enables one per pull.
reward_holder = add_empty("Reward_Holder", capsule_start, display="CUBE", size=0.24)
parent_keep_world(reward_holder, drop_root)


def reward_group(name, base_offset):
    group = add_empty(name, capsule_start + Vector(base_offset), display="SPHERE", size=0.18)
    parent_keep_world(group, reward_holder)
    return group


def item_mesh(group, obj):
    parent_keep_world(obj, group)
    return obj


# N: Moonlight fox charm.
fox = reward_group("Reward_N_Fox", (0, -0.02, 0.04))
item_mesh(fox, add_sphere("Fox body", capsule_start + Vector((0, 0.02, 0.02)), (0.22, 0.19, 0.24), white, 32, 20))
item_mesh(fox, add_sphere("Fox head", capsule_start + Vector((0, -0.03, 0.27)), (0.22, 0.18, 0.21), white_highlight, 32, 20))
item_mesh(fox, add_sphere("Fox left ear", capsule_start + Vector((-0.13, -0.02, 0.45)), (0.07, 0.07, 0.15), white, 24, 16))
item_mesh(fox, add_sphere("Fox right ear", capsule_start + Vector((0.13, -0.02, 0.45)), (0.07, 0.07, 0.15), white, 24, 16))
item_mesh(fox, add_sphere("Fox muzzle", capsule_start + Vector((0, -0.19, 0.23)), (0.12, 0.06, 0.08), white_highlight, 20, 12))
item_mesh(fox, add_sphere("Fox nose", capsule_start + Vector((0, -0.245, 0.27)), (0.035, 0.026, 0.026), black, 16, 10))
item_mesh(fox, add_sphere("Fox eye L", capsule_start + Vector((-0.09, -0.184, 0.31)), (0.027, 0.022, 0.034), black, 16, 10))
item_mesh(fox, add_sphere("Fox eye R", capsule_start + Vector((0.09, -0.184, 0.31)), (0.027, 0.022, 0.034), black, 16, 10))
item_mesh(fox, add_sphere("Fox red forehead mark", capsule_start + Vector((0, -0.197, 0.405)), (0.027, 0.02, 0.08), red, 16, 10))
item_mesh(fox, add_torus("Fox bell collar", capsule_start + Vector((0, -0.08, 0.1)), 0.135, 0.024, gold_light, rotation=(math.pi / 2, 0, 0), major_segments=32))

# Fine sculptural details on the fox: tail, paws, ears and bell.
for side in (-1, 1):
    item_mesh(fox, add_sphere(f"Fox ear inlay {side}", capsule_start + Vector((side * 0.13, -0.085, 0.45)), (0.032, 0.014, 0.085), red, 16, 12))
    item_mesh(fox, add_sphere(f"Fox front paw {side}", capsule_start + Vector((side * 0.105, -0.15, -0.095)), (0.07, 0.08, 0.065), white_highlight, 20, 12))
item_mesh(fox, add_sphere("Fox curled tail", capsule_start + Vector((0.21, 0.08, -0.01)), (0.19, 0.12, 0.12), white, 24, 16))
item_mesh(fox, add_sphere("Fox tail tip", capsule_start + Vector((0.32, 0.04, 0.04)), (0.10, 0.09, 0.09), white_highlight, 20, 12))
item_mesh(fox, add_sphere("Fox golden bell", capsule_start + Vector((0, -0.18, 0.07)), (0.055, 0.043, 0.055), gold_light, 20, 12))

# R: miniature sakura lantern.
lantern = reward_group("Reward_R_Lantern", (0, 0, 0.02))
item_mesh(lantern, add_cylinder("Lantern base", 0.17, 0.07, capsule_start + Vector((0, 0, -0.11)), gold, bevel=0.02, vertices=32))
item_mesh(lantern, add_cylinder("Lantern warm globe", 0.13, 0.28, capsule_start + Vector((0, 0, 0.06)), amber, bevel=0.06, vertices=32))
for z in (-0.06, 0.17):
    item_mesh(lantern, add_torus("Lantern rim", capsule_start + Vector((0, 0, z)), 0.14, 0.018, gold_light, major_segments=32))
item_mesh(lantern, add_torus("Lantern handle", capsule_start + Vector((0, 0, 0.29)), 0.09, 0.014, gold_light, major_segments=32))

# SR: faceted amethyst comet.
crystal = reward_group("Reward_SR_Crystal", (0, 0, 0.02))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.28, location=capsule_start + Vector((0, 0, 0.11)))
crystal_body = link_to_asset(bpy.context.object)
crystal_body.name = "Amethyst star"
crystal_body.scale = (0.82, 0.74, 1.3)
crystal_body.data.materials.append(violet)
item_mesh(crystal, crystal_body)
item_mesh(crystal, add_cylinder("Crystal plinth", 0.19, 0.08, capsule_start + Vector((0, 0, -0.17)), gold, bevel=0.02, vertices=32))
item_mesh(crystal, add_torus("Crystal halo", capsule_start + Vector((0, 0, 0.17)), 0.35, 0.012, gold_light, rotation=(0.34, 0.2, 0), major_segments=40))

# SSR: crane spirit, represented as a porcelain bird figurine.
crane = reward_group("Reward_SSR_Crane", (0, 0, 0.02))
item_mesh(crane, add_sphere("Crane body", capsule_start + Vector((0, 0.015, 0.02)), (0.23, 0.13, 0.15), white_highlight, 28, 16))
item_mesh(crane, add_sphere("Crane wing", capsule_start + Vector((0.02, -0.07, 0.09)), (0.18, 0.08, 0.09), porcelain_light, 24, 16))
item_mesh(crane, add_curve("Crane neck", [tuple(capsule_start + Vector((0.15, 0, 0.08))), tuple(capsule_start + Vector((0.2, 0, 0.21))), tuple(capsule_start + Vector((0.16, 0, 0.36)))], white_highlight, 0.055))
item_mesh(crane, add_sphere("Crane head", capsule_start + Vector((0.15, -0.005, 0.37)), (0.095, 0.085, 0.08), white_highlight, 20, 12))
item_mesh(crane, add_curve("Crane vermilion crown", [tuple(capsule_start + Vector((0.12, -0.01, 0.43))), tuple(capsule_start + Vector((0.16, -0.015, 0.48))), tuple(capsule_start + Vector((0.2, -0.01, 0.44)))], red, 0.018))
item_mesh(crane, add_sphere("Crane eye", capsule_start + Vector((0.2, -0.082, 0.38)), (0.019, 0.014, 0.019), black, 16, 10))
item_mesh(crane, add_cylinder("Crane pedestal", 0.22, 0.07, capsule_start + Vector((0, 0, -0.14)), gold, bevel=0.015, vertices=32))

# UR: gold-trimmed moon guardian fox.
guardian = reward_group("Reward_UR_MoonGuardian", (0, 0, 0.04))
item_mesh(guardian, add_sphere("Guardian body", capsule_start + Vector((0, 0.015, 0.04)), (0.25, 0.2, 0.25), white_highlight, 32, 20))
item_mesh(guardian, add_sphere("Guardian head", capsule_start + Vector((0, -0.025, 0.31)), (0.23, 0.18, 0.22), white, 32, 20))
item_mesh(guardian, add_sphere("Guardian ear L", capsule_start + Vector((-0.14, -0.03, 0.5)), (0.075, 0.07, 0.16), white_highlight, 24, 16))
item_mesh(guardian, add_sphere("Guardian ear R", capsule_start + Vector((0.14, -0.03, 0.5)), (0.075, 0.07, 0.16), white_highlight, 24, 16))
item_mesh(guardian, add_torus("Guardian halo", capsule_start + Vector((0, 0.02, 0.58)), 0.29, 0.025, gold_light, rotation=(0.65, 0.0, 0.1), major_segments=40))
for index in range(3):
    item_mesh(guardian, add_sphere(f"Guardian forehead mark {index+1}", capsule_start + Vector(((index - 1) * 0.055, -0.19, 0.38 + (1 - abs(index - 1)) * 0.035)), (0.025, 0.018, 0.055), red, 16, 10))
item_mesh(guardian, add_torus("Guardian bell collar", capsule_start + Vector((0, -0.08, 0.11)), 0.145, 0.026, gold_light, rotation=(math.pi / 2, 0, 0), major_segments=32))

# Eyes, muzzle, ears, tails and collar make the guardian readable from the front.
for side in (-1, 1):
    item_mesh(guardian, add_sphere(f"Guardian eye {side}", capsule_start + Vector((side * 0.09, -0.195, 0.34)), (0.026, 0.018, 0.032), black, 16, 10))
    item_mesh(guardian, add_sphere(f"Guardian ear inlay {side}", capsule_start + Vector((side * 0.14, -0.095, 0.50)), (0.035, 0.014, 0.085), red, 16, 12))
    item_mesh(guardian, add_sphere(f"Guardian paw {side}", capsule_start + Vector((side * 0.12, -0.15, -0.10)), (0.075, 0.085, 0.065), white, 20, 12))
    item_mesh(guardian, add_sphere(f"Guardian tail {side}", capsule_start + Vector((side * 0.26, 0.09, 0.02)), (0.16, 0.11, 0.12), white, 24, 16))
item_mesh(guardian, add_sphere("Guardian muzzle", capsule_start + Vector((0, -0.21, 0.26)), (0.12, 0.055, 0.07), white_highlight, 20, 12))
item_mesh(guardian, add_sphere("Guardian nose", capsule_start + Vector((0, -0.26, 0.28)), (0.03, 0.02, 0.025), black, 16, 10))
item_mesh(guardian, add_sphere("Guardian bell", capsule_start + Vector((0, -0.19, 0.1)), (0.06, 0.045, 0.06), gold_light, 20, 12))
# Additional rings and markings on the lantern and crystal.
for z in (-0.01, 0.06, 0.12):
    item_mesh(lantern, add_torus("Lantern fine rib", capsule_start + Vector((0, 0, z)), 0.128, 0.007, gold_light, major_segments=24))
item_mesh(crystal, add_torus("Crystal pedestal rim", capsule_start + Vector((0, 0, -0.12)), 0.18, 0.012, gold_light, major_segments=32))

# Parent drop assembly. Child hierarchy and names remain stable for Three.js.
parent_keep_world(reward_holder, drop_root)
for obj in [top_pivot, bottom_pivot, capsule_highlight]:
    if obj.parent != drop_root:
        parent_keep_world(obj, drop_root)

# Make top/bottom shell pivots local to the moving capsule root.
top_pivot.location = (0, 0, 0)
bottom_pivot.location = (0, 0, 0)
top_half.location = (0, 0, 0)
bottom_half.location = (0, 0, 0)
capsule_seam.location = (0, 0, 0)
capsule_highlight.location = (-0.12, -0.35, 0.12)

drop_root.scale = (0.5, 0.5, 0.5)

# Five-second animated pull, including lever crank, carousel, capsule travel, shell opening, and reward rise.
set_keys(lever_pivot, "Gacha Pull", rotation_keys=[(1, (0, 0, 0)), (12, (0, -0.05, 0)), (28, (0, -2.8, 0)), (42, (0, -6.283185, 0)), (120, (0, -6.283185, 0))])
set_keys(capsule_orbit, "Gacha Pull", rotation_keys=[(1, (0, 0, 0)), (18, (0, 0, 0.35)), (39, (0, 0, 5.9)), (47, (0, 0, 6.28)), (120, (0, 0, 6.28))])
set_keys(drop_root, "Gacha Pull", location_keys=[
    (1, tuple(capsule_start)), (18, tuple(capsule_start + Vector((0, 0, -0.08)))),
    (35, (0, -0.05, 1.55)), (47, (0, -0.82, 0.68)),
    (60, (0, -1.48, 0.86)), (73, (0, -1.9, 0.95)),
    (84, (0, -1.9, 0.95)), (120, (0, -1.9, 0.95)),
])
set_keys(top_pivot, "Gacha Pull", location_keys=[(1, (0, 0, 0)), (95, (0, 0, 0)), (99, (0, 0, 0.12)), (104, (0.34, -0.32, 0.95)), (109, (0.58, -0.55, 1.35)), (114, (0.72, -0.68, 1.52)), (120, (0.72, -0.68, 1.52))], rotation_keys=[(1, (0, 0, 0)), (95, (0, 0, 0)), (99, (0.06, 0, 0.02)), (104, (0.96, 0, 0.08)), (109, (1.3, 0, 0.12)), (114, (1.2, 0, 0.1)), (120, (1.2, 0, 0.1))])
set_keys(reward_holder, "Gacha Pull", location_keys=[(1, (0, 0, 0)), (97, (0, 0, 0)), (104, (0, 0, 0.22)), (112, (0, 0, 0.92)), (120, (0, 0, 1.05))], scale_keys=[(1, (0, 0, 0)), (97, (0, 0, 0)), (103, (0.34, 0.34, 0.34)), (109, (1.6, 1.6, 1.6)), (114, (2.8, 2.8, 2.8)), (120, (2.8, 2.8, 2.8))])

# Create a small, polished environment around the machine.
for side in (-1, 1):
    lantern_x = side * 3.15
    add_cylinder(f"Lantern {side} hanger", 0.035, 0.66, (lantern_x, 0.05, 2.42), gold, vertices=20, bevel=0.01)
    add_cylinder(f"Lantern {side} top cap", 0.25, 0.07, (lantern_x, 0.05, 2.08), gold, vertices=32, bevel=0.025)
    add_sphere(f"Lantern {side} glow", (lantern_x, 0.05, 1.79), (0.24, 0.3, 0.42), amber, 24, 16)
    add_cylinder(f"Lantern {side} base cap", 0.23, 0.075, (lantern_x, 0.05, 1.49), gold, vertices=32, bevel=0.02)
    for z in (1.6, 1.82, 2.0):
        add_torus(f"Lantern {side} wire", (lantern_x, -0.005, z), 0.22, 0.01, gold_light, rotation=(math.pi / 2, 0, 0), major_segments=32)

# Camera and lighting are stored in Blender but excluded from the exported GLB.
activate_collection(rig_collection)
bpy.ops.object.camera_add(location=(0.0, -10.8, 4.0))
camera = bpy.context.object
camera.name = "Preview Camera"
for collection in list(camera.users_collection):
    if collection != rig_collection:
        collection.objects.unlink(camera)
target = Vector((0.0, -0.1, 1.72))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 52
asset_scene.camera = camera

def area_light(name, location, color, power, size, target_point=(0, 0, 1.6)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    rig_collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target_point) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


area_light("Key | warm silk", (-4.2, -5.8, 6.8), (1.0, 0.72, 0.47), 980, 4.5)
area_light("Fill | jade bounce", (4.2, -3.8, 4.0), (0.34, 0.74, 0.63), 760, 4.0)
area_light("Rim | moonlight", (0.8, 2.6, 6.5), (0.55, 0.76, 1.0), 1250, 3.0)
area_light("Front | softbox", (0.0, -5.2, 2.5), (1.0, 0.88, 0.71), 380, 3.0)

world = bpy.data.worlds.new("Capsule Club Midnight") if not bpy.data.worlds else bpy.data.worlds[0]
asset_scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.008, 0.025, 0.029, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35

asset_scene.render.engine = "BLENDER_EEVEE"
asset_scene.render.resolution_x = 1600
asset_scene.render.resolution_y = 1000
asset_scene.render.resolution_percentage = 72
asset_scene.render.image_settings.file_format = "PNG"
asset_scene.render.image_settings.color_mode = "RGBA"
asset_scene.render.film_transparent = False
asset_scene.render.filepath = str(PREVIEW_OUT)
asset_scene.view_settings.view_transform = "AgX"
asset_scene.render.fps = 24
asset_scene.frame_start = 1
asset_scene.frame_end = 120
asset_scene.frame_set(1)

# Show only the Ultra prize in the render review frame. GLB export restores every variant.
reward_groups = [fox, lantern, crystal, crane, guardian]
for group in reward_groups:
    for obj in [group, *group.children_recursive]:
        obj.hide_render = group != guardian

# Save editable Blender source, render a review image, then export only the web asset collection.
for obj in bpy.context.selected_objects:
    obj.select_set(False)
web_asset_objects = [machine_root, *machine_root.children_recursive, drop_root, *drop_root.children_recursive]
for obj in dict.fromkeys(web_asset_objects):
    obj.select_set(True)
    view_layer.objects.active = obj
bpy.ops.render.render(write_still=True, scene=asset_scene.name)
for group in reward_groups:
    for obj in [group, *group.children_recursive]:
        obj.hide_render = False
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
bpy.ops.export_scene.gltf(
    filepath=str(GLB_OUT),
    export_format="GLB",
    use_selection=True,
    export_animations=True,
    export_animation_mode="NLA_TRACKS",
    export_nla_strips=True,
    export_nla_strips_merged_animation_name="Gacha Pull",
    export_frame_range=True,
    export_force_sampling=True,
    export_optimize_animation_size=True,
    export_materials="EXPORT",
    export_apply=True,
    export_yup=True,
    export_cameras=False,
    export_lights=False,
    export_image_format="AUTO",
)

result = {
    "scene": asset_scene.name,
    "source_blend": str(BLEND_OUT),
    "glb": str(GLB_OUT),
    "preview": str(PREVIEW_OUT),
    "objects": len(asset_collection.all_objects),
    "animations": [track.name for obj in asset_collection.all_objects if obj.animation_data for track in obj.animation_data.nla_tracks],
}
