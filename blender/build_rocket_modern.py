"""Rebuild '01 Rocket Modern' (Rocket Vehicle | Removable) in Gacha-Concepts.blend
to closely match the stylized 3D rocket + chibi astronaut + flame reference.

Run inside Blender (with Gacha-Concepts.blend open) via MCP execute_blender_code.
"""

import bpy
import bmesh
import math
from mathutils import Vector, Matrix, Euler


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_or_create_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        if parent is not None:
            parent.children.link(col)
        else:
            bpy.context.scene.collection.children.link(col)
    return col


def clear_collection_objects(col):
    for obj in list(col.objects):
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if data and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Curve):
                bpy.data.curves.remove(data)


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def make_material(
    name,
    base_color,
    roughness=0.35,
    metallic=0.0,
    coat_weight=0.0,
    coat_roughness=0.1,
    emission_color=None,
    emission_strength=0.0,
    alpha=1.0,
    subsurface_weight=0.0,
):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*base_color, alpha)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for n in list(nt.nodes):
        if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
            nt.nodes.remove(n)

    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat_weight
        bsdf.inputs["Coat Roughness"].default_value = coat_roughness
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface_weight
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if "Emission Color" in bsdf.inputs:
        if emission_color is not None and emission_strength > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        else:
            bsdf.inputs["Emission Color"].default_value = (0.0, 0.0, 0.0, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 0.0

    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND" if alpha < 0.999 else "OPAQUE"
    return mat


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for poly in obj.data.polygons:
            poly.use_smooth = True


def add_subsurf(obj, levels=1, render_levels=1):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = render_levels
    return mod


def apply_modifiers(obj):
    if obj.type != "MESH" or not obj.modifiers:
        return
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    new_mesh = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=True, depsgraph=depsgraph)
    old_mesh = obj.data
    obj.modifiers.clear()
    obj.data = new_mesh
    if old_mesh and old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)


def make_mesh_object(name, bm, col, mat=None, world_matrix=None):
    mesh = bpy.data.meshes.new(name + " Mesh")
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_only(obj, col)
    if world_matrix is not None:
        obj.matrix_world = world_matrix
    if mat is not None:
        obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_lathe_x(name, profile_xr, col, mat, segments=64, world_matrix=None, cap_start=True, cap_end=True):
    """Build a surface of revolution around the local X axis from (x, r) points."""
    bm = bmesh.new()
    rings = []
    for x, r in profile_xr:
        if r <= 1e-5:
            v = bm.verts.new((x, 0.0, 0.0))
            rings.append([v])
        else:
            ring = []
            for s in range(segments):
                ang = (2.0 * math.pi * s) / segments
                ring.append(bm.verts.new((x, r * math.cos(ang), r * math.sin(ang))))
            rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r0) == 1 and len(r1) > 1:
            v_tip = r0[0]
            for s in range(segments):
                bm.faces.new((v_tip, r1[s], r1[(s + 1) % segments]))
        elif len(r0) > 1 and len(r1) == 1:
            v_tip = r1[0]
            for s in range(segments):
                bm.faces.new((r0[s], v_tip, r0[(s + 1) % segments]))
        elif len(r0) > 1 and len(r1) > 1:
            for s in range(segments):
                sn = (s + 1) % segments
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if cap_start and len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end and len(rings[-1]) > 1:
        bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return make_mesh_object(name, bm, col, mat, world_matrix)


def build_tube(name, points_radii, col, mat, segments=20, world_matrix=None, cap_ends=True):
    """Build a smooth swept tube along 3D points with per-point radius (x, y, z, r)."""
    bm = bmesh.new()
    pts = [Vector(p[:3]) for p in points_radii]
    rads = [p[3] for p in points_radii]

    rings = []
    prev_n = None
    for i, p in enumerate(pts):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()

        if prev_n is None:
            ref = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))
            n = tangent.cross(ref).normalized()
        else:
            n = prev_n - tangent * prev_n.dot(tangent)
            if n.length < 1e-6:
                ref = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))
                n = tangent.cross(ref).normalized()
            else:
                n.normalize()
        prev_n = n
        b = tangent.cross(n).normalized()

        r = rads[i]
        ring = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            offset = (n * math.cos(ang) + b * math.sin(ang)) * r
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segments):
            sn = (s + 1) % segments
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    if cap_ends:
        for end_idx, direction in ((0, -1), (-1, 1)):
            ring = rings[end_idx]
            p = pts[end_idx]
            t = (pts[1] - pts[0]).normalized() if end_idx == 0 else (pts[-1] - pts[-2]).normalized()
            center = p + t * direction * (rads[end_idx] * 0.55)
            v_c = bm.verts.new(center)
            mid_ring = [
                bm.verts.new(v.co.lerp(p, 0.35) + t * direction * (rads[end_idx] * 0.38))
                for v in ring
            ]
            for s in range(segments):
                sn = (s + 1) % segments
                if end_idx == 0:
                    bm.faces.new((ring[sn], ring[s], mid_ring[s], mid_ring[sn]))
                    bm.faces.new((mid_ring[sn], mid_ring[s], v_c))
                else:
                    bm.faces.new((ring[s], ring[sn], mid_ring[sn], mid_ring[s]))
                    bm.faces.new((mid_ring[s], mid_ring[sn], v_c))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return make_mesh_object(name, bm, col, mat, world_matrix)


def sample_bezier(p0, p1, p2, p3, steps=16):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        p = (mt**3) * p0 + 3 * (mt**2) * t * p1 + 3 * mt * (t**2) * p2 + (t**3) * p3
        pts.append(p)
    return pts


def add_uv_sphere(name, radius, loc, scale, col, mat, segs=32, rings=20, rot_euler=(0, 0, 0), world_matrix=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    bm.normal_update()
    mat_local = Matrix.Translation(loc) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1.0))
    final_m = (world_matrix @ mat_local) if world_matrix is not None else mat_local
    return make_mesh_object(name, bm, col, mat, final_m)


