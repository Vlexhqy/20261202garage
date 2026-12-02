# Materials for the garage entrance scene. Executed after lib.py.

def new_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def nd(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def lk(nt, a, b):
    nt.links.new(a, b)


def math_(nt, op, a, b=None, clamp=False):
    n = nd(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            lk(nt, v, n.inputs[i])
    return n.outputs[0]


def maprange(nt, val, a, b, c, d, clamp=True):
    n = nd(nt, "ShaderNodeMapRange", clamp=clamp)
    lk(nt, val, n.inputs[0])
    for i, v in zip((1, 2, 3, 4), (a, b, c, d)):
        n.inputs[i].default_value = v
    return n.outputs[0]


def rgba_sockets(n):
    ins = [s for s in n.inputs if s.type == "RGBA"]
    outs = [s for s in n.outputs if s.type == "RGBA"]
    return ins, outs


def mixc(nt, fac, a, b, blend="MIX", clamp=True):
    n = nd(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_result=clamp)
    if isinstance(fac, (int, float)):
        n.inputs[0].default_value = fac
    else:
        lk(nt, fac, n.inputs[0])
    ins, outs = rgba_sockets(n)
    for s, v in zip(ins[:2], (a, b)):
        if isinstance(v, tuple):
            s.default_value = v if len(v) == 4 else (*v, 1.0)
        else:
            lk(nt, v, s)
    return outs[0]


def ramp(nt, val, p0, c0, p1, c1):
    n = nd(nt, "ShaderNodeValToRGB")
    lk(nt, val, n.inputs[0])
    e = n.color_ramp.elements
    e[0].position, e[0].color = p0, (*c0, 1.0) if len(c0) == 3 else c0
    e[1].position, e[1].color = p1, (*c1, 1.0) if len(c1) == 3 else c1
    return n.outputs[0]


def noise(nt, vec, scale, detail=4.0, rough=0.55, distortion=0.0):
    n = nd(nt, "ShaderNodeTexNoise")
    if vec is not None:
        lk(nt, vec, n.inputs["Vector"])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = distortion
    return n.outputs["Fac"]


def geo(nt):
    g = nd(nt, "ShaderNodeNewGeometry")
    p = nd(nt, "ShaderNodeSeparateXYZ")
    lk(nt, g.outputs["Position"], p.inputs[0])
    nrm = nd(nt, "ShaderNodeSeparateXYZ")
    lk(nt, g.outputs["Normal"], nrm.inputs[0])
    return p.outputs, nrm.outputs


def comb(nt, x, y, z=0.0):
    n = nd(nt, "ShaderNodeCombineXYZ")
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            lk(nt, v, n.inputs[i])
    return n.outputs[0]


def floor_uv(nt, scale=1.0):
    p, _ = geo(nt)
    return comb(nt, math_(nt, "MULTIPLY", p[0], scale), math_(nt, "MULTIPLY", p[1], scale))


def wall_uv(nt):
    """(y, z) on walls facing +-X, (x, z) on walls facing +-Y. Returns (u, v) sockets."""
    p, n = geo(nt)
    f = math_(nt, "GREATER_THAN", math_(nt, "ABSOLUTE", n[0]), 0.5)
    u = math_(nt, "ADD", p[0], math_(nt, "MULTIPLY", f, math_(nt, "SUBTRACT", p[1], p[0])))
    return u, p[2]


def img(nt, name, vec, data=False, box_proj=False):
    path = os.path.join(TEX, name)
    im = bpy.data.images.load(path, check_existing=True)
    if data:
        im.colorspace_settings.name = "Non-Color"
    n = nd(nt, "ShaderNodeTexImage")
    n.image = im
    if box_proj:
        n.projection = "BOX"
        n.projection_blend = 0.3
    lk(nt, vec, n.inputs["Vector"])
    return n.outputs["Color"]


def huesat(nt, col, sat=1.0, val=1.0, hue=0.5):
    n = nd(nt, "ShaderNodeHueSaturation")
    n.inputs["Hue"].default_value = hue
    n.inputs["Saturation"].default_value = sat
    n.inputs["Value"].default_value = val
    lk(nt, col, n.inputs["Color"])
    return n.outputs["Color"]


def bump(nt, height, strength, dist, normal=None, invert=False):
    n = nd(nt, "ShaderNodeBump", invert=invert)
    lk(nt, height, n.inputs["Height"])
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = dist
    if normal is not None:
        lk(nt, normal, n.inputs["Normal"])
    return n.outputs["Normal"]


def ao_grime(nt, col, dirt=(0.16, 0.145, 0.12), dist=0.5, amount=0.6):
    ao = nd(nt, "ShaderNodeAmbientOcclusion", samples=8)
    ao.inputs["Distance"].default_value = dist
    f = math_(nt, "MULTIPLY", maprange(nt, ao.outputs["AO"], 0.35, 1.0, 1.0, 0.0), amount)
    return mixc(nt, f, col, dirt, blend="MULTIPLY")


def setp(b, **kw):
    names = {"base": "Base Color", "rough": "Roughness", "metal": "Metallic", "coat": "Coat Weight",
             "coat_rough": "Coat Roughness", "alpha": "Alpha", "spec": "Specular IOR Level",
             "emit": "Emission Color", "emit_s": "Emission Strength", "trans": "Transmission Weight",
             "sss": "Subsurface Weight"}
    for k, v in kw.items():
        s = b.inputs[names[k]]
        if isinstance(v, tuple) and len(v) == 3:
            v = (*v, 1.0)
        s.default_value = v


def simple(name, base, rough=0.5, metal=0.0, coat=0.0, emit=None, emit_s=0.0, grime=0.0):
    m, nt, b, _ = new_mat(name)
    setp(b, rough=rough, metal=metal, coat=coat)
    if grime > 0:
        lk(nt, ao_grime(nt, (*base, 1.0), amount=grime, dist=0.3), b.inputs["Base Color"])
    else:
        setp(b, base=base)
    if emit is not None:
        setp(b, emit=emit, emit_s=emit_s)
    return m


def build_materials():
    M = {}

    # --- stone cladding on the ramp retaining walls (stack-bonded panels 0.9 x 0.6 m)
    m, nt, b, _ = new_mat("M_Stone")
    u, v = wall_uv(nt)
    vec = comb(nt, u, v)
    br = nd(nt, "ShaderNodeTexBrick", offset=0.0, offset_frequency=1)
    lk(nt, vec, br.inputs["Vector"])
    br.inputs["Color1"].default_value = (0.4, 0.365, 0.305, 1)
    br.inputs["Color2"].default_value = (0.53, 0.49, 0.415, 1)
    br.inputs["Mortar"].default_value = (0.24, 0.22, 0.185, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.007
    br.inputs["Mortar Smooth"].default_value = 0.2
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 0.9
    br.inputs["Row Height"].default_value = 0.6
    speck = noise(nt, vec, 70.0, 6.0, 0.6)
    col = mixc(nt, 0.35, br.outputs["Color"], ramp(nt, speck, 0.35, (0.25, 0.23, 0.2), 0.7, (0.6, 0.58, 0.54)), "OVERLAY")
    cloud = noise(nt, vec, 1.3, 4.0, 0.6)
    col = mixc(nt, 0.45, col, ramp(nt, cloud, 0.3, (0.75, 0.73, 0.7), 0.75, (1.05, 1.04, 1.02)), "MULTIPLY")
    streak_vec = comb(nt, math_(nt, "MULTIPLY", u, 7.0), math_(nt, "MULTIPLY", v, 0.35))
    streak = ramp(nt, noise(nt, streak_vec, 2.5, 5.0, 0.6), 0.48, (0, 0, 0), 0.72, (1, 1, 1))
    sfac = math_(nt, "MULTIPLY", streak, 0.45)
    col = mixc(nt, sfac, col, (0.4, 0.37, 0.32), "MULTIPLY")
    col = ao_grime(nt, col, dist=0.7, amount=0.65)
    lk(nt, col, b.inputs["Base Color"])
    lk(nt, maprange(nt, speck, 0.3, 0.7, 0.62, 0.85), b.inputs["Roughness"])
    nrm = bump(nt, br.outputs["Fac"], 0.5, 0.004, invert=True)
    nrm = bump(nt, speck, 0.08, 0.002, nrm)
    lk(nt, nrm, b.inputs["Normal"])
    M["stone"] = m

    # --- coping stones on top of the walls
    m, nt, b, _ = new_mat("M_Coping")
    p, _ = geo(nt)
    vec = comb(nt, p[0], p[1], p[2])
    speck = noise(nt, vec, 60.0, 6.0, 0.6)
    col = ramp(nt, speck, 0.3, (0.33, 0.31, 0.27), 0.75, (0.5, 0.47, 0.42))
    col = ao_grime(nt, col, dist=0.2, amount=0.5)
    lk(nt, col, b.inputs["Base Color"])
    setp(b, rough=0.72)
    lk(nt, bump(nt, speck, 0.1, 0.002), b.inputs["Normal"])
    M["coping"] = m

    # --- outdoor ramp concrete with worn green paint near the top of the ramp
    m, nt, b, _ = new_mat("M_ConcreteOut")
    p, _ = geo(nt)
    uv = floor_uv(nt, 1 / 2.6)
    diff = img(nt, "concrete_floor_02_diff_2k.jpg", uv)
    rough = img(nt, "concrete_floor_02_rough_2k.jpg", uv, data=True)
    conc = mixc(nt, 0.5, huesat(nt, diff, sat=0.15, val=1.25), (0.4, 0.4, 0.39))
    xy = comb(nt, p[0], p[1])
    stain = ramp(nt, noise(nt, xy, 0.7, 6.0, 0.6), 0.42, (1, 1, 1), 0.78, (0.7, 0.7, 0.68))
    conc = mixc(nt, 1.0, conc, stain, "MULTIPLY")
    paint_mask = ramp(nt, noise(nt, xy, 0.32, 8.0, 0.62), 0.555, (0, 0, 0), 0.58, (1, 1, 1))
    chips = ramp(nt, noise(nt, xy, 7.0, 4.0, 0.6), 0.3, (0, 0, 0), 0.42, (1, 1, 1))
    top = maprange(nt, p[1], 1.0, 9.0, 0.85, 0.0)
    pm = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", paint_mask, chips), top)
    paint = mixc(nt, 1.0, (0.2, 0.36, 0.29), huesat(nt, diff, sat=0.0, val=1.5), "MULTIPLY")
    col = mixc(nt, pm, conc, paint)
    col = ao_grime(nt, col, dist=0.6, amount=0.55)
    lk(nt, col, b.inputs["Base Color"])
    r = maprange(nt, rough, 0.0, 1.0, 0.62, 0.95)
    lk(nt, mixc(nt, pm, r, (0.45, 0.45, 0.45)), b.inputs["Roughness"])
    lk(nt, bump(nt, diff, 0.18, 0.01), b.inputs["Normal"])
    M["conc_out"] = m

    # --- covered ramp concrete, darker, with tyre streaks in the wheel paths
    m, nt, b, _ = new_mat("M_ConcreteIn")
    p, _ = geo(nt)
    uv = floor_uv(nt, 1 / 2.2)
    diff = img(nt, "concrete_floor_worn_001_diff_2k.jpg", uv)
    rough = img(nt, "concrete_floor_worn_001_rough_2k.jpg", uv, data=True)
    conc = huesat(nt, diff, sat=0.3, val=1.25)
    ax = math_(nt, "ABSOLUTE", p[0])
    wheel = math_(nt, "MULTIPLY", maprange(nt, ax, 0.5, 1.0, 0.0, 1.0), maprange(nt, ax, 1.9, 2.5, 1.0, 0.0))
    streak = ramp(nt, noise(nt, comb(nt, math_(nt, "MULTIPLY", p[0], 5.0), math_(nt, "MULTIPLY", p[1], 0.06)), 3.0, 5.0, 0.6),
                  0.4, (0, 0, 0), 0.7, (1, 1, 1))
    conc = mixc(nt, math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", wheel, streak), 0.6), conc, (0.35, 0.34, 0.33), "MULTIPLY")
    conc = ao_grime(nt, conc, dist=0.6, amount=0.6)
    lk(nt, conc, b.inputs["Base Color"])
    lk(nt, maprange(nt, rough, 0.0, 1.0, 0.5, 0.9), b.inputs["Roughness"])
    lk(nt, bump(nt, diff, 0.15, 0.01), b.inputs["Normal"])
    M["conc_in"] = m

    # --- white plaster walls / ceiling
    for key, val, dirt in (("plaster", 2.3, 0.7), ("ceiling", 2.5, 0.45)):
        m, nt, b, _ = new_mat("M_" + key.capitalize())
        g = nd(nt, "ShaderNodeNewGeometry")
        mp = nd(nt, "ShaderNodeVectorMath", operation="SCALE")
        lk(nt, g.outputs["Position"], mp.inputs[0])
        mp.inputs["Scale"].default_value = 0.4
        d = img(nt, "white_plaster_02_diff_2k.jpg", mp.outputs[0], box_proj=True)
        col = mixc(nt, 0.35, huesat(nt, d, sat=0.12, val=val), (0.72, 0.71, 0.68))
        col = ao_grime(nt, col, dirt=(0.3, 0.28, 0.25), dist=0.6, amount=dirt)
        lk(nt, col, b.inputs["Base Color"])
        setp(b, rough=0.88)
        lk(nt, bump(nt, d, 0.08, 0.004), b.inputs["Normal"])
        M[key] = m

    # --- green epoxy garage floor with worn patches
    m, nt, b, _ = new_mat("M_Epoxy")
    p, _ = geo(nt)
    uv = floor_uv(nt, 1 / 2.2)
    xy = comb(nt, p[0], p[1])
    conc = huesat(nt, img(nt, "concrete_floor_worn_001_diff_2k.jpg", uv), sat=0.2, val=1.5)
    var = noise(nt, xy, 0.6, 4.0, 0.5)
    green = mixc(nt, var, (0.03, 0.135, 0.07), (0.045, 0.18, 0.095))
    worn = math_(nt, "MULTIPLY",
                 ramp(nt, noise(nt, xy, 0.28, 8.0, 0.62), 0.6, (0, 0, 0), 0.64, (1, 1, 1)),
                 ramp(nt, noise(nt, xy, 5.0, 4.0, 0.6), 0.32, (0, 0, 0), 0.5, (1, 1, 1)))
    col = mixc(nt, worn, green, conc)
    ax = math_(nt, "ABSOLUTE", p[0])
    wheel = math_(nt, "MULTIPLY", maprange(nt, ax, 0.4, 0.9, 0.0, 1.0), maprange(nt, ax, 1.9, 2.4, 1.0, 0.0))
    streak = ramp(nt, noise(nt, comb(nt, math_(nt, "MULTIPLY", p[0], 5.0), math_(nt, "MULTIPLY", p[1], 0.05)), 3.0, 4.0, 0.6),
                  0.45, (0, 0, 0), 0.75, (1, 1, 1))
    col = mixc(nt, math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", wheel, streak), 0.45), col, (0.3, 0.3, 0.3), "MULTIPLY")
    col = ao_grime(nt, col, dist=0.5, amount=0.5)
    lk(nt, col, b.inputs["Base Color"])
    r = maprange(nt, noise(nt, xy, 1.5, 4.0, 0.6), 0.3, 0.7, 0.08, 0.32)
    lk(nt, mixc(nt, worn, r, (0.85, 0.85, 0.85)), b.inputs["Roughness"])
    setp(b, coat=0.25, coat_rough=0.08)
    lk(nt, bump(nt, worn, 0.15, 0.002), b.inputs["Normal"])
    M["epoxy"] = m

    # --- road-marking decals (alpha-worn paint)
    for key, colr, rgh in (("yellow", (0.62, 0.38, 0.02), 0.6), ("whiteline", (0.7, 0.7, 0.68), 0.55),
                           ("bluewalk", (0.02, 0.12, 0.5), 0.25)):
        m, nt, b, _ = new_mat("M_" + key.capitalize())
        p, _ = geo(nt)
        xy = comb(nt, p[0], p[1])
        wear = ramp(nt, noise(nt, xy, 3.0, 6.0, 0.65), 0.38 if key == "yellow" else 0.25, (0, 0, 0),
                    0.62 if key == "yellow" else 0.45, (1, 1, 1))
        lk(nt, wear, b.inputs["Alpha"])
        lk(nt, ao_grime(nt, mixc(nt, 0.25, (*colr, 1), ramp(nt, noise(nt, xy, 20.0), 0.3, (0.6, 0.6, 0.6), 0.7, (1, 1, 1)), "MULTIPLY"),
                        dist=0.4, amount=0.4), b.inputs["Base Color"])
        setp(b, rough=rgh, coat=0.2 if key == "bluewalk" else 0.0)
        M[key] = m

    # --- yellow/black hazard stripes
    m, nt, b, _ = new_mat("M_Hazard")
    p, _ = geo(nt)
    s = math_(nt, "ADD", math_(nt, "ADD", p[0], p[1]), p[2])
    band = math_(nt, "GREATER_THAN", math_(nt, "FRACT", math_(nt, "DIVIDE", s, 0.3)), 0.5)
    col = mixc(nt, band, (0.75, 0.5, 0.0), (0.015, 0.015, 0.015))
    col = mixc(nt, 0.4, col, ramp(nt, noise(nt, comb(nt, p[0], p[1], p[2]), 6.0, 5.0), 0.35, (0.55, 0.55, 0.55), 0.7, (1, 1, 1)), "MULTIPLY")
    lk(nt, ao_grime(nt, col, dist=0.3, amount=0.5), b.inputs["Base Color"])
    setp(b, rough=0.5)
    M["hazard"] = m

    # --- red/white boom arm
    m, nt, b, _ = new_mat("M_Boom")
    p, _ = geo(nt)
    band = math_(nt, "GREATER_THAN", math_(nt, "FRACT", math_(nt, "DIVIDE", p[0], 0.6)), 0.5)
    lk(nt, mixc(nt, band, (0.8, 0.8, 0.78), (0.6, 0.02, 0.02)), b.inputs["Base Color"])
    setp(b, rough=0.35)
    M["boom"] = m

    # --- paving outside
    m, nt, b, _ = new_mat("M_Paving")
    uv = floor_uv(nt, 1 / 2.4)
    d = img(nt, "large_grey_tiles_diff_2k.jpg", uv)
    lk(nt, ao_grime(nt, huesat(nt, d, sat=0.6, val=1.05), dist=0.6, amount=0.5), b.inputs["Base Color"])
    lk(nt, maprange(nt, img(nt, "large_grey_tiles_rough_2k.jpg", uv, data=True), 0, 1, 0.55, 0.95), b.inputs["Roughness"])
    lk(nt, bump(nt, d, 0.3, 0.01), b.inputs["Normal"])
    M["paving"] = m

    # --- building facade: beige tile with a grid of windows
    m, nt, _b, out = new_mat("M_Facade")
    nt.nodes.remove(_b)
    u, v = wall_uv(nt)
    fx = math_(nt, "FRACT", math_(nt, "DIVIDE", u, 3.6))
    fz = math_(nt, "FRACT", math_(nt, "DIVIDE", v, 3.3))
    win = math_(nt, "MULTIPLY",
                math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", fx, 0.2), math_(nt, "LESS_THAN", fx, 0.8)),
                math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", fz, 0.28), math_(nt, "LESS_THAN", fz, 0.82)))
    frame = math_(nt, "MULTIPLY",
                  math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", fx, 0.185), math_(nt, "LESS_THAN", fx, 0.815)),
                  math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", fz, 0.265), math_(nt, "LESS_THAN", fz, 0.835)))
    wall = nd(nt, "ShaderNodeBsdfPrincipled")
    br = nd(nt, "ShaderNodeTexBrick", offset=0.0)
    lk(nt, comb(nt, u, v), br.inputs["Vector"])
    br.inputs["Color1"].default_value = (0.5, 0.44, 0.35, 1)
    br.inputs["Color2"].default_value = (0.56, 0.5, 0.4, 1)
    br.inputs["Mortar"].default_value = (0.4, 0.36, 0.3, 1)
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Brick Width"].default_value = 0.6
    br.inputs["Row Height"].default_value = 0.3
    lk(nt, ao_grime(nt, br.outputs["Color"], dist=0.5, amount=0.4), wall.inputs["Base Color"])
    wall.inputs["Roughness"].default_value = 0.7
    glass = nd(nt, "ShaderNodeBsdfPrincipled")
    glass.inputs["Base Color"].default_value = (0.03, 0.04, 0.045, 1)
    glass.inputs["Roughness"].default_value = 0.04
    glass.inputs["Specular IOR Level"].default_value = 0.9
    fr = nd(nt, "ShaderNodeBsdfPrincipled")
    fr.inputs["Base Color"].default_value = (0.75, 0.75, 0.73, 1)
    fr.inputs["Roughness"].default_value = 0.4
    mx1 = nd(nt, "ShaderNodeMixShader")
    lk(nt, frame, mx1.inputs[0])
    lk(nt, wall.outputs[0], mx1.inputs[1])
    lk(nt, fr.outputs[0], mx1.inputs[2])
    mx2 = nd(nt, "ShaderNodeMixShader")
    lk(nt, win, mx2.inputs[0])
    lk(nt, mx1.outputs[0], mx2.inputs[1])
    lk(nt, glass.outputs[0], mx2.inputs[2])
    lk(nt, mx2.outputs[0], out.inputs["Surface"])
    M["facade"] = m

    # --- foliage
    m, nt, b, out = new_mat("M_Leaves")
    p, _ = geo(nt)
    vec = comb(nt, p[0], p[1], p[2])
    leaf = noise(nt, vec, 25.0, 3.0, 0.7)
    col = ramp(nt, noise(nt, vec, 3.0, 4.0), 0.3, (0.025, 0.06, 0.015), 0.75, (0.08, 0.14, 0.03))
    col = mixc(nt, 0.5, col, ramp(nt, leaf, 0.3, (0.5, 0.5, 0.5), 0.7, (1.2, 1.2, 1.1)), "MULTIPLY")
    col = ao_grime(nt, col, dirt=(0.05, 0.06, 0.04), dist=0.8, amount=0.8)
    lk(nt, col, b.inputs["Base Color"])
    setp(b, rough=0.6, sss=0.15)
    lk(nt, bump(nt, leaf, 0.9, 0.05), b.inputs["Normal"])
    M["leaves"] = m

    # leaf cards instanced by particles; per-instance colour variation
    m, nt, b, out = new_mat("M_Leaf")
    oi = nd(nt, "ShaderNodeObjectInfo")
    col = ramp(nt, oi.outputs["Random"], 0.0, (0.03, 0.07, 0.012), 1.0, (0.11, 0.17, 0.035))
    lk(nt, col, b.inputs["Base Color"])
    setp(b, rough=0.55, sss=0.0, spec=0.4)
    tr = nd(nt, "ShaderNodeBsdfTranslucent")
    lk(nt, col, tr.inputs["Color"])
    mx = nd(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.3
    lk(nt, b.outputs[0], mx.inputs[1])
    lk(nt, tr.outputs[0], mx.inputs[2])
    lk(nt, mx.outputs[0], out.inputs["Surface"])
    M["leaf"] = m
    M["bark"] = simple("M_Bark", (0.07, 0.055, 0.04), 0.9)
    M["soil"] = simple("M_Soil", (0.035, 0.06, 0.02), 0.95)

    # --- simple painted / misc materials
    M["steel_white"] = simple("M_SteelWhite", (0.72, 0.72, 0.7), 0.35, grime=0.4)
    M["steel_dark"] = simple("M_SteelDark", (0.04, 0.042, 0.045), 0.45)
    M["signband"] = simple("M_SignBand", (0.11, 0.15, 0.145), 0.4, grime=0.3)
    M["sign_white"] = simple("M_SignWhite", (0.8, 0.8, 0.78), 0.4)
    M["sign_red"] = simple("M_SignRed", (0.55, 0.015, 0.02), 0.4)
    M["sign_blue"] = simple("M_SignBlue", (0.01, 0.09, 0.42), 0.4)
    M["sign_orange"] = simple("M_SignOrange", (0.85, 0.22, 0.02), 0.45)
    M["sign_black"] = simple("M_SignBlack", (0.02, 0.02, 0.02), 0.45)
    M["grate"] = simple("M_Grate", (0.32, 0.31, 0.3), 0.55, metal=1.0, grime=0.6)
    M["slot"] = simple("M_Slot", (0.01, 0.01, 0.01), 0.9)
    M["pipe_red"] = simple("M_PipeRed", (0.5, 0.02, 0.02), 0.4)
    M["pipe_gray"] = simple("M_PipeGray", (0.45, 0.45, 0.45), 0.4, metal=0.6)
    M["tube"] = simple("M_Tube", (1, 1, 1), 0.3, emit=(1.0, 0.96, 0.9), emit_s=12.0)
    M["mirror"] = simple("M_Mirror", (0.9, 0.9, 0.9), 0.02, metal=1.0)
    M["machine"] = simple("M_Machine", (0.05, 0.055, 0.06), 0.35)
    M["screen"] = simple("M_Screen", (0.01, 0.02, 0.04), 0.1, emit=(0.2, 0.45, 1.0), emit_s=2.0)
    M["cabinet"] = simple("M_Cabinet", (0.62, 0.63, 0.62), 0.45, grime=0.5)
    M["car_black"] = simple("M_CarBlack", (0.008, 0.008, 0.01), 0.3, metal=0.5, coat=1.0)
    M["car_white"] = simple("M_CarWhite", (0.78, 0.78, 0.77), 0.3, coat=1.0)
    M["car_silver"] = simple("M_CarSilver", (0.55, 0.56, 0.57), 0.3, metal=1.0, coat=1.0)
    M["car_glass"] = simple("M_CarGlass", (0.01, 0.012, 0.014), 0.04)
    M["tire"] = simple("M_Tire", (0.018, 0.018, 0.018), 0.85)
    M["rim"] = simple("M_Rim", (0.6, 0.6, 0.62), 0.25, metal=1.0)
    M["taillight"] = simple("M_TailLight", (0.3, 0.0, 0.0), 0.2, emit=(1.0, 0.02, 0.01), emit_s=0.6)
    M["headlight"] = simple("M_HeadLight", (0.8, 0.8, 0.8), 0.05, metal=0.6)
    M["door"] = simple("M_Door", (0.45, 0.42, 0.38), 0.4, metal=0.3, grime=0.4)
    M["exit_sign"] = simple("M_ExitSign", (0.02, 0.4, 0.1), 0.3, emit=(0.1, 1.0, 0.25), emit_s=3.0)
    return M
