"""PeteLift gym in Blender. Builds the set, lights, a 9:16 camera, optionally imports Coach Pete,
renders a still and saves the .blend.

Run (via the job runner):  blender gym_scene.py [--pete auto|<file in Downloads>] [--engine eevee|cycles]
                                                [--samples N] [--name gym_test] [--res 1080]
Paths are found relative to this file, so no arguments need spaces.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                         # Documents\petelift-engine
RENDERS = ROOT / "renders"
SCENES = ROOT / "scenes"
DOWNLOADS = Path.home() / "Downloads"


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {"pete": None, "engine": "eevee", "samples": "64", "name": "gym_test", "res": "1080"}
    for i, k in enumerate(a):
        if k.startswith("--") and i + 1 < len(a):
            opt[k[2:]] = a[i + 1]
    return opt


# ------------------------------------------------------------------ materials
def mat(name, color, rough=0.6, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


M = {}


def materials():
    M["rubber"] = mat("Rubber floor", srgb("#141417"), 0.9)
    M["wall"] = mat("Wall paint", srgb("#1f6f7a"), 0.7)
    M["wood"] = mat("Wood panel", srgb("#5a3a24"), 0.55)
    M["steel"] = mat("Steel", srgb("#2b2f3a"), 0.35, 0.9)
    M["chrome"] = mat("Chrome", srgb("#c9ccd2"), 0.15, 1.0)
    M["red"] = mat("Bumper red", srgb("#c7262f"), 0.5)
    M["black"] = mat("Bumper black", srgb("#141416"), 0.6)
    M["pad"] = mat("Bench pad", srgb("#18181b"), 0.45)
    M["panel"] = mat("Light panel", (1, 1, 1), 0.3, emit=srgb("#fff3dd"), strength=6)
    M["sign"] = mat("Sign red", srgb("#ff3b3b"), 0.3, emit=srgb("#ff3b3b"), strength=6)
    M["mirror"] = mat("Mirror", srgb("#d8e2ea"), 0.03, 1.0)


# ------------------------------------------------------------------ primitives
def box(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(m)
    bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new("bevel", "BEVEL")
    bev.width = min(size) * 0.08
    bev.segments = 2
    return o


def cyl(name, loc, r, depth, m, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


# ------------------------------------------------------------------ gym pieces (metres, Z up, camera at -Y)
def barbell(x, y, z, plates=2):
    rot = (0, math.pi / 2, 0)
    cyl("Bar", (x, y, z), 0.014, 2.2, M["chrome"], rot)
    for s in (-1, 1):
        cyl("Sleeve", (x + s * 0.9, y, z), 0.025, 0.4, M["chrome"], rot)
        for i in range(plates):
            cyl("Plate", (x + s * (0.75 + 0.06 * i), y, z), 0.225, 0.05, M["red" if i == 0 else "black"], rot, 48)


def rack(x, y):
    for dx in (-0.6, 0.6):
        for dy in (-0.3, 0.3):
            box("Upright", (x + dx, y + dy, 1.15), (0.07, 0.07, 2.3), M["steel"])
        box("Foot", (x + dx, y, 0.03), (0.1, 0.9, 0.06), M["steel"])
        box("J-hook", (x + dx, y - 0.36, 1.35), (0.06, 0.12, 0.05), M["steel"])
        box("Safety", (x + dx, y, 0.75), (0.05, 0.9, 0.05), M["steel"])
    for dy in (-0.3, 0.3):
        box("Top", (x, y + dy, 2.3), (1.3, 0.07, 0.07), M["steel"])
    barbell(x, y - 0.38, 1.4)


def bench(x, y, rot=0.0):
    box("Bench pad", (x, y, 0.45), (0.3, 1.2, 0.09), M["pad"], (0, 0, rot))
    for dy in (-0.45, 0.45):
        box("Bench leg", (x, y + dy, 0.21), (0.06, 0.06, 0.42), M["steel"], (0, 0, rot))
        box("Bench foot", (x, y + dy, 0.02), (0.36, 0.06, 0.04), M["steel"], (0, 0, rot))


def dumbbell(x, y, z, size=0.12):
    rot = (0, math.pi / 2, 0)
    cyl("DB handle", (x, y, z), 0.016, 0.16 + size, M["chrome"], rot)
    for s in (-1, 1):
        cyl("DB head", (x + s * (0.1 + size / 2), y, z), 0.055 + size * 0.2, 0.08, M["black"], rot, 6)


def dumbbell_rack(x, y):
    for z in (0.35, 0.7):
        box("DB shelf", (x, y + (0.08 if z > 0.5 else 0), z), (2.0, 0.32, 0.04), M["steel"])
    for dx in (-0.95, 0.95):
        box("DB rack side", (x + dx, y, 0.38), (0.05, 0.4, 0.76), M["steel"])
    for i in range(6):
        dumbbell(x - 0.8 + 0.32 * i, y - 0.02, 0.43, 0.06 + 0.012 * i)
        dumbbell(x - 0.8 + 0.32 * i, y + 0.08, 0.78, 0.05 + 0.01 * i)


def sign(text, loc):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0))
    t = bpy.context.object
    t.data.body = text
    t.data.align_x = "CENTER"
    t.data.size = 0.55
    t.data.extrude = 0.03
    t.data.materials.append(M["sign"])
    return t


def gym():
    W, D, H = 12, 9, 4.2
    box("Floor", (0, 1.5, -0.05), (W + 6, D + 10, 0.1), M["rubber"])
    for x in range(-5, 6, 2):
        box("Floor seam", (x, 1.5, 0.002), (0.012, D + 10, 0.004), M["steel"])
    box("Back wall", (0, D / 2, H / 2), (W, 0.2, H), M["wall"])
    box("Left wall", (-W / 2, 0, H / 2), (0.2, D, H), M["wall"])
    box("Right wall", (W / 2, 0, H / 2), (0.2, D, H), M["wall"])
    box("Wainscot", (0, D / 2 - 0.12, 0.6), (W, 0.04, 1.2), M["wood"])
    box("Wainscot L", (-W / 2 + 0.12, 0, 0.6), (0.04, D, 1.2), M["wood"])
    box("Ceiling", (0, 0, H + 0.05), (W, D, 0.1), M["rubber"])
    for x in (-3.5, 0, 3.5):
        for y in (-1.5, 2.0):
            box("Light panel", (x, y, H - 0.03), (1.6, 0.5, 0.04), M["panel"])
        sign("PETELIFT", (0, D / 2 - 0.12, 2.75))
    rack(-1.55, 3.2)
    bench(1.45, 2.4, 0.25)
    dumbbell_rack(2.6, 4.05)
    for i in range(4):                                       # plate tree stack
        cyl("Stacked plate", (-2.9, 3.9, 0.03 + 0.055 * i), 0.225, 0.05, M["black" if i % 2 else "red"], verts=48)


# ------------------------------------------------------------------ Coach Pete
def import_pete(which):
    if not which:
        return None
    if which == "auto":
        files = sorted([p for p in DOWNLOADS.glob("*") if p.suffix.lower() in (".fbx", ".glb", ".gltf")],
                       key=lambda p: p.stat().st_mtime, reverse=True)
        if not files:
            print("PETE: no FBX/GLB in Downloads")
            return None
        path = files[0]
    else:
        path = DOWNLOADS / which
    print("PETE: importing", path)
    before = set(bpy.data.objects)
    if path.suffix.lower() == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(path))
    else:
        bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        return None
    # measure, scale to 1.85 m tall, stand on the floor at the centre
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    height = hi.z - lo.z
    print(f"PETE: raw size x={hi.x - lo.x:.3f} y={hi.y - lo.y:.3f} z={height:.3f}")
    roots = [o for o in new if o.parent is None]
    s = 1.85 / height if height > 0 else 1
    for r in roots:
        r.scale = r.scale * s
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    cx = sum(p.x for p in pts) / len(pts)
    cy = sum(p.y for p in pts) / len(pts)
    minz = min(p.z for p in pts)
    for r in roots:
        r.location += Vector((0 - cx, 0.6 - cy, -minz))
    print("PETE: scaled x", round(s, 4), "objects", [o.name for o in new][:8])
    return roots


def stand_in():
    """Grey placeholder the size of Coach Pete, for framing until his model is imported."""
    g = mat("Stand-in", srgb("#8a8f99"), 0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0, 0.6, 1.72))
    bpy.context.object.data.materials.append(g)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.24, depth=0.75, location=(0, 0.6, 1.25))
    bpy.context.object.data.materials.append(g)
    for dx in (-0.12, 0.12):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.85, location=(dx, 0.6, 0.43))
        bpy.context.object.data.materials.append(g)


# ------------------------------------------------------------------ camera, lights, render
def camera_and_lights(focus=Vector((0, 0.6, 1.1))):
    bpy.ops.object.camera_add(location=(0.35, -3.9, 1.7))
    cam = bpy.context.object
    cam.data.lens = 26
    c = cam.constraints.new("TRACK_TO")
    bpy.ops.object.empty_add(location=focus)
    target = bpy.context.object
    target.name = "Camera target"
    c.target = target
    bpy.context.scene.camera = cam
    for name, loc, energy, size, color in (("Key", (2.2, -2.2, 3.4), 450, 2.0, "#fff1de"),
                                           ("Fill", (-2.6, -1.8, 2.2), 160, 3.0, "#dfeaff"),
                                           ("Rim", (0.5, 2.6, 3.0), 500, 1.5, "#ffe3c4")):
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = bpy.context.object
        L.name = name
        L.data.energy = energy
        L.data.size = size
        L.data.color = srgb(color)
        t = L.constraints.new("TRACK_TO")
        t.target = target
    w = bpy.context.scene.world or bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#20242c"), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4


def setup_render(engine, samples, res):
    sc = bpy.context.scene
    res = int(res)
    sc.render.resolution_x, sc.render.resolution_y = res, int(res * 16 / 9)
    sc.render.resolution_percentage = 100
    if engine == "cycles":
        sc.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "HIP"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "HIP" and "9060" in d.name
        sc.cycles.device = "GPU"
        sc.cycles.samples = int(samples)
        sc.cycles.use_denoising = True
    else:
        sc.render.engine = "BLENDER_EEVEE"
        try:
            sc.eevee.taa_render_samples = int(samples)
            sc.eevee.use_raytracing = True
        except Exception as e:
            print("eevee option skipped:", e)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"


def main():
    o = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    gym()
    if not import_pete(o["pete"]):
        stand_in()
    camera_and_lights()
    setup_render(o["engine"], o["samples"], o["res"])
    RENDERS.mkdir(parents=True, exist_ok=True)
    SCENES.mkdir(parents=True, exist_ok=True)
    out = RENDERS / f"{o['name']}.png"
    bpy.context.scene.render.filepath = str(out)
    bpy.ops.wm.save_as_mainfile(filepath=str(SCENES / f"{o['name']}.blend"))
    import time
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {out} in {time.time() - t0:.1f}s engine={o['engine']}")


main()
