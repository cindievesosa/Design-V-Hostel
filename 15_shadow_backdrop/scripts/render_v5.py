"""Shadow-backdrop render v5 = v4 with room furniture hidden (used for F1 and F2, 7 Dec).

Hidden entirely (no render, no shadows): layer 10 FURNITURE and sublayers; library furniture + books;
cafe seats + chairs and tables. Units' "furniture + fixtures" layers stay. Everything else as v4:

Shadow-backdrop render v4: build the scene in Blender and render with Cycles on the GPU (one pass).

    python export_3dm_v1.py Hostel_Whole_Building_v14_clean.3dm scene_F3.json --zcut 28.5
    blender -b --factory-startup -P render_v4.py -- scene_F3.json F3_raw.png
    python lighten_v3.py F3_raw.png renders/F3_shadow_v4.png          # 25% lift to white

Cuts (floor level + 4.5 ft): F1 4.5, F2 16.5, F3 28.5, F4 40.5, F5 52.5 (zcut comes from the JSON).
v4 vs v2 (7 Dec): sun from the east, ~10:00 solar time at the equinox on Roosevelt Island
(alt 41 deg, az 138 deg from true north; plan north = 33.7 deg CCW from +x), i.e. toward-sun vector
(-0.186, -0.731, 0.656) in model coordinates, shadows fall toward +y; masonry grey gradient 30% stronger
(0.95 at z=0 -> 0.833 at z=52.5, the same fixed range on every floor).
v2 notes follow.

scene_F5.json comes from export_3dm_v1.py (same folder). Units are feet, used as Blender units.
Same as v1 (ortho top view, frame x -94..89, y -25..100, 4575 x 3125 px, cut at zcut and capped,
white ground at z=0, white matte 0.9, sun from -x/+y at 40 deg, sky 0.85, OptiX, 256 spp, denoise), plus (7 Dec):
  * trees (layer 09 TREES) removed entirely
  * existing masonry (01 RUIN WALLS): flat emission fill, no shading/outline, seen by the camera only
    (no shadows, no bounce); sRGB grey 0.95 at z=0 -> 0.86 at z=zcut, linear in z, clamped
  * structure tinted 50% lighter than the plan colours (normal diffuse, casts/receives shadows):
    beams #EEE8DF, columns #E4DBCF, bridges (CLT decks) #F7F4EF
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
ap.add_argument("--drop", nargs="*", default=[            # layer prefixes removed entirely
    "09 TREES",
    "10 FURNITURE",
    "06 LIBRARY 110 + 210 (Library A v15)::furniture",
    "06 LIBRARY 110 + 210 (Library A v15)::books",
    "11 CAFE 102 (Cafe v1: planters, seating, coffee bar, planting)::seats + chairs",
    "11 CAFE 102 (Cafe v1: planters, seating, coffee bar, planting)::tables"])
ap.add_argument("--masonry", default="01 RUIN WALLS")   # layer prefix -> flat height-graded fill
ap.add_argument("--grey", type=float, nargs=2, default=[0.95, 0.833])  # masonry sRGB grey at z=0 / z=--zref
ap.add_argument("--zref", type=float, default=52.5)   # fixed top of the masonry grey ramp (same on every floor)
ap.add_argument("--tosun", type=float, nargs=3, default=[-0.186, -0.731, 0.656])  # unit vector toward the sun
a = ap.parse_args(argv)

FRAME = (-94.0, 89.0, -25.0, 100.0)  # model x0 x1 y0 y1 (ft)
RES = (4575, 3125)


t0 = time.time()
data = json.load(open(a.scene))
ZC = data["zcut"]

# ---------- scene reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

# ---------- geometry ----------
# material groups: (layer prefix, layer suffix) -> group; first match wins, default "white"
GROUPS = [(a.masonry, "", "masonry"), ("02 STRUCTURE", "::beams", "beams"),
          ("02 STRUCTURE", "::columns", "columns"), ("07 BRIDGES", "", "bridges")]
TINT = {"beams": "#EEE8DF", "columns": "#E4DBCF", "bridges": "#F7F4EF"}  # plan colours mixed 50/50 with white
def group(layer):
    for pre, suf, g in GROUPS:
        if layer.startswith(pre) and (not suf or layer.endswith(suf) or (suf + "::") in layer): return g
    return "white"
ACC = {g: ([], []) for g in ("white", "beams", "columns", "bridges", "masonry")}
ncut = 0
for rec in data["objects"]:
    if rec["layer"].startswith(tuple(a.drop)): continue
    V, F = ACC[group(rec["layer"])]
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

OBJ = {}
for nm, (V, F) in ACC.items():
    me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); me.validate(); me.update()
    OBJ[nm] = bpy.data.objects.new(nm, me); scn.collection.objects.link(OBJ[nm])

# ground plane at z = 0
bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, 0)); ground = bpy.context.object

# ---------- materials ----------
def s2l(v): return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4  # sRGB -> linear
def diffuse(name, rgb_lin):
    m = bpy.data.materials.new(name); m.use_nodes = True  # use_nodes still needed in 5.2 (removed in 6.0)
    nt = m.node_tree; nt.nodes.clear()
    d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs["Color"].default_value = tuple(rgb_lin) + (1,)
    nt.links.new(d.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return m
MAT = {"white": diffuse("white_matte", (a.albedo,) * 3)}
for g, hx in TINT.items():
    MAT[g] = diffuse(g, [s2l(int(hx[i:i + 2], 16) / 255) for i in (1, 3, 5)])
# masonry: emission only, grey from world Z (sRGB a.grey[0] at z=0 -> a.grey[1] at z=zcut, clamped), to linear
mm = bpy.data.materials.new("masonry_fill"); mm.use_nodes = True; nt = mm.node_tree; nt.nodes.clear()
def node(t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
geo = node("ShaderNodeNewGeometry"); sep = node("ShaderNodeSeparateXYZ")
mr = node("ShaderNodeMapRange", clamp=True)
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, a.zref
mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = a.grey
add = node("ShaderNodeMath", operation="ADD"); add.inputs[1].default_value = 0.055
div = node("ShaderNodeMath", operation="DIVIDE"); div.inputs[1].default_value = 1.055
pw = node("ShaderNodeMath", operation="POWER"); pw.inputs[1].default_value = 2.4
em = node("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
out = node("ShaderNodeOutputMaterial")
L = nt.links.new
L(geo.outputs["Position"], sep.inputs[0]); L(sep.outputs["Z"], mr.inputs["Value"])
L(mr.outputs["Result"], add.inputs[0]); L(add.outputs[0], div.inputs[0]); L(div.outputs[0], pw.inputs[0])
L(pw.outputs[0], em.inputs["Color"]); L(em.outputs[0], out.inputs["Surface"])
MAT["masonry"] = mm
for g, ob in OBJ.items():
    ob.data.materials.clear(); ob.data.materials.append(MAT[g])
ground.data.materials.clear(); ground.data.materials.append(MAT["white"])
ms = OBJ["masonry"]  # camera only: no shadows, no bounce light, not seen in reflections
ms.visible_shadow = ms.visible_diffuse = ms.visible_glossy = ms.visible_transmission = ms.visible_volume_scatter = False

# ---------- lights ----------
w = bpy.data.worlds.new("white"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = a.world
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = a.sun; sun.angle = math.radians(0.53)
so = bpy.data.objects.new("sun", sun); scn.collection.objects.link(so)
travel = -Vector(a.tosun).normalized()  # direction the light travels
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

print(f"[render_v5] {len(data['objects'])} objects, {sum(len(v) for v, f in ACC.values())} verts, {sum(len(f) for v, f in ACC.values())} faces, "
      f"{ncut} cut at z={ZC}; device {dev_type}: {[dv.name for dv in prefs.devices if dv.use]}; "
      f"build {time.time() - t0:.1f}s")
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)
t1 = time.time()
r.filepath = a.out
bpy.ops.render.render(write_still=True)
print(f"[render_v5] render {time.time() - t1:.1f}s -> {a.out}; Blender {bpy.app.version_string}")
