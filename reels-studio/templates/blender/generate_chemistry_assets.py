"""Headless lightweight Blender 4.x 3D chemistry asset generator.

Run with:
  blender --background --python reels-studio/templates/blender/generate_chemistry_assets.py -- \
      --asset h2o --output reels-studio/build/3d/h2o.png --glb reels-studio/build/3d/h2o.glb

Uses CPU Cycles at low sample count so it works reliably in headless cloud VMs
and GitHub Actions runners with zero GPU and no X11 display server.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    ap = argparse.ArgumentParser()
    ap.add_argument("--asset", choices=["h2o", "beaker", "atom"], default="h2o")
    ap.add_argument("--output", required=True, help="Output transparent PNG path")
    ap.add_argument("--glb", help="Optional glTF (.glb) export path")
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--samples", type=int, default=16)
    return ap.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_material(name: str, rgba: tuple, roughness: float = 0.25, metallic: float = 0.1):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def add_sphere(name, location, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def add_bond(name, p1, p2, radius, mat):
    import mathutils

    v1 = mathutils.Vector(p1)
    v2 = mathutils.Vector(p2)
    diff = v2 - v1
    mid = (v1 + v2) / 2.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=diff.length, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = diff.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    return obj


def build_h2o():
    oxygen_mat = make_material("Oxygen", (0.95, 0.35, 0.32, 1.0), roughness=0.22)
    hydrogen_mat = make_material("Hydrogen", (0.92, 0.96, 1.0, 1.0), roughness=0.28)
    bond_mat = make_material("Bond", (0.33, 0.78, 0.85, 1.0), roughness=0.35, metallic=0.2)

    o_pos = (0.0, 0.0, 0.25)
    angle = math.radians(104.5 / 2.0)
    dist = 1.15
    h1_pos = (-dist * math.sin(angle), 0.0, 0.25 - dist * math.cos(angle))
    h2_pos = (dist * math.sin(angle), 0.0, 0.25 - dist * math.cos(angle))

    add_sphere("Oxygen", o_pos, 0.62, oxygen_mat)
    add_sphere("Hydrogen_1", h1_pos, 0.36, hydrogen_mat)
    add_sphere("Hydrogen_2", h2_pos, 0.36, hydrogen_mat)
    add_bond("Bond_1", o_pos, h1_pos, 0.13, bond_mat)
    add_bond("Bond_2", o_pos, h2_pos, 0.13, bond_mat)


def build_beaker():
    glass_mat = make_material("BeakerShell", (0.82, 0.93, 1.0, 1.0), roughness=0.12, metallic=0.05)
    liquid_mat = make_material("CyanLiquid", (0.20, 0.78, 0.86, 1.0), roughness=0.18)
    rim_mat = make_material("GoldRim", (0.96, 0.77, 0.32, 1.0), roughness=0.3, metallic=0.7)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.82, depth=1.7, location=(0, 0, 0))
    body = bpy.context.active_object
    body.name = "BeakerBody"
    body.data.materials.append(glass_mat)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.76, depth=0.95, location=(0, 0, -0.34))
    liq = bpy.context.active_object
    liq.name = "Liquid"
    liq.data.materials.append(liquid_mat)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.84, minor_radius=0.07, location=(0, 0, 0.86))
    rim = bpy.context.active_object
    rim.name = "Rim"
    rim.data.materials.append(rim_mat)


def build_atom():
    core_mat = make_material("Nucleus", (0.96, 0.77, 0.32, 1.0), roughness=0.25)
    ring_mat = make_material("Orbit", (0.33, 0.78, 0.85, 1.0), roughness=0.3, metallic=0.4)
    electron_mat = make_material("Electron", (0.61, 0.51, 0.84, 1.0), roughness=0.2)

    add_sphere("Nucleus", (0, 0, 0), 0.36, core_mat)
    for i, rot in enumerate([(0.6, 0.2, 0.0), (-0.6, 0.3, 0.7), (1.1, -0.4, 0.3)]):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.1, minor_radius=0.04, rotation=rot)
        tor = bpy.context.active_object
        tor.name = f"Orbit_{i+1}"
        tor.data.materials.append(ring_mat)
    add_sphere("Electron_1", (1.05, 0.0, 0.3), 0.14, electron_mat)
    add_sphere("Electron_2", (-0.85, 0.55, -0.25), 0.14, electron_mat)


def setup_camera_and_light(size: int, samples: int):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"

    bpy.ops.object.camera_add(location=(0.0, -4.4, 1.15), rotation=(math.radians(75), 0.0, 0.0))
    scene.camera = bpy.context.active_object

    bpy.ops.object.light_add(type="AREA", location=(2.6, -2.8, 3.2))
    key = bpy.context.active_object
    key.data.energy = 260
    key.data.size = 2.5

    bpy.ops.object.light_add(type="AREA", location=(-2.4, -1.8, 1.2))
    fill = bpy.context.active_object
    fill.data.energy = 90
    fill.data.color = (0.65, 0.85, 1.0)


def main():
    args = parse_args()
    clear_scene()
    if args.asset == "h2o":
        build_h2o()
    elif args.asset == "beaker":
        build_beaker()
    else:
        build_atom()
    setup_camera_and_light(args.size, args.samples)

    out_png = Path(args.output).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered Blender 3D asset PNG: {out_png}")

    if args.glb:
        out_glb = Path(args.glb).resolve()
        out_glb.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out_glb), export_format="GLB")
        print(f"Exported Blender 3D asset GLB: {out_glb}")


if __name__ == "__main__":
    main()
