"""Headless Blender 5.2 LTS Cycles renderer for JSP-000007 Poincaré Conjecture exposition.

Outputs:
  figures/fig1_hopf_s3.png ... figures/fig6_lean_crystal_tower.png  (1920x1080)
  build/media/plates/*.png  (copies for lemo-opuscar staging)
  build/media/surgery_seq/f_0001.jpg ... f_0072.jpg (1280x720 smooth 3D surgery animation)
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

EXPO_ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = EXPO_ROOT / "figures"
PLATE_DIR = EXPO_ROOT / "build" / "media" / "plates"
SEQ_DIR = EXPO_ROOT / "build" / "media" / "surgery_seq"


def reset_scene() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 16
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("ObservatoryWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.012, 0.022, 0.055, 1.0)
    bg.inputs["Strength"].default_value = 1.15
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return scene


def setup_studio_lights(scene: bpy.types.Scene) -> None:
    def add_area(name: str, loc, target, energy: float, size: float, color):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        obj = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(obj)
        obj.location = Vector(loc)
        direction = Vector(target) - obj.location
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return obj

    add_area("KeyLight", (6.5, -5.5, 5.5), (0, 0, 0), 550.0, 4.5, (0.95, 0.97, 1.0))
    add_area("RimCyan", (-6.0, 5.0, 4.0), (0, 0, 0), 420.0, 4.0, (0.35, 0.85, 1.0))
    add_area("WarmAmber", (0.5, 6.0, -1.8), (0, 0, 0), 220.0, 5.0, (1.0, 0.68, 0.30))
    add_area("FillBottom", (-2.0, -6.0, -2.0), (0, 0, 0), 150.0, 6.0, (0.45, 0.62, 0.95))


def setup_camera(scene: bpy.types.Scene, loc, target, lens: float = 42.0):
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = lens
    cam_data.clip_end = 200.0
    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    return cam_obj


def make_material(
    name: str,
    base_color=(0.12, 0.45, 0.95, 1.0),
    roughness: float = 0.12,
    metallic: float = 0.0,
    transmission: float = 0.0,
    ior: float = 1.48,
    emission_color=None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = transmission
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Alpha"].default_value = alpha
    if emission_color is not None and emission_strength > 0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission_color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_fresnel_glass_mat(name: str, core_col, rim_col, rim_strength: float = 3.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = core_col
    bsdf.inputs["Roughness"].default_value = 0.09
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.82
    bsdf.inputs["IOR"].default_value = 1.46
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.95
    ramp.color_ramp.elements[1].color = rim_col
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = rim_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_tube_curve(scene, name: str, pts, radius: float, mat, cyclic: bool = True):
    curve_data = bpy.data.curves.new(name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 6
    curve_data.resolution_u = 16
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for idx, p in enumerate(pts):
        spline.points[idx].co = (p[0], p[1], p[2], 1.0)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, curve_data)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_surface_mesh(scene, name: str, verts, faces, mat, smooth: bool = True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    obj.data.materials.append(mat)
    return obj


def add_backdrop_grid(scene):
    # No-op: float manifolds cleanly in smooth observatory world backdrop without horizon seam
    return None


def smooth_obj(obj):
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def render_to(scene, path: Path, width: int = 1920, height: int = 1080, samples: int = 40, fmt: str = "PNG"):
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.cycles.samples = samples
    scene.render.image_settings.file_format = fmt
    if fmt == "JPEG":
        scene.render.image_settings.quality = 94
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------------------
# Figure 1: Hopf Fibration of S^3 (Stereographic projection of linked fibers)
# ---------------------------------------------------------------------------
def build_fig1_hopf():
    scene = reset_scene()
    setup_studio_lights(scene)
    setup_camera(scene, (0.0, -9.8, 2.7), (0.0, 0.0, 0.0), lens=44.0)
    add_backdrop_grid(scene)

    mat_gold = make_material(
        "HopfGold",
        base_color=(1.0, 0.72, 0.22, 1.0),
        roughness=0.14,
        metallic=0.75,
        emission_color=(1.0, 0.65, 0.18, 1.0),
        emission_strength=1.55,
    )
    mat_cyan = make_material(
        "HopfCyan",
        base_color=(0.25, 0.85, 1.0, 1.0),
        roughness=0.16,
        metallic=0.5,
        emission_color=(0.22, 0.80, 1.0, 1.0),
        emission_strength=1.20,
    )
    mat_core = make_fresnel_glass_mat(
        "HopfCoreGlass",
        (0.08, 0.24, 0.65, 1.0),
        (0.28, 0.78, 1.0, 1.0),
        rim_strength=2.2,
    )

    # Central glowing S^1 core sphere
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=0.42, location=(0, 0, 0))
    core = smooth_obj(bpy.context.active_object)
    core.data.materials.append(mat_core)

    def hopf_fiber(eta: float, phi: float, n_pts: int = 240, scale: float = 0.92):
        pts = []
        for k in range(n_pts):
            xi = 2.0 * math.pi * k / n_pts
            # S^3 point (z1, z2) = (e^{i xi} sin eta, e^{i(xi+phi)} cos eta)
            x1 = math.sin(eta) * math.cos(xi)
            x2 = math.sin(eta) * math.sin(xi)
            x3 = math.cos(eta) * math.cos(xi + phi)
            x4 = math.cos(eta) * math.sin(xi + phi)
            denom = 1.0 - x4
            pts.append((scale * x1 / denom, scale * x2 / denom, scale * x3 / denom))
        return pts

    tori_specs = [
        (0.72, 14, mat_gold, 0.022),
        (0.96, 16, mat_cyan, 0.020),
        (1.18, 12, mat_gold, 0.018),
    ]
    for t_idx, (eta, n_fib, mat, rad) in enumerate(tori_specs):
        for j in range(n_fib):
            phi = 2.0 * math.pi * j / n_fib + 0.2 * t_idx
            pts = hopf_fiber(eta, phi, n_pts=240, scale=0.92)
            obj = add_tube_curve(scene, f"Hopf_{t_idx}_{j}", pts, rad, mat, cyclic=True)
            obj.rotation_euler = (0.35, 0.12, 0.0)

    render_to(scene, FIG_DIR / "fig1_hopf_s3.png", samples=44)


# ---------------------------------------------------------------------------
# Figure 2: Lasso Test (Simply Connected S^2 vs Non-Simply-Connected Torus T^2)
# ---------------------------------------------------------------------------
def build_fig2_lasso():
    scene = reset_scene()
    setup_studio_lights(scene)
    setup_camera(scene, (0.0, -9.4, 2.3), (0.0, 0.0, 0.0), lens=44.0)
    add_backdrop_grid(scene)

    glass_s2 = make_fresnel_glass_mat(
        "SphereGlass", (0.10, 0.42, 0.95, 1.0), (0.32, 0.90, 1.0, 1.0), rim_strength=2.8
    )
    glass_t2 = make_fresnel_glass_mat(
        "TorusGlass", (0.14, 0.25, 0.72, 1.0), (0.95, 0.55, 0.25, 1.0), rim_strength=2.4
    )
    gold_loop = make_material(
        "GoldLasso",
        base_color=(1.0, 0.78, 0.20, 1.0),
        roughness=0.12,
        metallic=0.6,
        emission_color=(1.0, 0.72, 0.15, 1.0),
        emission_strength=3.6,
    )
    amber_pin = make_material(
        "AmberPoint",
        base_color=(1.0, 0.85, 0.35, 1.0),
        emission_color=(1.0, 0.82, 0.28, 1.0),
        emission_strength=5.5,
    )

    # Left: Crystal Sphere S^2 at x = -2.15 with shrinking golden loops converging to north pole
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1.35, location=(-2.15, 0.0, 0.0))
    s2 = smooth_obj(bpy.context.active_object)
    s2.data.materials.append(glass_s2)

    for k, (lat_deg, rad, alpha_mat) in enumerate([(22, 0.030, gold_loop), (50, 0.025, gold_loop), (74, 0.020, gold_loop)]):
        lat = math.radians(lat_deg)
        r_ring = 1.375 * math.cos(lat)
        z_ring = 1.375 * math.sin(lat)
        pts = [(-2.15 + r_ring * math.cos(2 * math.pi * i / 128), r_ring * math.sin(2 * math.pi * i / 128), z_ring) for i in range(128)]
        add_tube_curve(scene, f"S2_Loop_{k}", pts, rad, alpha_mat, cyclic=True)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.075, location=(-2.15, 0.0, 1.375))
    smooth_obj(bpy.context.active_object).data.materials.append(amber_pin)

    # Right: Crystal Torus T^2 at x = +2.15 with tight poloidal (gold) & longitudinal (cyan) locked loops
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96, minor_segments=48, major_radius=1.18, minor_radius=0.48, location=(2.15, 0.0, 0.0)
    )
    t2 = smooth_obj(bpy.context.active_object)
    t2.rotation_euler = (math.radians(58), math.radians(-12), 0.0)
    t2.data.materials.append(glass_t2)

    cyan_loop = make_material(
        "CyanLasso",
        base_color=(0.20, 0.90, 1.0, 1.0),
        roughness=0.12,
        metallic=0.5,
        emission_color=(0.18, 0.88, 1.0, 1.0),
        emission_strength=3.6,
    )

    rot_m = Matrix.Rotation(math.radians(58), 3, "X") @ Matrix.Rotation(math.radians(-12), 3, "Y")
    phi0 = math.radians(28)
    pts_pol = []
    for i in range(128):
        th = 2.0 * math.pi * i / 128
        r_local = 1.18 + 0.496 * math.cos(th)
        local = Vector((r_local * math.cos(phi0), r_local * math.sin(phi0), 0.496 * math.sin(th)))
        w = rot_m @ local + Vector((2.15, 0.0, 0.0))
        pts_pol.append((w.x, w.y, w.z))
    add_tube_curve(scene, "T2_PoloidalLoop", pts_pol, 0.030, gold_loop, cyclic=True)

    theta_ridge = math.radians(135)
    r_tor = 1.18 + 0.496 * math.cos(theta_ridge)
    z_tor = 0.496 * math.sin(theta_ridge)
    pts_tor = []
    for i in range(128):
        ph = 2.0 * math.pi * i / 128
        local = Vector((r_tor * math.cos(ph), r_tor * math.sin(ph), z_tor))
        w = rot_m @ local + Vector((2.15, 0.0, 0.0))
        pts_tor.append((w.x, w.y, w.z))
    add_tube_curve(scene, "T2_ThroatLoop", pts_tor, 0.030, cyan_loop, cyclic=True)

    render_to(scene, FIG_DIR / "fig2_lasso_test.png", samples=44)


# ---------------------------------------------------------------------------
# Figure 3: Ricci Flow Curvature-Driven Smoothing (3 stages left -> right)
# ---------------------------------------------------------------------------
def build_bumpy_sphere(scene, name: str, center_x: float, bump_amp: float, mat_with_vcol):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=48, radius=1.12)
    color_layer = bm.loops.layers.color.new("Col")

    for v in bm.verts:
        n = v.co.normalized()
        theta = math.acos(max(-1.0, min(1.0, n.z)))
        phi = math.atan2(n.y, n.x)
        # C-infinity smooth real spherical harmonics rotated toward camera
        st = math.sin(theta)
        ct = math.cos(theta)
        p = phi + 0.55
        h = (
            0.55 * (st ** 2) * ct * math.cos(2 * p)
            - 0.45 * (st ** 3) * math.sin(3 * p)
            + 0.30 * (st ** 2) * math.cos(2 * p + 0.4)
            + 0.25 * 0.5 * (3.0 * ct * ct - 1.0)
        )
        r = 1.12 * (1.0 + bump_amp * h)
        v.co = n * r

    # Compute vertex colors by radial deviation (proxy for scalar curvature hot/cold)
    amp_scale = (bump_amp / 0.42) if bump_amp > 0 else 0.0
    for f in bm.faces:
        for loop in f.loops:
            n = loop.vert.co.normalized()
            theta = math.acos(max(-1.0, min(1.0, n.z)))
            phi = math.atan2(n.y, n.x)
            st = math.sin(theta)
            ct = math.cos(theta)
            p = phi + 0.55
            h = (
                0.55 * (st ** 2) * ct * math.cos(2 * p)
                - 0.45 * (st ** 3) * math.sin(3 * p)
                + 0.30 * (st ** 2) * math.cos(2 * p + 0.4)
                + 0.25 * 0.5 * (3.0 * ct * ct - 1.0)
            )
            # Map h -> vivid cyan (negative saddle) to sapphire (neutral) to molten amber (positive bump)
            if h >= 0.0:
                u = (min(1.0, h / 0.48) ** 0.75) * amp_scale
                col = (0.06 + 0.94 * u, 0.24 + 0.18 * u, 0.72 - 0.69 * u, 1.0)
            else:
                u = (min(1.0, -h / 0.55) ** 0.75) * amp_scale
                col = (0.06 - 0.04 * u, 0.24 + 0.64 * u, 0.72 + 0.24 * u, 1.0)
            loop[color_layer] = col

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = (center_x, 0.0, 0.0)
    obj.data.materials.append(mat_with_vcol)
    return obj


def make_vcol_curvature_mat(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.32
    bsdf.inputs["IOR"].default_value = 1.44
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vc.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.65
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_fig3_ricci():
    scene = reset_scene()
    setup_studio_lights(scene)
    setup_camera(scene, (0.0, -11.4, 2.2), (0.0, 0.0, 0.0), lens=44.0)
    add_backdrop_grid(scene)

    mat_curv = make_vcol_curvature_mat("RicciCurv")
    build_bumpy_sphere(scene, "Stage0_Bumpy", -2.85, 0.42, mat_curv)
    build_bumpy_sphere(scene, "Stage1_Mid", 0.0, 0.16, mat_curv)
    build_bumpy_sphere(scene, "Stage2_Round", 2.85, 0.0, mat_curv)

    render_to(scene, FIG_DIR / "fig3_ricci_smoothing.png", samples=44)


# ---------------------------------------------------------------------------
# Parametric Dumbbell + Surgery Mesh Builder (used for Fig 4, Fig 5, & 72f seq)
# ---------------------------------------------------------------------------
def build_dumbbell_surface(
    scene,
    name: str,
    neck_radius: float,
    lobe_sep: float,
    lobe_rad: float,
    split_gap: float = 0.0,
    cap_roundness: float = 1.0,
    n_u: int = 96,
    n_v: int = 44,
    mat=None,
):
    """Build either single connected dumbbell (split_gap == 0) or two capped lobes (split_gap > 0)."""
    bm = bmesh.new()
    color_layer = bm.loops.layers.color.new("Col")

    def add_half_lobe(sign_x: float, x_shift: float):
        # Parameterize u in [-1, 1] along lobe + neck profile
        rings = []
        # Outer cap from x = sign_x*(lobe_sep + lobe_rad) inward to cut plane near origin
        steps = 48
        for iu in range(steps + 1):
            s = iu / steps  # 0 at outer pole, 1 at inner neck/cap tip
            if split_gap <= 0.001:
                # Connected half: u goes from outer pole (x = sign_x*(lobe_sep+lobe_rad)) to x = 0
                x_max = lobe_sep + lobe_rad
                x_abs = x_max * (1.0 - s)
                # Smooth blend between sphere centered at lobe_sep and thin waist at x=0
                dx = x_abs - lobe_sep
                r_sphere = math.sqrt(max(0.0, lobe_rad * lobe_rad - dx * dx)) if abs(dx) < lobe_rad else 0.0
                # Smooth neck envelope
                t_waist = math.exp(-((x_abs / max(0.35, lobe_sep * 0.55)) ** 2.4))
                r = max(0.015 if iu > 0 else 0.0, r_sphere * (1.0 - t_waist) + neck_radius * t_waist)
                if iu == 0:
                    r = 0.002
            else:
                # Separated post-surgery capped sphere moving smoothly toward round sphere!
                # Interpolate from elongated capped teardrop to pure sphere of radius lobe_rad
                th = math.pi * s  # 0 (outer pole) -> pi (inner healed cap pole)
                elong = 1.0 + 0.35 * (1.0 - cap_roundness) * (0.5 - 0.5 * math.cos(th))
                x_local = lobe_rad * math.cos(th) * elong
                r_local = lobe_rad * math.sin(th)
                if iu == 0 or iu == steps:
                    r_local = 0.002
                x_abs = (lobe_sep + x_shift) + lobe_rad * math.cos(th) * (1.0 if th < math.pi * 0.5 else elong)
                r = r_local

            x = sign_x * x_abs
            ring = []
            for iv in range(n_v):
                ph = 2.0 * math.pi * iv / n_v
                v = bm.verts.new((x, r * math.cos(ph), r * math.sin(ph)))
                ring.append(v)
            rings.append((ring, x_abs, r))

        for iu in range(len(rings) - 1):
            r0 = rings[iu][0]
            r1 = rings[iu + 1][0]
            for iv in range(n_v):
                nv = (iv + 1) % n_v
                bm.faces.new((r0[iv], r0[nv], r1[nv], r1[iv]))

    if split_gap <= 0.001:
        # Single unified C-infinity smooth parametric dumbbell across x in [-(lobe_sep+lobe_rad), +(lobe_sep+lobe_rad)]
        total_steps = n_u
        L = lobe_sep + lobe_rad
        rings = []
        for iu in range(total_steps + 1):
            th = math.pi * (iu / total_steps)  # 0 -> pi
            x = -L * math.cos(th)
            base_r = lobe_rad * math.sin(th)
            neck_ratio = max(0.06, neck_radius / max(0.2, lobe_rad))
            waist = 1.0 - (1.0 - neck_ratio) * math.exp(-((abs(x) / max(0.55, lobe_sep * 0.62)) ** 2.2))
            lobe_bulge = 1.0 + 0.38 * math.exp(-(((abs(x) - lobe_sep) / (lobe_rad * 0.80)) ** 2))
            r = max(0.002 if (iu == 0 or iu == total_steps) else 0.02, base_r * waist * lobe_bulge)
            ring = []
            for iv in range(n_v):
                ph = 2.0 * math.pi * iv / n_v
                ring.append(bm.verts.new((x, r * math.cos(ph), r * math.sin(ph))))
            rings.append((ring, waist))
        for iu in range(len(rings) - 1):
            r0 = rings[iu][0]
            r1 = rings[iu + 1][0]
            for iv in range(n_v):
                nv = (iv + 1) % n_v
                bm.faces.new((r0[iv], r0[nv], r1[nv], r1[iv]))
    else:
        add_half_lobe(-1.0, split_gap)
        add_half_lobe(1.0, split_gap)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Colorize based on proximity to high-curvature neck / freshly glued inner surgery cap
    ax_cap = max(0.0, lobe_sep + split_gap - lobe_rad)
    for f in bm.faces:
        for loop in f.loops:
            ax = abs(loop.vert.co.x)
            if split_gap <= 0.001:
                heat = math.exp(-((ax / 0.85) ** 2)) * max(0.25, 1.0 - neck_radius)
            else:
                heat = max(0.0, 1.0 - cap_roundness) * math.exp(-(((ax - ax_cap) / 0.55) ** 2))
            # Sapphire blue -> molten amber-gold
            r_c = 0.12 + 0.88 * heat
            g_c = 0.45 + 0.30 * heat
            b_c = 0.95 - 0.82 * heat
            loop[color_layer] = (r_c, g_c, b_c, 1.0)

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def make_dumbbell_vcol_mat(name: str, emit_scale: float = 1.65):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.10
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.65
    bsdf.inputs["IOR"].default_value = 1.45
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vc.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_scale
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_fig4_surgery():
    scene = reset_scene()
    setup_studio_lights(scene)
    setup_camera(scene, (0.0, -8.4, 1.9), (0.0, 0.0, 0.0), lens=44.0)
    add_backdrop_grid(scene)

    mat = make_dumbbell_vcol_mat("SurgeryMat", emit_scale=1.9)
    build_dumbbell_surface(scene, "NeckPinchDumbbell", neck_radius=0.14, lobe_sep=1.75, lobe_rad=1.22, split_gap=0.0, mat=mat)

    # Subtle glowing surgical cut ring around neck x = +/-0.42
    cut_mat = make_material(
        "SurgicalRing",
        base_color=(0.35, 0.95, 1.0, 1.0),
        emission_color=(0.30, 0.95, 1.0, 1.0),
        emission_strength=4.5,
    )
    for sx in (-0.42, 0.42):
        pts = [(sx, 0.62 * math.cos(2 * math.pi * i / 64), 0.62 * math.sin(2 * math.pi * i / 64)) for i in range(64)]
        add_tube_curve(scene, f"CutRing_{sx}", pts, 0.022, cut_mat, cyclic=True)

    render_to(scene, FIG_DIR / "fig4_neck_pinch_surgery.png", samples=44)


# ---------------------------------------------------------------------------
# Figure 5: Post-Surgery Finite-Time Extinction (Two shrinking spheres)
# ---------------------------------------------------------------------------
def build_fig5_extinction():
    scene = reset_scene()
    setup_studio_lights(scene)
    setup_camera(scene, (0.0, -9.4, 2.0), (0.0, 0.0, 0.0), lens=44.0)
    add_backdrop_grid(scene)

    glass_left = make_fresnel_glass_mat("ExtLeft", (0.12, 0.45, 0.95, 1.0), (0.35, 0.90, 1.0, 1.0), rim_strength=3.0)
    glass_right = make_fresnel_glass_mat("ExtRight", (0.12, 0.45, 0.95, 1.0), (1.0, 0.72, 0.25, 1.0), rim_strength=3.0)
    ring_mat = make_material(
        "HaloRing",
        base_color=(1.0, 0.78, 0.30, 1.0),
        emission_color=(1.0, 0.75, 0.25, 1.0),
        emission_strength=3.0,
    )

    # Concentric shrinking ghosts showing finite-time extinction
    for idx, (cx, mat) in enumerate([(-1.90, glass_left), (1.90, glass_right)]):
        for r_idx, rad in enumerate([1.22, 0.72, 0.26]):
            if r_idx == 0:
                pts = [(cx + rad * math.cos(2 * math.pi * i / 80), rad * math.sin(2 * math.pi * i / 80), 0.0) for i in range(80)]
                add_tube_curve(scene, f"OuterGhost_{idx}", pts, 0.016, ring_mat, cyclic=True)
            else:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=rad, location=(cx, 0.0, 0.0))
                obj = smooth_obj(bpy.context.active_object)
                obj.data.materials.append(mat if r_idx == 1 else ring_mat)

    render_to(scene, FIG_DIR / "fig5_extinction_spheres.png", samples=44)


# ---------------------------------------------------------------------------
# Figure 6: Crystalline Lean 4 Proof Tower (28,773-file formalization)
# ---------------------------------------------------------------------------
def build_fig6_lean_tower():
    scene = reset_scene()
    setup_studio_lights(scene)
    setup_camera(scene, (5.6, -8.2, 3.0), (0.0, 0.0, 0.10), lens=42.0)
    add_backdrop_grid(scene)

    glass_tier = make_fresnel_glass_mat("TowerGlass", (0.08, 0.28, 0.75, 1.0), (0.30, 0.85, 1.0, 1.0), rim_strength=2.2)
    gold_apex = make_material(
        "ApexGold",
        base_color=(1.0, 0.78, 0.22, 1.0),
        roughness=0.08,
        metallic=0.3,
        transmission=0.5,
        emission_color=(1.0, 0.74, 0.20, 1.0),
        emission_strength=3.4,
    )
    beam_mat = make_material(
        "LogicBeam",
        base_color=(0.35, 0.92, 1.0, 1.0),
        emission_color=(0.30, 0.90, 1.0, 1.0),
        emission_strength=3.2,
    )

    tiers = [
        (0, -1.65, 2.55, 0.34),  # Analysis / Sobolev / Spectral / Elliptic
        (1, -0.95, 2.05, 0.34),  # Comparison / Metric / Collapse
        (2, -0.25, 1.60, 0.34),  # Moise PL Smoothing / ThreeManifold
        (3, 0.45, 1.20, 0.34),   # Ricci Flow + Surgery + Extinction
    ]
    for idx, z, size, h in tiers:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, z))
        b = smooth_obj(bpy.context.active_object)
        b.scale = (size, size, h)
        b.rotation_euler = (0.0, 0.0, math.radians(15 * idx))
        bpy.ops.object.modifier_add(type="BEVEL")
        b.modifiers["Bevel"].width = 0.04
        b.modifiers["Bevel"].segments = 3
        b.data.materials.append(glass_tier)

    # Vertical ascending glowing helical filaments from base corners to apex
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        pts = []
        for s_idx in range(33):
            s = s_idx / 32.0
            r_cur = 1.65 * ((1.0 - s) ** 0.85)
            a_cur = ang + 0.75 * s
            z_cur = -1.75 + 3.40 * s
            pts.append((r_cur * math.cos(a_cur), r_cur * math.sin(a_cur), z_cur))
        add_tube_curve(scene, f"Beam_{k}", pts, 0.025, beam_mat, cyclic=False)

    # Radiant octahedron apex theorem crystal (poincare_conjecture)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.62, location=(0.0, 0.0, 1.65))
    apex = bpy.context.active_object
    apex.data.materials.append(gold_apex)

    render_to(scene, FIG_DIR / "fig6_lean_crystal_tower.png", samples=44)


# ---------------------------------------------------------------------------
# 72-Frame Animated 3D Surgery Sequence (1280x720, samples=18, denoised)
# ---------------------------------------------------------------------------
def build_surgery_sequence():
    SEQ_DIR.mkdir(parents=True, exist_ok=True)
    n_frames = 72
    scene = reset_scene()
    setup_studio_lights(scene)
    cam = setup_camera(scene, (0.0, -9.2, 1.9), (0.0, 0.0, 0.0), lens=44.0)
    add_backdrop_grid(scene)
    mat = make_dumbbell_vcol_mat("SeqSurgeryMat", emit_scale=1.95)
    cut_mat = make_material(
        "SeqCutGlow",
        base_color=(0.30, 0.95, 1.0, 1.0),
        emission_color=(0.30, 0.95, 1.0, 1.0),
        emission_strength=4.5,
    )

    for frame in range(1, n_frames + 1):
        # Smooth camera drift
        ang = math.radians(-8.0 + 16.0 * (frame - 1) / (n_frames - 1))
        cam.location = Vector((9.2 * math.sin(ang), -9.2 * math.cos(ang), 1.90))
        cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()

        # Clear previous dynamic geometry
        for obj in list(scene.collection.objects):
            if obj.name.startswith("Dyn"):
                bpy.data.objects.remove(obj, do_unlink=True)

        p = (frame - 1) / (n_frames - 1)
        if p < 0.40:
            # Phase 1 (frames 1..29): Neck pinches down 0.56 -> 0.11
            t = p / 0.40
            t_ease = t * t * (3 - 2 * t)
            neck_r = 0.56 - 0.45 * t_ease
            build_dumbbell_surface(scene, "DynDumbbell", neck_radius=neck_r, lobe_sep=1.75, lobe_rad=1.22, split_gap=0.0, mat=mat)
            if p > 0.28:
                for sx in (-0.38, 0.38):
                    pts = [(sx, 0.55 * math.cos(2 * math.pi * i / 48), 0.55 * math.sin(2 * math.pi * i / 48)) for i in range(48)]
                    add_tube_curve(scene, f"DynCut_{sx}", pts, 0.020, cut_mat, cyclic=True)
        else:
            # Phase 2 (frames 30..72): Surgery separates lobes, caps round out, and spheres shrink to extinction!
            t = (p - 0.40) / 0.60
            t_ease = t * t * (3 - 2 * t)
            split_gap = 0.15 + 0.55 * t_ease
            cap_round = min(1.0, t * 2.1)
            rad_scale = 1.22 * (1.0 - 0.72 * max(0.0, (t - 0.25) / 0.75))
            build_dumbbell_surface(
                scene,
                "DynDumbbell",
                neck_radius=0.11,
                lobe_sep=1.75,
                lobe_rad=max(0.28, rad_scale),
                split_gap=split_gap,
                cap_roundness=cap_round,
                mat=mat,
            )

        out_jpg = SEQ_DIR / f"f_{frame:04d}.jpg"
        render_to(scene, out_jpg, width=1280, height=720, samples=18, fmt="JPEG")
        if frame % 12 == 0:
            print(f"[SurgerySeq] rendered frame {frame}/{n_frames}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        default="all",
        help="Target subset: 'all', 'figs', 'seq', or comma-separated list from fig1..fig6,seq",
    )
    args = parser.parse_args(argv)

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    PLATE_DIR.mkdir(parents=True, exist_ok=True)

    raw_only = [tok.strip().lower() for tok in args.only.split(",") if tok.strip()]
    targets = set(raw_only)
    if "all" in targets:
        targets = {"fig1", "fig2", "fig3", "fig4", "fig5", "fig6", "seq"}
    elif "figs" in targets:
        targets.discard("figs")
        targets.update({"fig1", "fig2", "fig3", "fig4", "fig5", "fig6"})

    fig_builders = [
        ("fig1", "Figure 1: Hopf Fibration S^3", build_fig1_hopf),
        ("fig2", "Figure 2: Lasso Test S^2 vs T^2", build_fig2_lasso),
        ("fig3", "Figure 3: Ricci Flow Curvature Smoothing", build_fig3_ricci),
        ("fig4", "Figure 4: Neck Pinch & Surgery", build_fig4_surgery),
        ("fig5", "Figure 5: Finite-Time Extinction", build_fig5_extinction),
        ("fig6", "Figure 6: Lean 4 Crystal Proof Tower", build_fig6_lean_tower),
    ]
    for key, label, fn in fig_builders:
        if key in targets:
            print(f"Rendering {label}...")
            fn()

    for png in FIG_DIR.glob("*.png"):
        shutil.copy2(png, PLATE_DIR / png.name)

    if "seq" in targets:
        print("Rendering 72-frame Surgery Sequence...")
        build_surgery_sequence()
    print("All Blender 5.2 Cycles assets rendered successfully.")


if __name__ == "__main__":
    main()
