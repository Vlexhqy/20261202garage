# Builds the underground garage entrance scene. Run inside Blender:
#   python bl.py build_scene.py          (live Blender via MCP addon socket)
#   blender -b --python build_scene.py   (headless)
_D = r"D:\hqy\20261202\garage"
for _f in ("lib.py", "mats.py"):
    exec(open(_D + "\\" + _f, encoding="utf-8").read())

random.seed(7)
reset_scene()
M = build_materials()
M["paint_yellow"] = simple("M_PaintYellow", (0.75, 0.5, 0.0), 0.5, grime=0.4)
M["paint_black"] = simple("M_PaintBlack", (0.02, 0.02, 0.02), 0.5)

SLOPE_ANG = math.atan(SLOPE)
GX = 9.6          # garage half width
GY1 = 80.0        # garage back wall


def zc(y):
    return zf(y) + CLEAR_H


def grate(name, x0, x1, y0, y1, z, tilt=0.0, cname="Structure"):
    """Trench drain: dark slot plate plus galvanised bars running along y."""
    cy = (y0 + y1) / 2
    h = (y1 - y0) / 2
    verts, faces = [], []

    def add_box(xa, xb, ya, yb, za, zb):
        b = len(verts)
        verts.extend([(xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za),
                      (xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)])
        faces.extend([(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 5, b + 4),
                      (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)])

    x = x0 + 0.02
    while x < x1 - 0.02:
        add_box(x, x + 0.009, -h + 0.03, h - 0.03, 0.0, 0.03)
        x += 0.034
    for yy in (-h, h - 0.03):
        add_box(x0, x1, yy, yy + 0.03, 0.0, 0.032)
    bars = mesh_obj(name, verts, faces, M["grate"], cname)
    slot = box(name + "_slot", x0, x1, -h, h, -0.004, 0.004, M["slot"], cname)
    for ob in (bars, slot):
        ob.location = (0, cy, z)
        ob.rotation_euler = (tilt, 0, 0)
    return bars


# ---------------------------------------------------------------- floors
strip("Floor_Approach", -W2, W2, -8.0, 0.0, lambda y: 0.0, M["conc_out"], step=1.0)
strip("Floor_Ramp_Open", -W2, W2, 0.0, PORTAL_Y, zf, M["conc_out"])
strip("Floor_Ramp_Covered", -W2, W2, PORTAL_Y, 40.6, zf, M["conc_in"])
grate("Drain_Portal", -W2, W2, 23.15, 23.45, zf(23.3) - 0.012, tilt=-SLOPE_ANG)
grate("Drain_Garage", -W2, W2, 40.6, 40.9, ZG - 0.012)

for i, y0 in enumerate(range(14, 38, 4)):
    y1 = min(y0 + 2.2, 37.8)
    strip(f"Line_Center_{i}", -0.06, 0.06, y0, y1, lambda y: zf(y) + 0.004, M["yellow"], cname="Markings", step=0.5)

# ---------------------------------------------------------------- open ramp walls
for s, side in ((-1, "L"), (1, "R")):
    box(f"Wall_Ramp_{side}", s * W2, s * (W2 + 0.3), -0.3, PORTAL_Y + 0.4, -3.6, 1.0, M["stone"])
    box(f"Coping_{side}", s * (W2 - 0.04), s * (W2 + 0.34), -0.34, PORTAL_Y + 0.4, 1.0, 1.07, M["coping"], bevel=0.008)

# ---------------------------------------------------------------- portal
lintel_z = zf(PORTAL_Y) + CLEAR_H
box("Portal_Lintel", -W2, W2, 23.96, 24.4, lintel_z, lintel_z + 0.2, M["steel_dark"])
box("Portal_SignBand", -W2, W2, 23.92, 24.4, lintel_z + 0.2, lintel_z + 0.68, M["signband"], bevel=0.01)
band_top = lintel_z + 0.68
box("Portal_Stone", -W2, W2, 24.0, 24.4, band_top, 1.0, M["stone"])
box("Portal_Coping", -(W2 + 0.34), W2 + 0.34, 23.94, 24.5, 1.0, 1.07, M["coping"], bevel=0.008)

