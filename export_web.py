# blender -b garage_entrance.blend --python export_web.py
# Converts the Cycles scene into a web-friendly GLB (baked modifiers, image/constant PBR materials,
# world-space UVs, grouped pickable objects with layer/label/info extras).
import os

import numpy as np

_D = r"D:\hqy\20261202\garage"
exec(open(_D + "\\lib.py", encoding="utf-8").read())
exec(open(_D + "\\web_meta.py", encoding="utf-8").read())

OUT = os.path.join(_D, "web", "model", "garage_entrance.glb")
GEN = os.path.join(_D, "web_tex")
os.makedirs(GEN, exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
rng = np.random.default_rng(3)
objs = bpy.data.objects

# ------------------------------------------------------------ 1. strip render-only content
for ob in list(objs):
    if ob.name.startswith("LeafCard") or ob.type in {"LIGHT", "CAMERA"}:
        objs.remove(ob, do_unlink=True)
for ob in objs:
    for m in list(ob.modifiers):
        if m.type == "PARTICLE_SYSTEM":
            ob.modifiers.remove(m)
        elif m.type == "SUBSURF" and "_Crown" in ob.name:
            m.levels = m.render_levels = 0

# ------------------------------------------------------------ 2. bake modifiers, text -> mesh
dg = bpy.context.evaluated_depsgraph_get()
dg.update()
baked = {ob.name: bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
         for ob in objs if ob.type in {"MESH", "FONT", "CURVE"}}
for name, me in baked.items():
    ob = objs[name]
    if ob.type == "MESH":
        ob.modifiers.clear()
        ob.data = me
    else:
        new = objs.new(name + "__m", me)
        new.matrix_world = ob.matrix_world.copy()
        for c in ob.users_collection:
            c.objects.link(new)
        objs.remove(ob, do_unlink=True)
        new.name = name

# ------------------------------------------------------------ 3. group parts under pickable parents
scene_coll = bpy.context.scene.collection


def adopt(parent, children):
    for ch in children:
        mw = ch.matrix_world.copy()
        ch.parent = parent
        ch.matrix_parent_inverse.identity()
        ch.matrix_world = mw


def root(name, children):
    r = objs.new(name, None)
    scene_coll.objects.link(r)
    adopt(r, children)
    return r


def named(prefix):
    return [o for o in objs if o.name.startswith(prefix)]


for i in range(5):
    root(f"Icon{i}", named(f"Icon{i}_"))
root("SpeedBump", named("Bump_"))
for t in sorted({o.name.split("_")[1] for o in named("Tree_")}, key=int):
    root(f"Tree_{t}", [o for o in named(f"Tree_{t}_")])
for parent, kids in (("Portal_OrangeSign", ["Portal_OrangeText"]), ("Garage_Sign", ["Garage_SignText"]),
                     ("Island", ["Island_Top"]), ("Card_Machine", ["Card_Screen"]),
                     ("Gate_Cabinet", ["Gate_Cap", "Gate_Boom"]), ("Convex_Mirror", ["Mirror_Rim"]),
                     ("Drain_Portal", ["Drain_Portal_slot"]), ("Drain_Garage", ["Drain_Garage_slot"])):
    adopt(objs[parent], [objs[k] for k in kids if k in objs])


def centre(ob):
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    c = co.reshape(-1, 3).mean(0)
    return ob.matrix_world @ Vector(c)


columns = [(o, centre(o)) for o in named("Column_")]
for g in named("Guard"):
    gc = centre(g)
    col = min(columns, key=lambda oc: (oc[1].x - gc.x) ** 2 + (oc[1].y - gc.y) ** 2)[0]
    adopt(col, [g])

# ------------------------------------------------------------ 4. metadata (glTF extras)


def obj_centre(ob):
    pts = []
    for o in [ob] + list(ob.children_recursive):
        if o.type == "MESH" and o.data.vertices:
            pts.append(np.array(centre(o)))
    return Vector(np.mean(pts, 0)) if pts else ob.matrix_world.translation


for ob in [o for o in objs if o.parent is None]:
    layer, label, info = classify(ob)
    c = obj_centre(ob)
    if layer == "green" and footprint_roof(c.x, c.y):
        layer, label = "roof", "顶板覆土上的" + label
        info = (info + "\n" if info else "") + "位于洞内坡道 / 车库顶板覆土之上"
    ob["layer"], ob["label"], ob["info"], ob["pick"] = layer, label, info, 1
    for ch in ob.children_recursive:
        ch["layer"] = layer

# ------------------------------------------------------------ 5. textures for the web


def px_load(name, size=1024):
    im = bpy.data.images.load(os.path.join(TEX, name))
    im.scale(size, size)
    a = np.empty(size * size * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(size, size, 4)[:, :, :3].astype(np.float64)


def px_save(name, rgb):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new("WEB_" + name, w, h, alpha=False)
    a = np.ones((h, w, 4), np.float32)
    a[:, :, :3] = np.clip(rgb, 0, 1)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = os.path.join(GEN, name + ".jpg")
    im.file_format = "JPEG"
    im.save()
    return im


def adjust(rgb, sat, mean, contrast):
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    rgb = lum[..., None] + (rgb - lum[..., None]) * sat
    return mean + (rgb - rgb.mean()) * contrast


def value_noise(S, cells):
    g = rng.random((cells, cells))
    t = np.arange(S) * cells / S
    i0 = np.floor(t).astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells
    fy, fx = f[:, None], f[None, :]
    a, b = g[np.ix_(i0, i0)], g[np.ix_(i0, i1)]
    c, d = g[np.ix_(i1, i0)], g[np.ix_(i1, i1)]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def stone_tex(S=1024, P=256):
    yy, xx = np.mgrid[0:S, 0:S]
    pi, pj = xx // P, yy // P
    n = S // P
    rgb = np.array([0.70, 0.66, 0.59]) + rng.uniform(-0.07, 0.07, (n, n))[pj, pi][..., None]
    rgb = rgb + rng.uniform(-0.015, 0.015, (n, n, 3))[pj, pi]
    rgb = rgb + rng.normal(0, 0.03, (S, S))[..., None]
    rgb = rgb * (1 - 0.12 * value_noise(S, 8))[..., None]
    streak = np.clip(value_noise(S, 48)[0:1, :].repeat(S, 0) - 0.5, 0, 1) * 0.5
    rgb = rgb * (1 - streak * (0.4 + 0.6 * value_noise(S, 4)))[..., None]
    mortar = (xx % P < 3) | (yy % P < 3)
    rgb[mortar] = (0.46, 0.43, 0.38)
    return rgb


def stripes(S, period, c0, c1, diagonal=True):
    yy, xx = np.mgrid[0:S, 0:S]
    k = (xx + yy) if diagonal else xx
    m = (k % period) < period // 2
    rgb = np.where(m[..., None], np.array(c0), np.array(c1)).astype(np.float64)
    return rgb * (1 - 0.08 * value_noise(S, 16))[..., None]


def facade_tex(W=512, H=470):
    yy, xx = np.mgrid[0:H, 0:W]
    u, v = xx / W, yy / H
    rgb = np.ones((H, W, 3)) * np.array([0.78, 0.71, 0.6])
    rgb = rgb * (1 - 0.05 * value_noise(max(W, H), 6)[:H, :W])[..., None]
    grid = ((xx % 85) < 1) | ((yy % 43) < 1)
    rgb[grid] *= 0.88
    frame = (u > 0.185) & (u < 0.815) & (v > 0.265) & (v < 0.835)
    win = (u > 0.2) & (u < 0.8) & (v > 0.28) & (v < 0.82)
    rgb[frame] = (0.86, 0.86, 0.85)
    glass = np.array([0.14, 0.17, 0.2]) + 0.18 * ((v - 0.28) / 0.54)[..., None]
    rgb[win] = glass[win]
    return rgb


def epoxy_tex():
    src = px_load("concrete_floor_worn_001_diff_2k.jpg")
    lum = src @ np.array([0.2126, 0.7152, 0.0722])
    lum = (lum - lum.mean()) / (lum.std() + 1e-6)
    rgb = np.array([0.24, 0.54, 0.38]) * (1 + 0.06 * lum)[..., None]
    worn = np.clip((value_noise(1024, 10) - 0.72) * 6, 0, 1)[..., None]
    return rgb * (1 - worn) + np.array([0.55, 0.55, 0.52]) * (1 + 0.1 * lum[..., None]) * worn


IMAGES = {
    "stone": px_save("stone", stone_tex()),
    "conc_out": px_save("conc_out", adjust(px_load("concrete_floor_02_diff_2k.jpg"), 0.15, 0.64, 0.55)),
    "conc_in": px_save("conc_in", adjust(px_load("concrete_floor_worn_001_diff_2k.jpg"), 0.3, 0.5, 0.8)),
    "plaster": px_save("plaster", adjust(px_load("white_plaster_02_diff_2k.jpg"), 0.1, 0.86, 0.4)),
    "paving": px_save("paving", adjust(px_load("large_grey_tiles_diff_2k.jpg"), 0.5, 0.62, 0.9)),
    "epoxy": px_save("epoxy", epoxy_tex()),
    "hazard": px_save("hazard", stripes(256, 256, (0.95, 0.72, 0.05), (0.08, 0.08, 0.08))),
    "boom": px_save("boom", stripes(256, 256, (0.92, 0.92, 0.9), (0.75, 0.06, 0.06), diagonal=False)),
    "facade": px_save("facade", facade_tex()),
}

# ------------------------------------------------------------ 6. glTF-friendly materials
SPEC = {
    "M_Stone": dict(tex="stone", su=3.6, sv=2.4, rough=0.8),
    "M_ConcreteOut": dict(tex="conc_out", su=2.6, sv=2.6, rough=0.85),
    "M_ConcreteIn": dict(tex="conc_in", su=2.2, sv=2.2, rough=0.8),
    "M_Plaster": dict(tex="plaster", su=2.5, sv=2.5, rough=0.9),
    "M_Ceiling": dict(tex="plaster", su=2.5, sv=2.5, rough=0.9),
    "M_Epoxy": dict(tex="epoxy", su=2.2, sv=2.2, rough=0.3),
    "M_Paving": dict(tex="paving", su=2.4, sv=2.4, rough=0.85),
    "M_Facade": dict(tex="facade", su=3.6, sv=3.3, rough=0.6),
    "M_Hazard": dict(tex="hazard", su=0.6, sv=0.6, rough=0.5),
    "M_Boom": dict(tex="boom", su=1.2, sv=1.2, rough=0.4),
    "M_Coping": dict(col=(0.42, 0.39, 0.34), rough=0.7),
    "M_Yellow": dict(col=(0.62, 0.38, 0.02), rough=0.6),
    "M_Whiteline": dict(col=(0.7, 0.7, 0.68), rough=0.55),
    "M_Bluewalk": dict(col=(0.02, 0.12, 0.5), rough=0.3),
    "M_Leaves": dict(col=(0.045, 0.09, 0.022), rough=0.85),
    "M_Bark": dict(col=(0.07, 0.055, 0.04), rough=0.9),
    "M_Soil": dict(col=(0.035, 0.06, 0.02), rough=0.95),
    "M_SteelWhite": dict(col=(0.72, 0.72, 0.7), rough=0.35),
    "M_SteelDark": dict(col=(0.04, 0.042, 0.045), rough=0.45),
    "M_SignBand": dict(col=(0.11, 0.15, 0.145), rough=0.4),
    "M_SignWhite": dict(col=(0.8, 0.8, 0.78), rough=0.4),
    "M_SignRed": dict(col=(0.55, 0.015, 0.02), rough=0.4),
    "M_SignBlue": dict(col=(0.01, 0.09, 0.42), rough=0.4),
    "M_SignOrange": dict(col=(0.85, 0.22, 0.02), rough=0.45),
    "M_SignBlack": dict(col=(0.02, 0.02, 0.02), rough=0.45),
    "M_Grate": dict(col=(0.32, 0.31, 0.3), rough=0.55, metal=1.0),
    "M_Slot": dict(col=(0.01, 0.01, 0.01), rough=0.9),
    "M_PipeRed": dict(col=(0.5, 0.02, 0.02), rough=0.4),
    "M_PipeGray": dict(col=(0.45, 0.45, 0.45), rough=0.4, metal=0.6),
    "M_Tube": dict(col=(1, 1, 1), rough=0.3, emit=(1.0, 0.96, 0.9), emit_s=3.0),
    "M_Mirror": dict(col=(0.9, 0.9, 0.9), rough=0.05, metal=1.0),
    "M_Machine": dict(col=(0.05, 0.055, 0.06), rough=0.35),
    "M_Screen": dict(col=(0.01, 0.02, 0.04), rough=0.1, emit=(0.2, 0.45, 1.0), emit_s=1.5),
    "M_Cabinet": dict(col=(0.62, 0.63, 0.62), rough=0.45),
    "M_CarBlack": dict(col=(0.01, 0.01, 0.012), rough=0.25, metal=0.5),
    "M_CarWhite": dict(col=(0.78, 0.78, 0.77), rough=0.25),
    "M_CarSilver": dict(col=(0.55, 0.56, 0.57), rough=0.3, metal=1.0),
    "M_CarGlass": dict(col=(0.01, 0.012, 0.014), rough=0.05),
    "M_Tire": dict(col=(0.018, 0.018, 0.018), rough=0.85),
    "M_Rim": dict(col=(0.6, 0.6, 0.62), rough=0.25, metal=1.0),
    "M_TailLight": dict(col=(0.3, 0.0, 0.0), rough=0.2, emit=(1.0, 0.02, 0.01), emit_s=1.0),
    "M_HeadLight": dict(col=(0.8, 0.8, 0.8), rough=0.05, metal=0.6),
    "M_Door": dict(col=(0.45, 0.42, 0.38), rough=0.4, metal=0.3),
    "M_ExitSign": dict(col=(0.02, 0.4, 0.1), rough=0.3, emit=(0.1, 1.0, 0.25), emit_s=2.0),
    "M_PaintYellow": dict(col=(0.75, 0.5, 0.0), rough=0.5),
    "M_PaintBlack": dict(col=(0.02, 0.02, 0.02), rough=0.5),
}

for mat in bpy.data.materials:
    spec = SPEC.get(mat.name, dict(col=(0.5, 0.5, 0.5), rough=0.6))
    nt = mat.node_tree
    if nt is None:
        continue
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    b.inputs["Roughness"].default_value = spec.get("rough", 0.6)
    b.inputs["Metallic"].default_value = spec.get("metal", 0.0)
    if "tex" in spec:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = IMAGES[spec["tex"]]
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "UVMap"
        nt.links.new(uvn.outputs[0], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*spec["col"], 1.0)
    if "emit" in spec:
        b.inputs["Emission Color"].default_value = (*spec["emit"], 1.0)
        b.inputs["Emission Strength"].default_value = spec["emit_s"]

# ------------------------------------------------------------ 7. world-space box-projected UVs
TEXMATS = {n for n, s in SPEC.items() if "tex" in s}


def add_uv(ob):
    me = ob.data
    names = [m.name if m else "" for m in me.materials]
    if not me.polygons or not any(n in TEXMATS for n in names):
        return
    mw = np.array(ob.matrix_world, dtype=np.float64)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    cw = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    npl = len(me.polygons)
    pn = np.empty(npl * 3, np.float32)
    me.polygons.foreach_get("normal", pn)
    pn = pn.reshape(-1, 3) @ np.linalg.inv(mw[:3, :3])
    start = np.empty(npl, np.int32)
    tot = np.empty(npl, np.int32)
    mi = np.empty(npl, np.int32)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", tot)
    me.polygons.foreach_get("material_index", mi)
    order = np.argsort(start)
    lp = np.repeat(order, tot[order])
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    p, n = cw[lv], np.abs(pn[lp])
    ax = np.argmax(n, axis=1)
    u = np.where(ax == 0, p[:, 1], p[:, 0])
    v = np.where(ax == 2, p[:, 1], p[:, 2])
    su = np.array([SPEC.get(k, {}).get("su", 1.0) for k in names] or [1.0])
    sv = np.array([SPEC.get(k, {}).get("sv", 1.0) for k in names] or [1.0])
    mi = np.clip(mi, 0, len(su) - 1)[lp]
    uv = np.stack([u / su[mi], v / sv[mi]], 1).astype(np.float32)
    layer = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", uv.ravel())


for ob in objs:
    if ob.type == "MESH":
        add_uv(ob)

# ------------------------------------------------------------ 8. export
kw = dict(filepath=OUT, export_format="GLB", use_selection=False, export_extras=True, export_yup=True,
          export_apply=False, export_lights=False, export_cameras=False, export_image_format="JPEG",
          export_jpeg_quality=85, export_texcoords=True, export_normals=True, export_materials="EXPORT")
valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in valid})
layers = {}
for ob in objs:
    if ob.get("pick"):
        layers[ob["layer"]] = layers.get(ob["layer"], 0) + 1
print("EXPORTED", OUT, "%.1f MB" % (os.path.getsize(OUT) / 1e6), "pickables per layer:", layers, flush=True)
