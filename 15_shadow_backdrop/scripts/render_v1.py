"""Step 2 of the shadow-backdrop render: build the scene in Blender and render with Cycles on the GPU.

    blender -b --factory-startup -P render_v1.py -- scene_F5.json renders/F5_shadow_v1.png [--samples 256] [--pct 100]

scene_F5.json comes from export_3dm_v1.py (same folder). Units are feet, used as Blender units.
Spec (see ../README.md): ortho top view, frame x -94..89, y -25..100, 4575 x 3125 px (25 px/ft),
everything above zcut removed (cut + capped), white ground at z=0, all-white matte,
sun from (-x,+y) at 40 deg altitude + soft white world, GPU, 256 samples, denoise.
"""
import bpy, bmesh, json, math, sys, time, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("scene"); ap.add_argument("out")
ap.add_argument("--samples", type=int, default=256)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--sun", type=float, default=3.0)       # sun strength (W/m2-ish)
ap.add_argument("--world", type=float, default=0.85)    # ambient (world) strength
ap.add_argument("--albedo", type=float, default=0.9)
ap.add_argument("--blend", default="")                   # optionally save the .blend
a = ap.parse_args(argv)

FRAME = (-94.0, 89.0, -25.0, 100.0)  # model x0 x1 y0 y1 (ft)
RES = (4575, 3125)
SUN_ALT, SUN_FROM = 40.0, Vector((-1, 1, 0)).normalized()  # sun sits toward -x,+y

t0 = time.time()
data = json.load(open(a.scene))
ZC = data["zcut"]

# ---------- scene reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

# ---------- geometry ----------
V, F = [], []  # one combined mesh
ncut = 0
for rec in data["objects"]:
    bm = bmesh.new()
    for verts, faces in rec["meshes"]:
        bv = [bm.verts.new(p) for p in verts]
        for f in faces:
            try: bm.faces.new([bv[i] for i in f])
            except ValueError: pass  # duplicate / degenerate face
    for loops in rec["loops"]:
        edges = []
        for lp in loops:
            bv = [bm.verts.new(p) for p in lp]
            for i in range(len(bv)):
                try: edges.append(bm.edges.new((bv[i], bv[(i + 1) % len(bv)])))
                except ValueError: pass
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    if bm.verts and max(v.co.z for v in bm.verts) > ZC + 1e-4:
        ncut += 1
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                     dist=1e-5, plane_co=(0, 0, ZC), plane_no=(0, 0, 1), clear_outer=True)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
        if cut:  # cap the section so we look onto a solid cut, not into hollow walls
            bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=cut, normal=(0, 0, 1))
            # anything still open on the cut plane (e.g. unwelded tree-trunk seams): weld harder, fill holes
            left = [v for v in bm.verts if abs(v.co.z - ZC) < 1e-4 and any(e.is_boundary for e in v.link_edges)]
            if left:
                bmesh.ops.remove_doubles(bm, verts=left, dist=5e-3)
                open_e = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - ZC) < 1e-4 for v in e.verts)]
                if open_e: bmesh.ops.holes_fill(bm, edges=open_e, sides=0)
    base = len(V)
    bm.verts.index_update()
    V.extend(v.co[:] for v in bm.verts)
    F.extend([base + v.index for v in f.verts] for f in bm.faces)
    bm.free()

me = bpy.data.meshes.new("building_F5")
me.from_pydata(V, [], F); me.validate(); me.update()
bld = bpy.data.objects.new("building", me); scn.collection.objects.link(bld)

# ground plane at z = 0
bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, 0))

# ---------- material: pure white matte everywhere ----------
mat = bpy.data.materials.new("white_matte"); mat.use_nodes = True  # still needed in 5.2 (deprecated, removed in 6.0)
nt = mat.node_tree; nt.nodes.clear()
d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs["Color"].default_value = (a.albedo,) * 3 + (1,)
o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(d.outputs[0], o.inputs["Surface"])
for ob in scn.objects:
    ob.data.materials.clear(); ob.data.materials.append(mat)

# ---------- lights ----------
w = bpy.data.worlds.new("white"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = a.world
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = a.sun; sun.angle = math.radians(0.53)
so = bpy.data.objects.new("sun", sun); scn.collection.objects.link(so)
alt = math.radians(SUN_ALT)
travel = Vector((-SUN_FROM.x * math.cos(alt), -SUN_FROM.y * math.cos(alt), -math.sin(alt)))  # toward +x,-y, down
so.rotation_euler = travel.to_track_quat("-Z", "Y").to_euler()

# ---------- camera: orthographic, straight down, exact frame ----------
cam = bpy.data.cameras.new("top"); cam.type = "ORTHO"
cam.ortho_scale = FRAME[1] - FRAME[0]; cam.sensor_fit = "HORIZONTAL"
cam.clip_start = 0.1; cam.clip_end = 1000
co = bpy.data.objects.new("top", cam); scn.collection.objects.link(co)
co.location = ((FRAME[0] + FRAME[1]) / 2, (FRAME[2] + FRAME[3]) / 2, 300)
co.rotation_euler = (0, 0, 0)  # looks down -Z, +Y up in frame
scn.camera = co

# ---------- render settings ----------
r = scn.render
r.engine = "CYCLES"; r.resolution_x, r.resolution_y = RES; r.resolution_percentage = a.pct
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.film_transparent = False
scn.view_settings.view_transform = "Standard"; scn.view_settings.look = "None"
c = scn.cycles
prefs = bpy.context.preferences.addons["cycles"].preferences
dev_type = None
for t in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = t; prefs.get_devices()
        gpus = [dv for dv in prefs.devices if dv.type == t]
        if gpus:
            for dv in prefs.devices: dv.use = dv.type == t
            dev_type = t; break
    except TypeError:
        pass
if not dev_type: sys.exit("no NVIDIA GPU device found for Cycles")
c.device = "GPU"
c.samples = a.samples; c.use_denoising = True
c.denoiser = "OPTIX" if dev_type == "OPTIX" else "OPENIMAGEDENOISE"
c.max_bounces = 6; c.diffuse_bounces = 4; c.glossy_bounces = 0; c.transmission_bounces = 0
c.caustics_reflective = c.caustics_refractive = False

print(f"[render_v1] {len(data['objects'])} objects, {len(V)} verts, {len(F)} faces, "
      f"{ncut} cut at z={ZC}; device {dev_type}: {[dv.name for dv in prefs.devices if dv.use]}; "
      f"build {time.time() - t0:.1f}s")
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)
t1 = time.time()
r.filepath = a.out
bpy.ops.render.render(write_still=True)
print(f"[render_v1] render {time.time() - t1:.1f}s -> {a.out}; Blender {bpy.app.version_string}")