def add_rounded_box(name, size_xyz, bevel_radius, loc, rot_euler, col, mat, segs=3, world_matrix=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size_xyz[0]
        v.co.y *= size_xyz[1]
        v.co.z *= size_xyz[2]
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_radius, segments=segs, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mat_local = Matrix.Translation(loc) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    final_m = (world_matrix @ mat_local) if world_matrix is not None else mat_local
    return make_mesh_object(name, bm, col, mat, final_m)


def build_launch_base(col_base, bake_modifiers=True):
    """Build a detailed, grounded sci-fi aerospace launch pad beneath the rocket."""
    clear_collection_objects(col_base)

    # Launch pad materials (clean aerospace graphite, titanium steel, dark rubber, subtle status glow)
    mat_pad_graphite = make_material(
        "Base | aerospace graphite",
        base_color=(0.055, 0.068, 0.095),
        roughness=0.38,
        metallic=0.68,
    )
    mat_pad_steel = make_material(
        "Base | brushed titanium",
        base_color=(0.42, 0.47, 0.54),
        roughness=0.26,
        metallic=0.84,
    )
    mat_pad_chrome = make_material(
        "Base | hydraulic chrome",
        base_color=(0.76, 0.81, 0.87),
        roughness=0.14,
        metallic=0.94,
    )
    mat_pad_rubber = make_material(
        "Base | dark cradle rubber",
        base_color=(0.03, 0.035, 0.045),
        roughness=0.65,
        metallic=0.05,
    )
    mat_pad_accent = make_material(
        "Base | amber hazard metal",
        base_color=(0.86, 0.44, 0.07),
        roughness=0.30,
        metallic=0.62,
    )
    mat_pad_cyan_glow = make_material(
        "Base | cyan pad glow",
        base_color=(0.14, 0.78, 1.0),
        roughness=0.20,
        metallic=0.1,
        emission_color=(0.12, 0.76, 1.0),
        emission_strength=1.6,
    )
    mat_pad_amber_glow = make_material(
        "Base | amber beacon glow",
        base_color=(1.0, 0.62, 0.12),
        roughness=0.20,
        metallic=0.1,
        emission_color=(1.0, 0.58, 0.10),
        emission_strength=2.2,
    )

    pad_center = Vector((0.08, 0.0, 0.0))
    M_pad = Matrix.Translation(pad_center)

    # 1. Multi-tiered grounded circular launch deck (z = 0.0 .. 0.24)
    bm_plinth = bmesh.new()
    # Lathe around Z for clean stepped aerospace deck
    def lathe_z(name, zr_pts, mat, segs=48, loc=(0, 0, 0)):
        bm = bmesh.new()
        rings = []
        for z, r in zr_pts:
            if r <= 1e-5:
                rings.append([bm.verts.new((0.0, 0.0, z))])
            else:
                rings.append([
                    bm.verts.new((r * math.cos(2 * math.pi * s / segs), r * math.sin(2 * math.pi * s / segs), z))
                    for s in range(segs)
                ])
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            if len(r0) == 1 and len(r1) > 1:
                for s in range(segs):
                    bm.faces.new((r0[0], r1[(s + 1) % segs], r1[s]))
            elif len(r0) > 1 and len(r1) == 1:
                for s in range(segs):
                    bm.faces.new((r0[s], r0[(s + 1) % segs], r1[0]))
            elif len(r0) > 1 and len(r1) > 1:
                for s in range(segs):
                    sn = (s + 1) % segs
                    bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return make_mesh_object(name, bm, col_base, mat, M_pad @ Matrix.Translation(loc))

    bm_plinth.free()

    lathe_z(
        "Base | lower deck plinth",
        [
            (0.0, 0.0),
            (0.0, 1.24),
            (0.03, 1.26),
            (0.11, 1.20),
            (0.14, 1.12),
            (0.14, 0.0),
        ],
        mat_pad_graphite,
        segs=48,
    )

    lathe_z(
        "Base | titanium collar rim",
        [
            (0.135, 0.84),
            (0.135, 1.12),
            (0.16, 1.13),
            (0.22, 1.03),
            (0.23, 0.86),
            (0.19, 0.84),
            (0.135, 0.84),
        ],
        mat_pad_steel,
        segs=48,
    )

    lathe_z(
        "Base | blast deck center",
        [
            (0.135, 0.0),
            (0.135, 0.86),
            (0.215, 0.85),
            (0.225, 0.81),
            (0.225, 0.0),
        ],
        mat_pad_graphite,
        segs=48,
    )

    # Recessed cyan launch status ring on deck
    bm_sring = bmesh.new()
    n_sr, n_st = 64, 10
    sr_rings = []
    for s in range(n_sr):
        a = 2.0 * math.pi * s / n_sr
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for ti in range(n_st):
            ta = 2.0 * math.pi * ti / n_st
            rr = 0.835 + 0.015 * math.cos(ta)
            zz = 0.224 + 0.010 * math.sin(ta)
            ring.append(bm_sring.verts.new((rr * ca, rr * sa, zz)))
        sr_rings.append(ring)
    for s in range(n_sr):
        sn = (s + 1) % n_sr
        for ti in range(n_st):
            tn = (ti + 1) % n_st
            bm_sring.faces.new((sr_rings[s][ti], sr_rings[s][tn], sr_rings[sn][tn], sr_rings[sn][ti]))
    bmesh.ops.recalc_face_normals(bm_sring, faces=bm_sring.faces)
    make_mesh_object("Base | deck status ring", bm_sring, col_base, mat_pad_cyan_glow, M_pad)

    # 12 perimeter anchor bolts on titanium rim
    bm_bolts = bmesh.new()
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        bm_b = bmesh.new()
        bmesh.ops.create_cone(bm_b, cap_ends=True, cap_tris=False, segments=6, radius1=0.032, radius2=0.028, depth=0.030)
        for v in bm_b.verts:
            v.co += Vector((1.05 * math.cos(ang), 1.05 * math.sin(ang), 0.195))
        mt = bpy.data.meshes.new("_tmp_bolt")
        bm_b.to_mesh(mt)
        bm_b.free()
        bm_bolts.from_mesh(mt)
        bpy.data.meshes.remove(mt)
    bmesh.ops.recalc_face_normals(bm_bolts, faces=bm_bolts.faces)
    make_mesh_object("Base | deck anchor bolts", bm_bolts, col_base, mat_pad_chrome, M_pad)

    # 4 perimeter deck floodlight pods
    for i in range(4):
        ang = math.radians(45.0 + i * 90.0)
        pod_loc = Vector((1.03 * math.cos(ang), 1.03 * math.sin(ang), 0.21))
        M_pod = M_pad @ Matrix.Translation(pod_loc) @ Matrix.Rotation(ang + math.pi, 4, "Z")
        add_rounded_box(
            f"Base | deck light housing {i + 1}",
            size_xyz=(0.12, 0.14, 0.08),
            bevel_radius=0.015,
            loc=(0, 0, 0),
            rot_euler=(0, math.radians(-18.0), 0),
            col=col_base,
            mat=mat_pad_steel,
            segs=2,
            world_matrix=M_pod,
        )
        add_rounded_box(
            f"Base | deck light lens {i + 1}",
            size_xyz=(0.02, 0.09, 0.04),
            bevel_radius=0.005,
            loc=(0.055, 0, 0.018),
            rot_euler=(0, math.radians(-18.0), 0),
            col=col_base,
            mat=mat_pad_cyan_glow,
            segs=2,
            world_matrix=M_pod,
        )

    # 2. Central Flame Deflector Trench / Blast Pit (low, wide heat-shielded ramp)
    bm_def = bmesh.new()
    n_rx, n_ry = 14, 12
    ramp_top, ramp_bot = [], []
    for ix in range(n_rx):
        u = ix / (n_rx - 1)  # 0 = rear (-0.76), 1 = front (+0.28)
        x = -0.76 + 1.04 * u
        z_top = 0.22 + 0.30 * (u ** 1.55)
        half_w = 0.36 - 0.08 * u
        row_t, row_b = [], []
        for iy in range(n_ry):
            vy = -1.0 + 2.0 * (iy / (n_ry - 1))
            y = vy * half_w
            z_scoop = z_top + 0.04 * (vy * vy)
            row_t.append(bm_def.verts.new((x, y, z_scoop)))
            row_b.append(bm_def.verts.new((x, y, 0.21)))
        ramp_top.append(row_t)
        ramp_bot.append(row_b)

    for ix in range(n_rx - 1):
        for iy in range(n_ry - 1):
            bm_def.faces.new((ramp_top[ix][iy], ramp_top[ix + 1][iy], ramp_top[ix + 1][iy + 1], ramp_top[ix][iy + 1]))
            bm_def.faces.new((ramp_bot[ix][iy], ramp_bot[ix][iy + 1], ramp_bot[ix + 1][iy + 1], ramp_bot[ix + 1][iy]))
    for ix in range(n_rx - 1):
        bm_def.faces.new((ramp_top[ix][0], ramp_bot[ix][0], ramp_bot[ix + 1][0], ramp_top[ix + 1][0]))
        bm_def.faces.new((ramp_top[ix][-1], ramp_top[ix + 1][-1], ramp_bot[ix + 1][-1], ramp_bot[ix][-1]))
    for iy in range(n_ry - 1):
        bm_def.faces.new((ramp_top[0][iy], ramp_top[0][iy + 1], ramp_bot[0][iy + 1], ramp_bot[0][iy]))
        bm_def.faces.new((ramp_top[-1][iy], ramp_bot[-1][iy], ramp_bot[-1][iy + 1], ramp_top[-1][iy + 1]))
    bmesh.ops.recalc_face_normals(bm_def, faces=bm_def.faces)
    def_obj = make_mesh_object("Base | flame deflector", bm_def, col_base, mat_pad_graphite, M_pad)
    add_subsurf(def_obj, 1, 1)

    for side_s, lbl in ((-1, "R"), (1, "L")):
        add_rounded_box(
            f"Base | deflector cheek {lbl}",
            size_xyz=(0.86, 0.075, 0.30),
            bevel_radius=0.016,
            loc=(-0.22, side_s * 0.36, 0.34),
            rot_euler=(0, math.radians(-12.0), 0),
            col=col_base,
            mat=mat_pad_steel,
            segs=2,
            world_matrix=M_pad,
        )

    # Central elevated launch cradle bulkhead (grounds the support arms cleanly instead of thin stilts)
    add_rounded_box(
        "Base | cradle bulkhead",
        size_xyz=(0.48, 0.94, 0.44),
        bevel_radius=0.055,
        loc=(0.24, 0.0, 0.44),
        rot_euler=(0, 0, 0),
        col=col_base,
        mat=mat_pad_graphite,
        segs=3,
        world_matrix=M_pad,
    )
    add_rounded_box(
        "Base | cradle bulkhead cap",
        size_xyz=(0.38, 0.86, 0.08),
        bevel_radius=0.02,
        loc=(0.24, 0.0, 0.67),
        rot_euler=(0, 0, 0),
        col=col_base,
        mat=mat_pad_steel,
        segs=2,
        world_matrix=M_pad,
    )

    # 3. Articulated Hydraulic Cradle Support Arms (hugging rocket lower flanks with zero gap)
    rocket_pivot_ref = Vector((0.18, 0.0, 2.38))
    rocket_pitch_ref = math.radians(-20.0)
    M_rocket_ref = Matrix.Translation(rocket_pivot_ref) @ Matrix.Rotation(rocket_pitch_ref, 4, "Y")

    for side_s, lbl in ((-1, "R"), (1, "L")):
        # Exact contact point on sleek rocket's lower flank in pad-local coords (r ~ 0.56 at x=0.18)
        contact_w = M_rocket_ref @ Vector((0.18, side_s * 0.34, -0.44))
        cradle_loc = contact_w - pad_center
        ped_loc = Vector((0.24, side_s * 0.42, 0.72))

        add_rounded_box(
            f"Base | arm pedestal {lbl}",
            size_xyz=(0.24, 0.16, 0.12),
            bevel_radius=0.02,
            loc=ped_loc,
            rot_euler=(0, 0, 0),
            col=col_base,
            mat=mat_pad_steel,
            segs=2,
            world_matrix=M_pad,
        )

        # Twin chunky A-frame struts from bulkhead pedestal up to cradle pad
        for off_x in (-0.065, 0.065):
            p0 = ped_loc + Vector((off_x, side_s * 0.04, 0.02))
            p1 = cradle_loc + Vector((off_x * 0.65, side_s * 0.03, -0.05))
            build_tube(
                f"Base | support strut {lbl} {off_x:+.2f}",
                [(p0.x, p0.y, p0.z, 0.044), (p1.x, p1.y, p1.z, 0.034)],
                col_base,
                mat_pad_steel,
                segments=16,
                world_matrix=M_pad,
            )

        # Hydraulic cylinder + chrome piston angled inward from outer deck to mid-arm
        cyl_base = Vector((0.24, side_s * 0.68, 0.25))
        arm_mid = ped_loc.lerp(cradle_loc, 0.62) + Vector((0, side_s * 0.04, 0))
        cyl_mid = cyl_base.lerp(arm_mid, 0.56)
        build_tube(
            f"Base | hydraulic cylinder {lbl}",
            [(cyl_base.x, cyl_base.y, cyl_base.z, 0.048), (cyl_mid.x, cyl_mid.y, cyl_mid.z, 0.045)],
            col_base,
            mat_pad_accent,
            segments=16,
            world_matrix=M_pad,
        )
        build_tube(
            f"Base | hydraulic piston {lbl}",
            [(cyl_mid.x, cyl_mid.y, cyl_mid.z, 0.028), (arm_mid.x, arm_mid.y, arm_mid.z, 0.028)],
            col_base,
            mat_pad_chrome,
            segments=16,
            world_matrix=M_pad,
        )

        # Cushioned dark rubber cradle pad hugging the rocket flank tangent
        add_rounded_box(
            f"Base | cradle pad {lbl}",
            size_xyz=(0.28, 0.13, 0.085),
            bevel_radius=0.024,
            loc=cradle_loc,
            rot_euler=(side_s * math.radians(36.0), math.radians(-20.0), 0),
            col=col_base,
            mat=mat_pad_rubber,
            segs=3,
            world_matrix=M_pad,
        )

    # 4. 4-Post Truss Umbilical Gantry Tower (far +Y side, frames heroically without blocking!)
    gantry_base = Vector((-0.34, 0.86, 0.20))
    add_rounded_box(
        "Base | gantry pedestal",
        size_xyz=(0.34, 0.30, 0.12),
        bevel_radius=0.025,
        loc=gantry_base,
        rot_euler=(0, 0, 0),
        col=col_base,
        mat=mat_pad_graphite,
        segs=2,
        world_matrix=M_pad,
    )
    # 4 tapered corner spine posts
    corners = ((-0.09, -0.08), (0.09, -0.08), (0.09, 0.08), (-0.09, 0.08))
    for idx_c, (gx, gy) in enumerate(corners):
        build_tube(
            f"Base | gantry spine {idx_c + 1}",
            [
                (gantry_base.x + gx, gantry_base.y + gy, gantry_base.z + 0.04, 0.028),
                (gantry_base.x + gx * 0.70, gantry_base.y + gy * 0.70 - 0.03, 2.48, 0.020),
            ],
            col_base,
            mat_pad_steel,
            segments=12,
            world_matrix=M_pad,
        )
    # Horizontal box-truss rings along mast height
    z_levels = (0.58, 1.02, 1.46, 1.90, 2.34)
    for idx_b, zb in enumerate(z_levels):
        u = (zb - 0.24) / (2.48 - 0.24)
        scale_t = 1.0 - 0.30 * u
        yc_off = -0.03 * u
        pts_ring = [
            Vector((gantry_base.x + gx * scale_t, gantry_base.y + gy * scale_t + yc_off, zb))
            for gx, gy in corners
        ]
        for k in range(4):
            p_a, p_b = pts_ring[k], pts_ring[(k + 1) % 4]
            build_tube(
                f"Base | gantry brace {idx_b + 1}_{k + 1}",
                [(p_a.x, p_a.y, p_a.z, 0.015), (p_b.x, p_b.y, p_b.z, 0.015)],
                col_base,
                mat_pad_graphite,
                segments=8,
                world_matrix=M_pad,
            )
    # Upper gantry service deck & umbilical arm
    add_rounded_box(
        "Base | gantry top deck",
        size_xyz=(0.24, 0.22, 0.05),
        bevel_radius=0.012,
        loc=(gantry_base.x, gantry_base.y - 0.03, 2.48),
        rot_euler=(0, 0, 0),
        col=col_base,
        mat=mat_pad_steel,
        segs=2,
        world_matrix=M_pad,
    )
    build_tube(
        "Base | gantry umbilical arm",
        [
            (gantry_base.x, gantry_base.y - 0.08, 2.18, 0.030),
            (gantry_base.x + 0.06, gantry_base.y - 0.36, 2.15, 0.024),
        ],
        col_base,
        mat_pad_accent,
        segments=14,
        world_matrix=M_pad,
    )
    add_uv_sphere(
        "Base | gantry beacon",
        radius=0.038,
        loc=(gantry_base.x, gantry_base.y - 0.03, 2.54),
        scale=(1.0, 1.0, 1.15),
        col=col_base,
        mat=mat_pad_amber_glow,
        segs=16,
        rings=10,
        world_matrix=M_pad,
    )

    if bake_modifiers:
        bpy.context.view_layer.update()
        for obj in list(col_base.objects):
            apply_modifiers(obj)
            set_smooth(obj)

    return len(col_base.objects)




# ---------------------------------------------------------------------------
# Main Build
# ---------------------------------------------------------------------------

def build_rocket_modern(bake_modifiers=True):
    col_concepts = get_or_create_collection("01 Rocket Modern")
    col_vehicle = get_or_create_collection("Rocket Vehicle | Removable", col_concepts)
    col_base = get_or_create_collection("Launch Base | Detachable", col_concepts)

    base_count = build_launch_base(col_base, bake_modifiers=bake_modifiers)
    clear_collection_objects(col_vehicle)

    # -----------------------------------------------------------------------
    # Materials (GLB-friendly Principled BSDF)
    # -----------------------------------------------------------------------
    mat_rocket_blue = make_material(
        "Rocket | satin ocean blue",
        base_color=(0.015, 0.21, 0.70),
        roughness=0.20,
        metallic=0.36,
        coat_weight=0.40,
        coat_roughness=0.12,
    )
    mat_silver = make_material(
        "Rocket | brushed silver steel",
        base_color=(0.56, 0.62, 0.69),
        roughness=0.25,
        metallic=0.82,
    )
    mat_rivet = make_material(
        "Rocket | bright rivet steel",
        base_color=(0.74, 0.79, 0.85),
        roughness=0.18,
        metallic=0.88,
    )
    mat_dark_seam = make_material(
        "Rocket | dark panel seam",
        base_color=(0.02, 0.05, 0.12),
        roughness=0.45,
        metallic=0.35,
    )
    mat_nozzle = make_material(
        "Rocket | dark nozzle steel",
        base_color=(0.14, 0.17, 0.22),
        roughness=0.30,
        metallic=0.78,
    )
    mat_nozzle_inner = make_material(
        "Rocket | nozzle inner glow",
        base_color=(0.05, 0.04, 0.04),
        roughness=0.5,
        metallic=0.2,
        emission_color=(1.0, 0.48, 0.05),
        emission_strength=1.5,
    )
    mat_porthole_glass = make_material(
        "Rocket | porthole cyan glass",
        base_color=(0.18, 0.66, 0.96),
        roughness=0.08,
        metallic=0.10,
        coat_weight=0.85,
        coat_roughness=0.05,
        emission_color=(0.06, 0.30, 0.56),
        emission_strength=0.16,
    )

    # Rich, fiery multi-layer flame materials
    mat_flame_core = make_material(
        "Rocket | flame white yellow",
        base_color=(1.0, 0.96, 0.42),
        roughness=0.35,
        metallic=0.0,
        emission_color=(1.0, 0.93, 0.38),
        emission_strength=2.1,
    )
    mat_flame_mid = make_material(
        "Rocket | flame golden orange",
        base_color=(1.0, 0.50, 0.02),
        roughness=0.38,
        metallic=0.0,
        emission_color=(1.0, 0.46, 0.02),
        emission_strength=1.25,
    )
    mat_flame_outer = make_material(
        "Rocket | flame fiery red",
        base_color=(0.88, 0.11, 0.015),
        roughness=0.42,
        metallic=0.0,
        emission_color=(0.88, 0.12, 0.015),
        emission_strength=0.68,
    )

    # Astronaut materials
    mat_suit_white = make_material(
        "Astronaut | vinyl white suit",
        base_color=(0.93, 0.95, 0.98),
        roughness=0.34,
        metallic=0.0,
        coat_weight=0.15,
        coat_roughness=0.26,
    )
    mat_suit_trim = make_material(
        "Astronaut | suit silver trim",
        base_color=(0.48, 0.53, 0.60),
        roughness=0.30,
        metallic=0.58,
    )
    mat_suit_dark = make_material(
        "Astronaut | dark rubber trim",
        base_color=(0.12, 0.14, 0.19),
        roughness=0.46,
        metallic=0.10,
    )
    mat_backpack_panel = make_material(
        "Astronaut | backpack cyan panel",
        base_color=(0.24, 0.52, 0.72),
        roughness=0.28,
        metallic=0.18,
    )
    mat_visor_glass = make_material(
        "Astronaut | clear visor glass",
        base_color=(0.90, 0.96, 1.0),
        roughness=0.03,
        metallic=0.02,
        coat_weight=1.0,
        coat_roughness=0.02,
        alpha=0.05,
    )
    mat_skin = make_material(
        "Astronaut | warm peach skin",
        base_color=(0.95, 0.55, 0.36),
        roughness=0.42,
        metallic=0.0,
        subsurface_weight=0.12,
    )
    mat_hair = make_material(
        "Astronaut | dark navy hair",
        base_color=(0.032, 0.050, 0.115),
        roughness=0.38,
        metallic=0.04,
    )
    mat_eye_dark = make_material(
        "Astronaut | glossy dark eye",
        base_color=(0.015, 0.015, 0.025),
        roughness=0.06,
        metallic=0.0,
        coat_weight=0.85,
    )
    mat_eye_shine = make_material(
        "Astronaut | eye highlight",
        base_color=(1.0, 1.0, 1.0),
        roughness=0.1,
        metallic=0.0,
        emission_color=(1.0, 1.0, 1.0),
        emission_strength=0.8,
    )
    mat_blush = make_material(
        "Astronaut | soft coral blush",
        base_color=(0.96, 0.25, 0.23),
        roughness=0.55,
        metallic=0.0,
    )
    mat_mouth_inner = make_material(
        "Astronaut | mouth cavity",
        base_color=(0.28, 0.025, 0.035),
        roughness=0.50,
        metallic=0.0,
    )
    mat_tongue = make_material(
        "Astronaut | smile tongue",
        base_color=(0.94, 0.24, 0.28),
        roughness=0.38,
        metallic=0.0,
    )
    mat_teeth = make_material(
        "Astronaut | smile teeth",
        base_color=(0.98, 0.98, 0.99),
        roughness=0.20,
        metallic=0.0,
    )

    # -----------------------------------------------------------------------
    # Rocket World Pose (tilted up 20 deg, sitting cleanly above Launch Base)
    # -----------------------------------------------------------------------
    rocket_pivot = Vector((0.18, 0.0, 2.38))
    rocket_pitch = math.radians(-20.0)
    M_rocket = Matrix.Translation(rocket_pivot) @ Matrix.Rotation(rocket_pitch, 4, "Y")

    # -----------------------------------------------------------------------
    # 1. ROCKET FUSELAGE (Sleek, continuous convex ogive-teardrop matching ref)
    # -----------------------------------------------------------------------
    def r_at_x(x):
        if x >= 1.68:
            return 0.0
        if x <= -1.48:
            return 0.270
        if x <= 0.18:
            u = (x + 1.48) / 1.66
            return 0.270 + 0.290 * (math.sin(0.5 * math.pi * u) ** 0.90)
        v = (x - 0.18) / 1.50
        return 0.560 * (max(0.0, 1.0 - (v ** 1.55)) ** 0.62)

    x_samples = [
        1.68, 1.674, 1.662, 1.642, 1.612, 1.57, 1.51, 1.43, 1.33, 1.21, 1.08, 0.94,
        0.82, 0.68, 0.52, 0.35, 0.18, -0.02, -0.24, -0.48, -0.74, -1.00, -1.24, -1.48,
    ]
    profile_pts = [(x, r_at_x(x)) for x in x_samples]

    fuselage_obj = build_lathe_x(
        "Vehicle | fuselage body",
        profile_pts,
        col_vehicle,
        mat_rocket_blue,
        segments=72,
        world_matrix=M_rocket,
        cap_start=False,
        cap_end=True,
    )
    add_subsurf(fuselage_obj, 1, 1)

    # Sleek flush metallic nose collar band following exact fuselage curvature (x = 0.82 .. 0.90)
    x_c0, x_c1 = 0.90, 0.82
    r_c0, r_c1 = r_at_x(x_c0) + 0.007, r_at_x(x_c1) + 0.007
    collar_pts = [
        (x_c0 + 0.005, r_c0 - 0.010),
        (x_c0, r_c0),
        ((x_c0 + x_c1) * 0.5, r_at_x(0.5 * (x_c0 + x_c1)) + 0.009),
        (x_c1, r_c1),
        (x_c1 - 0.005, r_c1 - 0.010),
    ]
    collar_obj = build_lathe_x(
        "Vehicle | nose metallic collar",
        collar_pts,
        col_vehicle,
        mat_silver,
        segments=72,
        world_matrix=M_rocket,
    )
    add_subsurf(collar_obj, 1, 1)

    # Rivets around nose collar
    bm_rivets = bmesh.new()
    x_riv = 0.86
    r_riv_ring = r_at_x(x_riv) + 0.010
    for i in range(8):
        ang = math.radians(22.5 + i * 45.0)
        bm_tmp = bmesh.new()
        bmesh.ops.create_uvsphere(bm_tmp, u_segments=14, v_segments=10, radius=0.019)
        for v in bm_tmp.verts:
            v.co.x *= 0.85
            v.co = Vector((
                x_riv + v.co.x,
                (r_riv_ring + v.co.y) * math.cos(ang) - v.co.z * math.sin(ang),
                (r_riv_ring + v.co.y) * math.sin(ang) + v.co.z * math.cos(ang),
            ))
        mesh_tmp = bpy.data.meshes.new("_tmp_rivet")
        bm_tmp.to_mesh(mesh_tmp)
        bm_tmp.free()
        bm_rivets.from_mesh(mesh_tmp)
        bpy.data.meshes.remove(mesh_tmp)
    bmesh.ops.recalc_face_normals(bm_rivets, faces=bm_rivets.faces)
    make_mesh_object("Vehicle | nose collar rivets", bm_rivets, col_vehicle, mat_rivet, M_rocket)

    # Subtle dark panel seam ring on rear body
    x_seam = -0.68
    r_seam = r_at_x(x_seam) + 0.002
    seam_pts = [
        (x_seam + 0.007, r_seam - 0.004),
        (x_seam, r_seam + 0.001),
        (x_seam - 0.007, r_seam - 0.004),
    ]
    build_lathe_x("Vehicle | rear panel seam", seam_pts, col_vehicle, mat_dark_seam, segments=72, world_matrix=M_rocket)

    # Rear exhaust nozzle collar (snugly joined to stern x = -1.44 .. -1.62)
    nozzle_pts = [
        (-1.44, 0.270),
        (-1.47, 0.290),
        (-1.57, 0.308),
        (-1.62, 0.298),
        (-1.625, 0.245),
        (-1.54, 0.218),
    ]
    nozzle_obj = build_lathe_x(
        "Vehicle | exhaust nozzle",
        nozzle_pts,
        col_vehicle,
        mat_nozzle,
        segments=48,
        world_matrix=M_rocket,
    )
    add_subsurf(nozzle_obj, 1, 1)

    build_lathe_x(
        "Vehicle | exhaust throat",
        [(-1.52, 0.216), (-1.57, 0.210)],
        col_vehicle,
        mat_nozzle_inner,
        segments=32,
        world_matrix=M_rocket,
    )

    # -----------------------------------------------------------------------
    # 2. FOUR PLUMP CURVED SHARK-FIN STABILIZERS (Sleek swept crescent matching ref)
    # -----------------------------------------------------------------------
    def build_curved_fin(name, angle_rad):
        bm = bmesh.new()
        n_span = 18
        n_chord = 18

        span_rings = []
        for iu in range(n_span + 1):
            u = iu / n_span
            # Arch gracefully outward from sleek stern r=0.25 -> tip r=0.92
            r_mid = 0.25 + 0.67 * math.sin(0.5 * math.pi * (u ** 0.72))
            x_lead = -0.52 - 0.62 * (u ** 0.85) - 0.50 * (u ** 1.75)
            x_trail = -1.32 - 0.38 * (u ** 1.35) + 0.16 * math.sin(math.pi * u)
            if iu >= n_span - 1:
                t_tip = 1.0 if iu == n_span else 0.72
                x_trail = x_trail * (1 - t_tip) + (x_lead - 0.22) * t_tip

            chord = max(0.20, x_lead - x_trail)
            x_center = 0.5 * (x_lead + x_trail)
            half_thick = 0.105 * (1.0 - 0.52 * (u ** 1.15))

            ring = []
            for iv in range(n_chord):
                ang_c = 2.0 * math.pi * iv / n_chord
                cx = math.cos(ang_c)
                sz = math.sin(ang_c)
                airfoil_t = (0.65 + 0.35 * cx) if cx >= 0 else (0.65 + 0.48 * cx)
                airfoil_t = max(0.16, airfoil_t)
                lx = x_center + 0.5 * chord * cx
                lt = half_thick * sz * airfoil_t
                wy = r_mid * math.cos(angle_rad) - lt * math.sin(angle_rad)
                wz = r_mid * math.sin(angle_rad) + lt * math.cos(angle_rad)
                ring.append(bm.verts.new((lx, wy, wz)))
            span_rings.append(ring)

        for iu in range(n_span):
            r0, r1 = span_rings[iu], span_rings[iu + 1]
            for iv in range(n_chord):
                ivn = (iv + 1) % n_chord
                bm.faces.new((r0[iv], r0[ivn], r1[ivn], r1[iv]))

        tip_ring = span_rings[-1]
        tip_center = sum((v.co for v in tip_ring), Vector()) / len(tip_ring)
        tip_out = Vector((0.0, 0.008 * math.cos(angle_rad), 0.008 * math.sin(angle_rad)))
        v_tip = bm.verts.new(tip_center + tip_out)
        for iv in range(n_chord):
            ivn = (iv + 1) % n_chord
            bm.faces.new((tip_ring[iv], tip_ring[ivn], v_tip))

        bm.faces.new(list(reversed(span_rings[0])))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        obj = make_mesh_object(name, bm, col_vehicle, mat_rocket_blue, M_rocket)
        add_subsurf(obj, 1, 1)
        return obj

    # Slight 15° offset or pure + layout: let's check pure 0/90/180/270 vs slight shift
    # Pure + layout: top (+Z=90°), bottom (-Z=270°), near (-Y=180°), far (+Y=0°)
    # Wait: in reference image, top fin sweeps up-back behind astronaut!
    build_curved_fin("Vehicle | fin top", math.radians(90.0))
    build_curved_fin("Vehicle | fin bottom", math.radians(270.0))
    build_curved_fin("Vehicle | fin near", math.radians(180.0))
    build_curved_fin("Vehicle | fin far", math.radians(0.0))

    # -----------------------------------------------------------------------
    # 3. CIRCULAR PORTHOLE WINDOWS (NEAR -Y & FAR +Y)
    # -----------------------------------------------------------------------
    def build_porthole(side_label, side_sign):
        x_win = 0.36
        y_surf = side_sign * r_at_x(x_win)
        z_win = 0.02
        slope = (r_at_x(x_win + 0.02) - r_at_x(x_win - 0.02)) / 0.04
        tilt_z = side_sign * math.atan(slope)
        M_win = M_rocket @ Matrix.Translation((x_win, y_surf - side_sign * 0.015, z_win)) @ Matrix.Rotation(tilt_z, 4, "Z")
        M_porthole = M_win @ Matrix.Rotation(side_sign * math.radians(-90.0), 4, "X")

        bm_bez = bmesh.new()
        n_seg = 48
        r_mid = 0.224
        r_tube = 0.036
        rings = []
        for s in range(n_seg):
            ang = 2.0 * math.pi * s / n_seg
            cx, cy = math.cos(ang), math.sin(ang)
            ring = []
            for t_i in range(16):
                ta = 2.0 * math.pi * t_i / 16
                rr = r_mid + r_tube * math.cos(ta)
                zz = r_tube * 0.78 * math.sin(ta)
                ring.append(bm_bez.verts.new((rr * cx, rr * cy, zz)))
            rings.append(ring)
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            for t_i in range(16):
                tn = (t_i + 1) % 16
                bm_bez.faces.new((rings[s][t_i], rings[sn][t_i], rings[sn][tn], rings[s][tn]))
        bmesh.ops.recalc_face_normals(bm_bez, faces=bm_bez.faces)
        bez_obj = make_mesh_object(f"Vehicle | porthole bezel {side_label}", bm_bez, col_vehicle, mat_silver, M_porthole)
        add_subsurf(bez_obj, 1, 1)

        bm_wr = bmesh.new()
        for k in range(6):
            ang = math.radians(k * 60.0)
            bm_t = bmesh.new()
            bmesh.ops.create_uvsphere(bm_t, u_segments=12, v_segments=8, radius=0.017)
            for v in bm_t.verts:
                v.co.z *= 0.65
                v.co += Vector((r_mid * math.cos(ang), r_mid * math.sin(ang), r_tube * 0.78))
            m_t = bpy.data.meshes.new("_tmp_wr")
            bm_t.to_mesh(m_t)
            bm_t.free()
            bm_wr.from_mesh(m_t)
            bpy.data.meshes.remove(m_t)
        bmesh.ops.recalc_face_normals(bm_wr, faces=bm_wr.faces)
        make_mesh_object(f"Vehicle | porthole rivets {side_label}", bm_wr, col_vehicle, mat_rivet, M_porthole)

        bm_in = bmesh.new()
        r_in_mid = 0.188
        r_in_t = 0.015
        in_rings = []
        for s in range(40):
            ang = 2.0 * math.pi * s / 40
            cx, cy = math.cos(ang), math.sin(ang)
            ring = []
            for t_i in range(10):
                ta = 2.0 * math.pi * t_i / 10
                rr = r_in_mid + r_in_t * math.cos(ta)
                zz = r_in_t * math.sin(ta) - 0.005
                ring.append(bm_in.verts.new((rr * cx, rr * cy, zz)))
            in_rings.append(ring)
        for s in range(40):
            sn = (s + 1) % 40
            for t_i in range(10):
                tn = (t_i + 1) % 10
                bm_in.faces.new((in_rings[s][t_i], in_rings[sn][t_i], in_rings[sn][tn], in_rings[s][tn]))
        bmesh.ops.recalc_face_normals(bm_in, faces=bm_in.faces)
        make_mesh_object(f"Vehicle | porthole rim {side_label}", bm_in, col_vehicle, mat_dark_seam, M_porthole)

        add_uv_sphere(
            f"Vehicle | porthole glass {side_label}",
            radius=0.192,
            loc=(0.0, 0.0, -0.025),
            scale=(1.0, 1.0, 0.45),
            col=col_vehicle,
            mat=mat_porthole_glass,
            segs=36,
            rings=20,
            world_matrix=M_porthole,
        )

    build_porthole("near", -1)
    build_porthole("far", +1)

    # -----------------------------------------------------------------------
    # 4. STYLIZED MULTI-LAYER FLAME WITH SCULPTED TONGUES
    # -----------------------------------------------------------------------
    def build_flame_tongues(name, mat, base_len, base_r, tongue_specs, start_x=-1.22):
        """Build a glowing flame collar + discrete curved pointed flame tongues so inner layers show through."""
        bm = bmesh.new()

        # 1) Base nozzle plume bulb
        n_x = 14
        n_th = 36
        rings = []
        for ix in range(n_x):
            u = ix / (n_x - 1)
            x = start_x - base_len * 0.45 * u
            r = base_r * math.sin(math.pi * (0.15 + 0.85 * u) ** 0.7) * ((1.0 - u) ** 0.65)
            r = max(0.005, r)
            rings.append([
                bm.verts.new((x, r * math.cos(2 * math.pi * it / n_th), r * math.sin(2 * math.pi * it / n_th)))
                for it in range(n_th)
            ])
        for ix in range(n_x - 1):
            for it in range(n_th):
                itn = (it + 1) % n_th
                bm.faces.new((rings[ix][it], rings[ix + 1][it], rings[ix + 1][itn], rings[ix][itn]))
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))

        # 2) Individual curved tapered tongues fanning out and trailing backward
        for ang, t_len, t_rad, flare_r, droop_z in tongue_specs:
            n_seg = 14
            n_c = 12
            t_rings = []
            for iseg in range(n_seg):
                u = iseg / (n_seg - 1)
                x = (start_x - 0.01) - t_len * u
                # Flare outward slightly near nozzle, then sweep back + droop
                r_off = flare_r * math.sin(math.pi * (u ** 0.65)) * (1.0 - 0.42 * u)
                cy = r_off * math.cos(ang)
                cz = r_off * math.sin(ang) + droop_z * (u ** 1.5)
                rad = t_rad * math.sin(math.pi * (0.18 + 0.82 * u) ** 0.65) * ((1.0 - u) ** 0.85)
                rad = max(0.003, rad)
                ring = []
                for ic in range(n_c):
                    ca = 2.0 * math.pi * ic / n_c
                    ring.append(bm.verts.new((x, cy + rad * math.cos(ca), cz + rad * math.sin(ca))))
                t_rings.append(ring)
            for iseg in range(n_seg - 1):
                for ic in range(n_c):
                    icn = (ic + 1) % n_c
                    bm.faces.new((t_rings[iseg][ic], t_rings[iseg + 1][ic], t_rings[iseg + 1][icn], t_rings[iseg][icn]))
            bm.faces.new(t_rings[0])
            v_end = bm.verts.new(((start_x - 0.01) - t_len - 0.04, flare_r * 0.42 * math.cos(ang), flare_r * 0.42 * math.sin(ang) + droop_z * 1.05))
            for ic in range(n_c):
                icn = (ic + 1) % n_c
                bm.faces.new((t_rings[-1][ic], v_end, t_rings[-1][icn]))

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        obj = make_mesh_object(name, bm, col_vehicle, mat, M_rocket)
        add_subsurf(obj, 1, 1)
        return obj

    # Core (bright white-yellow tight glowing bulb right at nozzle mouth)
    core_tongues = [
        (math.radians(a), 0.72 + 0.14 * (i % 2), 0.18, 0.08, -0.02)
        for i, a in enumerate((25, 130, 225, 315))
    ]
    build_flame_tongues("Vehicle | flame core", mat_flame_core, base_len=1.02, base_r=0.27, tongue_specs=core_tongues, start_x=-1.55)

    # Mid (golden-orange plump dynamic tongues wrapping slightly behind core)
    mid_tongues = [
        (math.radians(a), 1.05 + 0.18 * math.sin(i * 1.7), 0.20, 0.17, -0.05)
        for i, a in enumerate((10, 85, 165, 235, 305))
    ]
    build_flame_tongues("Vehicle | flame mid", mat_flame_mid, base_len=1.18, base_r=0.26, tongue_specs=mid_tongues, start_x=-1.65)

    # Outer (fiery orange-red sweeping tongues starting slightly further back so golden-yellow heart shines at nozzle!)
    outer_tongues = [
        (math.radians(a), 1.32 + 0.26 * math.cos(i * 1.9), 0.19, 0.22, -0.10)
        for i, a in enumerate((48, 125, 198, 265, 335))
    ]
    build_flame_tongues("Vehicle | flame outer", mat_flame_outer, base_len=1.28, base_r=0.25, tongue_specs=outer_tongues, start_x=-1.77)

    # -----------------------------------------------------------------------
    # 5. CHIBI ASTRONAUT RIDER (Proportional 0.77x scale matching reference!)
    # -----------------------------------------------------------------------
    astro_scale = 0.77
    seat_local = Vector((-0.02, 0.0, r_at_x(-0.02) - 0.025))
    seat_world = M_rocket @ seat_local
    astro_torso_pitch = math.radians(10.0)
    M_astro = (
        Matrix.Translation(seat_world)
        @ Matrix.Rotation(astro_torso_pitch, 4, "Y")
        @ Matrix.Diagonal((astro_scale, astro_scale, astro_scale, 1.0))
    )

    torso_obj = add_uv_sphere(
        "Astronaut | torso",
        radius=0.32,
        loc=(0.04, 0.0, 0.25),
        scale=(0.94, 1.02, 1.08),
        col=col_vehicle,
        mat=mat_suit_white,
        segs=36,
        rings=24,
        world_matrix=M_astro,
    )
    add_subsurf(torso_obj, 1, 1)

    # Waist belt
    bm_belt = bmesh.new()
    bmesh.ops.create_cone(bm_belt, cap_ends=True, cap_tris=False, segments=40, radius1=0.295, radius2=0.285, depth=0.055)
    bmesh.ops.bevel(bm_belt, geom=list(bm_belt.edges), offset=0.012, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm_belt, faces=bm_belt.faces)
    make_mesh_object(
        "Astronaut | waist belt",
        bm_belt,
        col_vehicle,
        mat_suit_trim,
        M_astro @ Matrix.Translation((0.04, 0.0, 0.13)) @ Matrix.Diagonal((0.95, 1.02, 1.0, 1.0)),
    )

    # Chest control box
    add_rounded_box(
        "Astronaut | chest panel",
        size_xyz=(0.06, 0.16, 0.11),
        bevel_radius=0.015,
        loc=(0.31, 0.0, 0.28),
        rot_euler=(0.0, math.radians(-12.0), 0.0),
        col=col_vehicle,
        mat=mat_suit_white,
        segs=2,
        world_matrix=M_astro,
    )

    # Neck collar ring
    bm_col = bmesh.new()
    n_s, n_t = 44, 16
    c_rings = []
    for s in range(n_s):
        ang = 2.0 * math.pi * s / n_s
        ring = []
        for ti in range(n_t):
            ta = 2.0 * math.pi * ti / n_t
            rr = 0.235 + 0.052 * math.cos(ta)
            zz = 0.042 * math.sin(ta)
            ring.append(bm_col.verts.new((rr * math.cos(ang), rr * math.sin(ang), zz)))
        c_rings.append(ring)
    for s in range(n_s):
        sn = (s + 1) % n_s
        for ti in range(n_t):
            tn = (ti + 1) % n_t
            bm_col.faces.new((c_rings[s][ti], c_rings[sn][ti], c_rings[sn][tn], c_rings[s][tn]))
    bmesh.ops.recalc_face_normals(bm_col, faces=bm_col.faces)
    make_mesh_object(
        "Astronaut | neck collar",
        bm_col,
        col_vehicle,
        mat_suit_white,
        M_astro @ Matrix.Translation((0.06, 0.0, 0.52)) @ Matrix.Rotation(math.radians(6.0), 4, "Y"),
    )

    # Backpack + blue-grey side panels
    add_rounded_box(
        "Astronaut | backpack",
        size_xyz=(0.24, 0.36, 0.42),
        bevel_radius=0.055,
        loc=(-0.29, 0.0, 0.30),
        rot_euler=(0.0, math.radians(-5.0), 0.0),
        col=col_vehicle,
        mat=mat_suit_white,
        segs=3,
        world_matrix=M_astro,
    )
    for side_s, lbl in ((-1, "near"), (1, "far")):
        for idx_p, z_p in enumerate((0.365, 0.255)):
            bp = add_rounded_box(
                f"Astronaut | backpack panel {lbl} {idx_p + 1}",
                size_xyz=(0.082, 0.036, 0.082),
                bevel_radius=0.012,
                loc=(-0.30, side_s * 0.175, z_p),
                rot_euler=(0.0, math.radians(-5.0), 0.0),
                col=col_vehicle,
                mat=mat_backpack_panel,
                segs=3,
                world_matrix=M_astro,
            )
            add_subsurf(bp, 1, 1)

    # Corrugated air hose on right side (-Y)
    hose_curve = sample_bezier(
        Vector((-0.26, -0.17, 0.18)),
        Vector((-0.14, -0.29, 0.14)),
        Vector((0.08, -0.29, 0.15)),
        Vector((0.23, -0.15, 0.20)),
        steps=24,
    )
    build_tube(
        "Astronaut | air hose",
        [(p.x, p.y, p.z, 0.030) for p in hose_curve],
        col_vehicle,
        mat_suit_white,
        segments=16,
        world_matrix=M_astro,
        cap_ends=True,
    )
    bm_ribs = bmesh.new()
    for i in range(2, len(hose_curve) - 2, 2):
        t_vec = (hose_curve[i + 1] - hose_curve[i - 1]).normalized()
        rot_q = Vector((0, 0, 1)).rotation_difference(t_vec)
        bm_r = bmesh.new()
        bmesh.ops.create_cone(bm_r, cap_ends=True, cap_tris=False, segments=16, radius1=0.037, radius2=0.037, depth=0.014)
        m_r = Matrix.Translation(hose_curve[i]) @ rot_q.to_matrix().to_4x4()
        for v in bm_r.verts:
            v.co = m_r @ v.co
        mt = bpy.data.meshes.new("_tmp_rib")
        bm_r.to_mesh(mt)
        bm_r.free()
        bm_ribs.from_mesh(mt)
        bpy.data.meshes.remove(mt)
    bmesh.ops.recalc_face_normals(bm_ribs, faces=bm_ribs.faces)
    make_mesh_object("Astronaut | air hose ribs", bm_ribs, col_vehicle, mat_suit_trim, M_astro)

    # Arms & Gloves gripping top of rocket (above porthole, matching reference)
    for side_s, lbl in ((-1, "R"), (1, "L")):
        grip_rocket_local = Vector((0.40, side_s * 0.18, r_at_x(0.40) - 0.02))
        grip_world = M_rocket @ grip_rocket_local
        grip_astro = M_astro.inverted() @ grip_world

        shoulder = Vector((0.07, side_s * 0.26, 0.40))
        elbow = Vector((0.18, side_s * 0.34, 0.25))
        wrist = grip_astro + Vector((-0.07, side_s * 0.03, 0.05))
        arm_curve = sample_bezier(
            shoulder,
            elbow,
            (elbow + wrist) * 0.5 + Vector((0.05, side_s * 0.02, 0.02)),
            wrist,
            steps=14,
        )
        arm_pts = [
            (p.x, p.y, p.z, 0.095 - 0.015 * (idx / (len(arm_curve) - 1)))
            for idx, p in enumerate(arm_curve)
        ]
        build_tube(f"Astronaut | arm {lbl}", arm_pts, col_vehicle, mat_suit_white, segments=20, world_matrix=M_astro)

        add_uv_sphere(
            f"Astronaut | shoulder patch {lbl}",
            radius=0.056,
            loc=(0.105, side_s * 0.355, 0.355),
            scale=(0.88, 0.45, 1.0),
            col=col_vehicle,
            mat=mat_suit_trim,
            segs=20,
            rings=12,
            rot_euler=(0, math.radians(-10), side_s * math.radians(-22)),
            world_matrix=M_astro,
        )

        t_wrist = (wrist - arm_curve[-3]).normalized()
        rot_w = Vector((0, 0, 1)).rotation_difference(t_wrist)
        bm_cuff = bmesh.new()
        bmesh.ops.create_cone(bm_cuff, cap_ends=True, cap_tris=False, segments=20, radius1=0.092, radius2=0.092, depth=0.035)
        bmesh.ops.bevel(bm_cuff, geom=list(bm_cuff.edges), offset=0.008, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm_cuff, faces=bm_cuff.faces)
        make_mesh_object(
            f"Astronaut | wrist cuff {lbl}",
            bm_cuff,
            col_vehicle,
            mat_suit_trim,
            M_astro @ Matrix.Translation(wrist) @ rot_w.to_matrix().to_4x4(),
        )

        glove_loc = grip_astro + Vector((0.01, -side_s * 0.01, 0.01))
        glove_rot = (side_s * math.radians(20.0), math.radians(28.0), side_s * math.radians(-18.0))
        add_uv_sphere(
            f"Astronaut | glove {lbl}",
            radius=0.088,
            loc=glove_loc,
            scale=(1.22, 0.92, 0.78),
            col=col_vehicle,
            mat=mat_suit_white,
            segs=24,
            rings=16,
            rot_euler=glove_rot,
            world_matrix=M_astro,
        )
        add_uv_sphere(
            f"Astronaut | glove thumb {lbl}",
            radius=0.042,
            loc=glove_loc + Vector((-0.02, -side_s * 0.065, -0.015)),
            scale=(1.15, 0.85, 0.85),
            col=col_vehicle,
            mat=mat_suit_white,
            segs=16,
            rings=10,
            rot_euler=glove_rot,
            world_matrix=M_astro,
        )

    # Legs & Chunky Boots (scaled proportionally 0.77x and resting snugly behind/above porthole)
    for side_s, lbl in ((-1, "R"), (1, "L")):
        hip_w = M_astro @ Vector((-0.02, side_s * 0.19, 0.08))
        knee_r = M_rocket @ Vector((0.12, side_s * (r_at_x(0.12) + 0.015), 0.19))
        ankle_r = M_rocket @ Vector((-0.02, side_s * (r_at_x(-0.02) + 0.005), -0.02))

        leg_curve = sample_bezier(
            hip_w,
            hip_w.lerp(knee_r, 0.55) + Vector((0.04, side_s * 0.08, 0.04)),
            knee_r + Vector((0.02, side_s * 0.03, -0.015)),
            ankle_r,
            steps=16,
        )
        leg_pts = [
            (p.x, p.y, p.z, astro_scale * (0.122 - 0.020 * (idx / (len(leg_curve) - 1))))
            for idx, p in enumerate(leg_curve)
        ]
        build_tube(f"Astronaut | leg {lbl}", leg_pts, col_vehicle, mat_suit_white, segments=22)

        knee_pos = leg_curve[9]
        t_knee = (leg_curve[10] - leg_curve[8]).normalized()
        rot_k = Vector((0, 0, 1)).rotation_difference(t_knee)
        bm_k = bmesh.new()
        bmesh.ops.create_cone(bm_k, cap_ends=True, cap_tris=False, segments=22, radius1=0.118 * astro_scale, radius2=0.118 * astro_scale, depth=0.036 * astro_scale)
        bmesh.ops.bevel(bm_k, geom=list(bm_k.edges), offset=0.008 * astro_scale, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm_k, faces=bm_k.faces)
        make_mesh_object(
            f"Astronaut | knee ring {lbl}",
            bm_k,
            col_vehicle,
            mat_suit_trim,
            Matrix.Translation(knee_pos) @ rot_k.to_matrix().to_4x4(),
        )

        M_boot = (
            Matrix.Translation(ankle_r + Vector((0.045 * astro_scale, side_s * 0.01, -0.04 * astro_scale)))
            @ Matrix.Rotation(rocket_pitch + math.radians(8.0), 4, "Y")
            @ Matrix.Rotation(side_s * math.radians(12.0), 4, "Z")
            @ Matrix.Diagonal((astro_scale, astro_scale, astro_scale, 1.0))
        )
        add_uv_sphere(
            f"Astronaut | boot {lbl}",
            radius=0.13,
            loc=(0.05, 0.0, 0.0),
            scale=(1.35, 0.92, 0.85),
            col=col_vehicle,
            mat=mat_suit_white,
            segs=24,
            rings=16,
            world_matrix=M_boot,
        )
        bm_bc = bmesh.new()
        bmesh.ops.create_cone(bm_bc, cap_ends=True, cap_tris=False, segments=22, radius1=0.112, radius2=0.112, depth=0.045)
        bmesh.ops.bevel(bm_bc, geom=list(bm_bc.edges), offset=0.008, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm_bc, faces=bm_bc.faces)
        make_mesh_object(
            f"Astronaut | boot cuff {lbl}",
            bm_bc,
            col_vehicle,
            mat_suit_dark,
            M_boot @ Matrix.Translation((-0.02, 0.0, 0.08)),
        )
        add_uv_sphere(
            f"Astronaut | boot sole {lbl}",
            radius=0.128,
            loc=(0.05, 0.0, -0.065),
            scale=(1.38, 0.95, 0.38),
            col=col_vehicle,
            mat=mat_suit_dark,
            segs=24,
            rings=12,
            world_matrix=M_boot,
        )

    # -----------------------------------------------------------------------
    # 6. HELMET & EXPRESSIVE CHIBI HEAD
    # -----------------------------------------------------------------------
    head_center_local = Vector((0.06, 0.0, 0.96))
    M_head = M_astro @ Matrix.Translation(head_center_local) @ Matrix.Rotation(math.radians(-24.0), 4, "Z") @ Matrix.Rotation(math.radians(4.0), 4, "Y")

    bm_helm = bmesh.new()
    open_angle = math.radians(53.0)
    r_out = 0.50
    r_in = 0.415
    n_u_out = 22
    n_u_in = 14
    n_v = 48

    def helmet_ring_point(theta, r, ang_phi):
        x = r * math.cos(theta) * 0.96
        y = r * math.sin(theta) * math.cos(ang_phi) * 1.00
        z = r * math.sin(theta) * math.sin(ang_phi) * 1.03
        return Vector((x, y, z))

    outer_rings = []
    for iu in range(n_u_out):
        t = iu / (n_u_out - 1)
        th = open_angle + t * (math.pi - open_angle - 0.02)
        outer_rings.append([bm_helm.verts.new(helmet_ring_point(th, r_out, 2.0 * math.pi * iv / n_v)) for iv in range(n_v)])
    v_back_out = bm_helm.verts.new(helmet_ring_point(math.pi, r_out, 0.0))

    rim_mid_ring = [
        bm_helm.verts.new(helmet_ring_point(open_angle - 0.03, 0.5 * (r_out + r_in), 2.0 * math.pi * iv / n_v))
        for iv in range(n_v)
    ]

    inner_rings = []
    for iu in range(n_u_in):
        t = iu / (n_u_in - 1)
        th = open_angle + t * (math.pi - open_angle - 0.04)
        inner_rings.append([bm_helm.verts.new(helmet_ring_point(th, r_in, 2.0 * math.pi * iv / n_v)) for iv in range(n_v)])
    v_back_in = bm_helm.verts.new(helmet_ring_point(math.pi, r_in, 0.0))

    for iu in range(n_u_out - 1):
        r0, r1 = outer_rings[iu], outer_rings[iu + 1]
        for iv in range(n_v):
            ivn = (iv + 1) % n_v
            bm_helm.faces.new((r0[iv], r1[iv], r1[ivn], r0[ivn]))
    for iv in range(n_v):
        ivn = (iv + 1) % n_v
        bm_helm.faces.new((outer_rings[-1][iv], v_back_out, outer_rings[-1][ivn]))
    for iv in range(n_v):
        ivn = (iv + 1) % n_v
        bm_helm.faces.new((outer_rings[0][iv], outer_rings[0][ivn], rim_mid_ring[ivn], rim_mid_ring[iv]))
        bm_helm.faces.new((rim_mid_ring[iv], rim_mid_ring[ivn], inner_rings[0][ivn], inner_rings[0][iv]))
    for iu in range(n_u_in - 1):
        r0, r1 = inner_rings[iu], inner_rings[iu + 1]
        for iv in range(n_v):
            ivn = (iv + 1) % n_v
            bm_helm.faces.new((r0[iv], r0[ivn], r1[ivn], r1[iv]))
    for iv in range(n_v):
        ivn = (iv + 1) % n_v
        bm_helm.faces.new((inner_rings[-1][iv], inner_rings[-1][ivn], v_back_in))

    bmesh.ops.recalc_face_normals(bm_helm, faces=bm_helm.faces)
    helm_obj = make_mesh_object("Astronaut | helmet shell", bm_helm, col_vehicle, mat_suit_white, M_head)
    add_subsurf(helm_obj, 1, 1)

    # Visor metallic rim
    bm_vrim = bmesh.new()
    r_rim_ring = 0.5 * (r_out + r_in) * math.sin(open_angle) * 0.99
    x_rim_pos = 0.5 * (r_out + r_in) * math.cos(open_angle) * 0.96 + 0.012
    vr_rings = []
    for s in range(48):
        ang = 2.0 * math.pi * s / 48
        ca, sa = math.cos(ang), math.sin(ang)
        ring = []
        for ti in range(16):
            ta = 2.0 * math.pi * ti / 16
            rr = r_rim_ring + 0.038 * math.cos(ta)
            xx = x_rim_pos + 0.036 * math.sin(ta)
            ring.append(bm_vrim.verts.new((xx, rr * ca, rr * sa * 1.03)))
        vr_rings.append(ring)
    for s in range(48):
        sn = (s + 1) % 48
        for ti in range(16):
            tn = (ti + 1) % 16
            bm_vrim.faces.new((vr_rings[s][ti], vr_rings[s][tn], vr_rings[sn][tn], vr_rings[sn][ti]))
    bmesh.ops.recalc_face_normals(bm_vrim, faces=bm_vrim.faces)
    vrim_obj = make_mesh_object("Astronaut | visor metallic rim", bm_vrim, col_vehicle, mat_suit_trim, M_head)
    add_subsurf(vrim_obj, 1, 1)

    # Dark inner shadow rim
    bm_idark = bmesh.new()
    r_in_ring = (r_in + 0.008) * math.sin(open_angle)
    x_in_pos = (r_in + 0.008) * math.cos(open_angle) * 0.96
    id_rings = []
    for s in range(48):
        ang = 2.0 * math.pi * s / 48
        ca, sa = math.cos(ang), math.sin(ang)
        ring = []
        for ti in range(12):
            ta = 2.0 * math.pi * ti / 12
            rr = r_in_ring + 0.022 * math.cos(ta)
            xx = x_in_pos + 0.022 * math.sin(ta)
            ring.append(bm_idark.verts.new((xx, rr * ca, rr * sa * 1.03)))
        id_rings.append(ring)
    for s in range(48):
        sn = (s + 1) % 48
        for ti in range(12):
            tn = (ti + 1) % 12
            bm_idark.faces.new((id_rings[s][ti], id_rings[s][tn], id_rings[sn][tn], id_rings[sn][ti]))
    bmesh.ops.recalc_face_normals(bm_idark, faces=bm_idark.faces)
    make_mesh_object("Astronaut | helmet dark inner rim", bm_idark, col_vehicle, mat_suit_dark, M_head)

    # Ear comms
    for side_s, lbl in ((-1, "R"), (1, "L")):
        M_ear = M_head @ Matrix.Translation((-0.02, side_s * 0.49, 0.02)) @ Matrix.Rotation(side_s * math.radians(-90.0), 4, "X")
        bm_eb = bmesh.new()
        bmesh.ops.create_cone(bm_eb, cap_ends=True, cap_tris=False, segments=28, radius1=0.145, radius2=0.135, depth=0.045)
        bmesh.ops.bevel(bm_eb, geom=list(bm_eb.edges), offset=0.01, segments=2, affect="EDGES", clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm_eb, faces=bm_eb.faces)
        make_mesh_object(f"Astronaut | helmet comm ring {lbl}", bm_eb, col_vehicle, mat_suit_trim, M_ear)
        add_uv_sphere(
            f"Astronaut | helmet comm cap {lbl}",
            radius=0.125,
            loc=(0.0, 0.0, 0.022),
            scale=(1.0, 1.0, 0.55),
            col=col_vehicle,
            mat=mat_suit_white,
            segs=24,
            rings=14,
            world_matrix=M_ear,
        )

    # Thin clear glossy visor glass
    bm_vg = bmesh.new()
    n_vg_u, n_vg_v = 14, 40
    vg_rings = []
    for iu in range(1, n_vg_u):
        th = open_angle * (iu / (n_vg_u - 1))
        vg_rings.append([bm_vg.verts.new(helmet_ring_point(th, r_out * 0.992, 2.0 * math.pi * iv / n_vg_v)) for iv in range(n_vg_v)])
    v_vg_tip = bm_vg.verts.new(helmet_ring_point(0.0, r_out * 0.992, 0.0))
    for iv in range(n_vg_v):
        ivn = (iv + 1) % n_vg_v
        bm_vg.faces.new((v_vg_tip, vg_rings[0][iv], vg_rings[0][ivn]))
    for iu in range(len(vg_rings) - 1):
        r0, r1 = vg_rings[iu], vg_rings[iu + 1]
        for iv in range(n_vg_v):
            ivn = (iv + 1) % n_vg_v
            bm_vg.faces.new((r0[iv], r1[iv], r1[ivn], r0[ivn]))
    bmesh.ops.recalc_face_normals(bm_vg, faces=bm_vg.faces)
    make_mesh_object("Astronaut | visor glass", bm_vg, col_vehicle, mat_visor_glass, M_head)

    # Chibi Face with CARVED D-mouth recess so open smile cavity renders cleanly!
    face_center = Vector((0.04, 0.0, -0.015))
    M_face = M_head @ Matrix.Translation(face_center)
    mouth_w = 0.118
    mouth_h = 0.098
    z_top = -0.060

    bm_face = bmesh.new()
    bmesh.ops.create_uvsphere(bm_face, u_segments=56, v_segments=40, radius=0.335)
    for v in bm_face.verts:
        v.co.x *= 0.92
        v.co.y *= 1.02
        v.co.z *= 0.98
        # Indent vertices inside D-mouth region smoothly backward (-X)
        if v.co.x > 0.14 and abs(v.co.y) < mouth_w * 0.96:
            y_norm = v.co.y / mouth_w
            z_upper = z_top - 0.008 * (1.0 - y_norm * y_norm)
            z_lower = z_top - mouth_h * math.sqrt(max(0.0, 1.0 - y_norm * y_norm))
            if z_lower <= v.co.z <= z_upper:
                # Deep indent inside mouth so dark mouth cavity is cleanly in front of skin
                d_edge = min(z_upper - v.co.z, v.co.z - z_lower, (mouth_w * 0.96 - abs(v.co.y)) * 0.8)
                indent = min(0.050, 0.028 + d_edge * 0.95)
                v.co.x -= indent
    bmesh.ops.recalc_face_normals(bm_face, faces=bm_face.faces)
    face_obj = make_mesh_object("Astronaut | face", bm_face, col_vehicle, mat_skin, M_face)
    add_subsurf(face_obj, 1, 1)

    # Subtle cute button nose
    add_uv_sphere(
        "Astronaut | nose",
        radius=0.022,
        loc=(0.310, 0.0, -0.022),
        scale=(0.75, 1.0, 0.85),
        col=col_vehicle,
        mat=mat_skin,
        segs=16,
        rings=12,
        world_matrix=M_face,
    )

    # Hair cap (sculpted ONLY on top/back crown so it NEVER covers forehead or chin!)
    bm_hcap = bmesh.new()
    bmesh.ops.create_uvsphere(bm_hcap, u_segments=40, v_segments=28, radius=0.346)
    for v in bm_hcap.verts:
        v.co.x *= 0.93
        v.co.y *= 1.03
        v.co.z *= 0.99
        hairline_z = 0.145 - 0.28 * max(0.0, v.co.x)
        if (v.co.x > -0.06 and v.co.z < hairline_z) or v.co.z < -0.06:
            v.co.x = min(v.co.x, 0.12)
            v.co.y *= 0.72
            v.co.z = max(v.co.z, -0.18)
    bmesh.ops.recalc_face_normals(bm_hcap, faces=bm_hcap.faces)
    hcap_obj = make_mesh_object("Astronaut | hair cap", bm_hcap, col_vehicle, mat_hair, M_face)
    add_subsurf(hcap_obj, 1, 1)

    # Sculpted sweeping bangs across forehead (sitting nicely above eyes)
    bangs_specs = [
        ("0", Vector((0.15, -0.18, 0.27)), Vector((0.27, -0.05, 0.24)), Vector((0.30, 0.07, 0.17)), Vector((0.26, 0.16, 0.11)), 0.068, 0.074, 0.018),
        ("1", Vector((0.14, -0.24, 0.22)), Vector((0.25, -0.17, 0.17)), Vector((0.27, -0.07, 0.13)), Vector((0.24, 0.00, 0.11)), 0.060, 0.062, 0.015),
        ("2", Vector((0.13, 0.08, 0.28)), Vector((0.23, 0.18, 0.23)), Vector((0.25, 0.24, 0.15)), Vector((0.20, 0.28, 0.07)), 0.062, 0.064, 0.016),
        ("3", Vector((0.08, -0.29, 0.15)), Vector((0.17, -0.32, 0.09)), Vector((0.19, -0.31, 0.02)), Vector((0.15, -0.28, -0.04)), 0.052, 0.048, 0.014),
    ]
    for b_id, p0, p1, p2, p3, r0, rm, r1 in bangs_specs:
        b_curve = sample_bezier(p0, p1, p2, p3, steps=12)
        b_pts = [
            (p.x, p.y, p.z, r0 * (1 - idx / (len(b_curve) - 1)) + rm * math.sin(math.pi * idx / (len(b_curve) - 1)) * 0.55 + r1 * (idx / (len(b_curve) - 1)))
            for idx, p in enumerate(b_curve)
        ]
        b_obj = build_tube(f"Astronaut | hair bang {b_id}", b_pts, col_vehicle, mat_hair, segments=16, world_matrix=M_face)
        add_subsurf(b_obj, 1, 1)

    # Larger expressive chibi eyes + white highlights + soft cheek blush
    for side_s, lbl in ((-1, "R"), (1, "L")):
        eye_y = side_s * 0.106
        eye_z = 0.018
        ex = 0.92 * math.sqrt(max(0.01, 0.335**2 - (eye_y / 1.02)**2 - (eye_z / 0.98)**2))
        yaw_e = side_s * math.radians(17.0)
        add_uv_sphere(
            f"Astronaut | eye {lbl}",
            radius=0.050,
            loc=(ex - 0.008, eye_y, eye_z),
            scale=(0.45, 0.72, 1.15),
            col=col_vehicle,
            mat=mat_eye_dark,
            segs=20,
            rings=14,
            rot_euler=(0.0, 0.0, yaw_e),
            world_matrix=M_face,
        )
        add_uv_sphere(
            f"Astronaut | eye highlight {lbl}",
            radius=0.014,
            loc=(ex + 0.010, eye_y - 0.012, eye_z + 0.022),
            scale=(0.6, 0.85, 0.95),
            col=col_vehicle,
            mat=mat_eye_shine,
            segs=12,
            rings=8,
            world_matrix=M_face,
        )

        by = side_s * 0.175
        bz = -0.052
        bx = 0.92 * math.sqrt(max(0.01, 0.335**2 - (by / 1.02)**2 - (bz / 0.98)**2))
        add_uv_sphere(
            f"Astronaut | blush {lbl}",
            radius=0.048,
            loc=(bx - 0.010, by, bz),
            scale=(0.35, 1.05, 0.68),
            col=col_vehicle,
            mat=mat_blush,
            segs=18,
            rings=12,
            rot_euler=(0.0, math.radians(8.0), side_s * math.radians(28.0)),
            world_matrix=M_face,
        )

    # Open D-shaped Smile sitting inside the carved mouth recess
    bm_m = bmesh.new()
    perim = []
    for i in range(9):
        t = -1.0 + 2.0 * (i / 8.0)
        perim.append((t * mouth_w * 0.92, z_top - 0.008 * (1.0 - t * t)))
    for i in range(1, 20):
        ang = math.pi * (i / 20.0)
        perim.append((mouth_w * 0.92 * math.cos(ang), z_top - mouth_h * 0.92 * math.sin(ang)))

    front_ring = []
    back_ring = []
    for y, z in perim:
        x_surf = 0.92 * math.sqrt(max(0.01, 0.335**2 - (y / 1.02)**2 - (z / 0.98)**2))
        front_ring.append(bm_m.verts.new((x_surf - 0.002, y, z)))
        back_ring.append(bm_m.verts.new((x_surf - 0.020, y * 0.88, z)))

    n_p = len(perim)
    for i in range(n_p):
        inext = (i + 1) % n_p
        bm_m.faces.new((front_ring[i], back_ring[i], back_ring[inext], front_ring[inext]))
    v_center = bm_m.verts.new((0.280, 0.0, z_top - mouth_h * 0.44))
    for i in range(n_p):
        inext = (i + 1) % n_p
        bm_m.faces.new((back_ring[i], v_center, back_ring[inext]))
    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    make_mesh_object("Astronaut | smile cavity", bm_m, col_vehicle, mat_mouth_inner, M_face)

    # Upper teeth arc bar
    bm_tb = bmesh.new()
    bmesh.ops.create_cube(bm_tb, size=1.0)
    for v in bm_tb.verts:
        v.co.x *= 0.018
        v.co.y *= (mouth_w * 1.50)
        v.co.z *= 0.018
    bmesh.ops.bevel(bm_tb, geom=list(bm_tb.edges), offset=0.004, segments=2, affect="EDGES", clamp_overlap=True)
    for v in bm_tb.verts:
        v.co.x -= (v.co.y ** 2) * 1.45
        v.co.x += 0.289
        v.co.z += (z_top - 0.015)
    bmesh.ops.recalc_face_normals(bm_tb, faces=bm_tb.faces)
    make_mesh_object("Astronaut | smile teeth", bm_tb, col_vehicle, mat_teeth, M_face)

    # Pink tongue nestled at bottom of D-mouth
    add_uv_sphere(
        "Astronaut | smile tongue",
        radius=0.054,
        loc=(0.280, 0.0, z_top - mouth_h * 0.66),
        scale=(0.45, 1.30, 0.72),
        col=col_vehicle,
        mat=mat_tongue,
        segs=20,
        rings=12,
        world_matrix=M_face,
    )

    # -----------------------------------------------------------------------
    # 7. BAKE MODIFIERS
    # -----------------------------------------------------------------------
    if bake_modifiers:
        bpy.context.view_layer.update()
        for obj in list(col_vehicle.objects):
            apply_modifiers(obj)
            set_smooth(obj)

    return {
        "collection": col_vehicle.name,
        "object_count": len(col_vehicle.objects),
        "base_object_count": base_count,
        "total_tris": sum(
            sum(len(p.vertices) - 2 for p in o.data.polygons)
            for o in list(col_vehicle.objects) + list(col_base.objects)
            if o.type == "MESH" and o.data
        ),
    }


if __name__ == "__main__":
    result = build_rocket_modern(bake_modifiers=True)