icon_z = lintel_z + 0.44
icons = [("2.2m", "ring", 0.085), ("5", "ring", 0.17), ("P", "blue", 0.21), ("15t", "ring", 0.1), ("B1", "blue", 0.13)]
for i, (label, kind, size) in enumerate(icons):
    x = -2.6 + i * 0.58
    if kind == "ring":
        cylinder(f"Icon{i}_Ring", (x, 23.915, icon_z), (x, 23.905, icon_z), 0.18, M["sign_red"], "Signs", seg=48)
        cylinder(f"Icon{i}_Face", (x, 23.905, icon_z), (x, 23.900, icon_z), 0.14, M["sign_white"], "Signs", seg=48)
        text_obj(f"Icon{i}_Text", label, (x, 23.897, icon_z), size, M["sign_black"])
    else:
        cylinder(f"Icon{i}_Face", (x, 23.915, icon_z), (x, 23.900, icon_z), 0.18, M["sign_blue"], "Signs", seg=48)
        text_obj(f"Icon{i}_Text", label, (x, 23.897, icon_z), size, M["sign_white"])
text_obj("Portal_Text", "地下车库  →", (1.75, 23.912, icon_z), 0.3, M["sign_white"], font=FONT_CN)
box("Portal_OrangeSign", -3.05, -2.05, 23.965, 23.995, band_top + 0.16, band_top + 0.5, M["sign_orange"], "Signs", bevel=0.005)
text_obj("Portal_OrangeText", "地下停车场", (-2.55, 23.962, band_top + 0.33), 0.15, M["sign_white"], font=FONT_CN)

# ---------------------------------------------------------------- covered ramp
for s, side in ((-1, "L"), (1, "R")):
    box(f"Wall_Tunnel_{side}", s * W2, s * (W2 + 0.3), PORTAL_Y + 0.4, GARAGE_Y, ZG - 0.3, 0.0, M["plaster"])
ceil = strip("Tunnel_Ceiling", -W2, W2, PORTAL_Y, GARAGE_Y, zc, M["ceiling"], "Roof", flip=True)
sol = ceil.modifiers.new("Solidify", "SOLIDIFY")
sol.thickness = 0.3
sol.offset = -1.0

for i, y in enumerate(range(26, 38, 3)):
    p0 = (0, y - 0.6, zc(y - 0.6) - 0.05)
    p1 = (0, y + 0.6, zc(y + 0.6) - 0.05)
    beam(f"Tunnel_Tube_{i}", p0, p1, 0.12, 0.05, M["tube"], "Lights")
    ld = bpy.data.lights.new(f"Tunnel_Light_{i}", "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = 0.12, 1.2
    ld.energy = 40
    ld.color = (1.0, 0.96, 0.9)
    lo = bpy.data.objects.new(ld.name, ld)
    lo.location = (0, y, zc(y) - 0.1)
    lo.rotation_euler = (-SLOPE_ANG, 0, 0)
    link(lo, "Lights")
cylinder("Tunnel_Pipe_Gray", (-3.0, 24.6, zc(24.6) - 0.15), (-3.0, 38.1, zc(38.1) - 0.15), 0.07, M["pipe_gray"], "Services")
cylinder("Tunnel_Conduit", (2.9, 24.6, zc(24.6) - 0.08), (2.9, 38.1, zc(38.1) - 0.08), 0.035, M["pipe_gray"], "Services")

# ---------------------------------------------------------------- barrier island + gate
isl_top = zf(37.0) + 0.18
box("Island", -W2, -2.3, 35.6, GARAGE_Y - 0.05, zf(35.6) - 0.3, isl_top, M["hazard"], "Barrier", bevel=0.02)
box("Island_Top", -W2, -2.33, 35.63, GARAGE_Y - 0.08, isl_top - 0.005, isl_top + 0.01, M["conc_in"], "Barrier")
box("Card_Machine", -2.95, -2.6, 36.2, 36.5, isl_top, isl_top + 1.25, M["machine"], "Barrier", bevel=0.02)
box("Card_Screen", -2.606, -2.596, 36.26, 36.44, isl_top + 0.85, isl_top + 1.08, M["screen"], "Barrier")
box("Gate_Cabinet", -2.95, -2.6, 37.4, 37.75, isl_top, isl_top + 1.0, M["hazard"], "Barrier", bevel=0.02)
box("Gate_Cap", -2.97, -2.58, 37.38, 37.77, isl_top + 1.0, isl_top + 1.04, M["machine"], "Barrier", bevel=0.01)
beam("Gate_Boom", (-2.6, 37.575, isl_top + 0.88), (1.7, 37.575, isl_top + 0.88), 0.06, 0.09, M["boom"], "Barrier")

x = -W2
k = 0
while x < W2 - 0.01:
    x1 = min(x + 0.5, W2)
    box(f"Bump_{k}", x + 0.005, x1 - 0.005, 41.2, 41.55, ZG - 0.02, ZG + 0.05,
        M["paint_yellow"] if k % 2 == 0 else M["paint_black"], "Markings", bevel=0.025, seg=3)
    x = x1
    k += 1

for _f in ("part_garage.py", "part_context.py"):
    exec(open(_D + "\\" + _f, encoding="utf-8").read())
