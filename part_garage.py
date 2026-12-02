# Garage interior and parked cars. Executed from build_scene.py.

box("Garage_Floor", -GX, GX, 40.9, GY1, ZG - 0.3, ZG, M["epoxy"], "Garage")
box("Garage_Floor_L", -GX, -W2, 38.5, 40.9, ZG - 0.3, ZG, M["epoxy"], "Garage")
box("Garage_Floor_R", W2, GX, 38.5, 40.9, ZG - 0.3, ZG, M["epoxy"], "Garage")
box("Garage_Ceiling", -GX - 0.3, GX + 0.3, GARAGE_Y, GY1 + 0.3, GARAGE_CEIL, GARAGE_CEIL + 0.3, M["ceiling"], "Roof")
box("Garage_Wall_L", -GX - 0.3, -GX, GARAGE_Y, GY1, ZG - 0.3, 0.0, M["plaster"], "Garage")
box("Garage_Wall_R", GX, GX + 0.3, GARAGE_Y, GY1, ZG - 0.3, 0.0, M["plaster"], "Garage")
box("Garage_Wall_Back", -GX - 0.3, GX + 0.3, GY1, GY1 + 0.3, ZG - 0.3, 0.0, M["plaster"], "Garage")
box("Garage_Wall_FL", -GX - 0.3, -W2, GARAGE_Y, 38.5, ZG - 0.3, 0.0, M["plaster"], "Garage")
box("Garage_Wall_FR", W2, GX + 0.3, GARAGE_Y, 38.5, ZG - 0.3, 0.0, M["plaster"], "Garage")
box("Garage_EntryBeam", -W2, W2, GARAGE_Y, 38.8, ZG + CLEAR_H, 0.0, M["plaster"], "Garage")
box("Garage_Sign", -1.0, 1.0, 38.15, 38.18, ZG + 1.95, ZG + 2.25, M["sign_blue"], "Signs", bevel=0.004)
text_obj("Garage_SignText", "B1  停车场  ↑", (0, 38.145, ZG + 2.1), 0.17, M["sign_white"], font=FONT_CN)

col_x = (-3.75, 3.75)
col_y = [43.0 + 8.4 * k for k in range(5)]
for yc in col_y:
    box(f"Beam_X_{yc:.0f}", -GX, GX, yc - 0.25, yc + 0.25, GARAGE_CEIL - 0.55, GARAGE_CEIL, M["ceiling"], "Garage")
for xc in col_x:
    box(f"Beam_Y_{xc:+.0f}", xc - 0.2, xc + 0.2, 38.8, GY1, GARAGE_CEIL - 0.55, GARAGE_CEIL, M["ceiling"], "Garage")
    for yc in col_y:
        box(f"Column_{xc:+.0f}_{yc:.0f}", xc - 0.3, xc + 0.3, yc - 0.3, yc + 0.3, ZG, GARAGE_CEIL - 0.5,
            M["plaster"], "Garage", bevel=0.01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = xc + sx * 0.3, yc + sy * 0.3
                box("Guard", cx, cx + sx * 0.012, cy, cy - sy * 0.16, ZG + 0.05, ZG + 1.65, M["hazard"], "Garage")
                box("Guard", cx, cx - sx * 0.16, cy, cy + sy * 0.012, ZG + 0.05, ZG + 1.65, M["hazard"], "Garage")

li = 0
for xl, ys in ((0.0, range(42, 80, 4)), (-7.0, range(43, 80, 5)), (7.0, range(43, 80, 5))):
    for y in ys:
        box(f"Garage_Tube_{li}", xl - 0.06, xl + 0.06, y - 0.6, y + 0.6, GARAGE_CEIL - 0.64, GARAGE_CEIL - 0.59,
            M["tube"], "Lights")
        ld = bpy.data.lights.new(f"Garage_Light_{li}", "AREA")
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = 0.12, 1.2
        ld.energy = 55
        ld.color = (1.0, 0.97, 0.92)
        lo = bpy.data.objects.new(ld.name, ld)
        lo.location = (xl, y, GARAGE_CEIL - 0.66)
        link(lo, "Lights")
        li += 1

for xp in (-1.8, 5.6):
    cylinder(f"Sprinkler_{xp:+.0f}", (xp, 38.6, GARAGE_CEIL - 0.72), (xp, GY1 - 0.1, GARAGE_CEIL - 0.72), 0.05,
             M["pipe_red"], "Services")
box("Duct", 2.3, 2.95, 38.85, GY1 - 0.1, GARAGE_CEIL - 0.95, GARAGE_CEIL - 0.6, M["pipe_gray"], "Services", bevel=0.01)

for i, y0 in enumerate(range(42, 79, 3)):
    box(f"G_Center_{i}", -0.06, 0.06, y0, y0 + 1.6, ZG, ZG + 0.003, M["yellow"], "Markings")
box("Walkway_Blue", 2.1, 3.0, 41.7, GY1 - 0.5, ZG, ZG + 0.003, M["bluewalk"], "Markings")
for xa in (2.02, 3.0):
    box("Walkway_Edge", xa, xa + 0.08, 41.7, GY1 - 0.5, ZG, ZG + 0.004, M["whiteline"], "Markings")
for yc in col_y[:-1]:
    for s in (-1, 1):
        for j in range(4):
            yl = yc + 0.3 + 2.6 * j
            box("Stall_Line", s * 4.1, s * 9.45, yl - 0.05, yl + 0.05, ZG, ZG + 0.003, M["whiteline"], "Markings")


def arrow(name, x, y, z, length=4.0, w=0.18, head=0.6):
    v = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, length - head, 0), (head / 2, length - head, 0),
         (0, length, 0), (-head / 2, length - head, 0), (-w / 2, length - head, 0)]
    ob = mesh_obj(name, v, [(0, 1, 2, 6), (6, 2, 3, 4, 5)], M["whiteline"], "Markings")
    ob.location = (x, y, z)
    return ob


arrow("Arrow_1", -1.6, 45.0, ZG + 0.004)
arrow("Arrow_2", -1.6, 61.0, ZG + 0.004)

mir = ico("Convex_Mirror", (3.75 - 0.36, col_y[1], ZG + 2.15), 0.35, M["mirror"], "Garage", subdiv=4)
mir.scale = (0.18, 1.0, 1.0)
cylinder("Mirror_Rim", (3.75 - 0.31, col_y[1], ZG + 2.15), (3.75 - 0.35, col_y[1], ZG + 2.15), 0.37,
         M["sign_orange"], "Garage", seg=48)
for yd in (64.0, 70.0):
    box("Door", GX - 0.03, GX, yd, yd + 1.2, ZG, ZG + 2.1, M["door"], "Garage")
box("Exit_Sign", GX - 0.06, GX, 66.8, 67.4, ZG + 2.25, ZG + 2.45, M["exit_sign"], "Garage")


CAR_TYPES = {
    # wheel x, wheel radius, body width, upper body outline (front -> rear), cabin outline, cabin width
    "sedan": (1.42, 0.33, 1.86, [(2.33, 0.32), (2.42, 0.56), (2.34, 0.8), (1.25, 0.98), (-1.85, 1.0), (-2.33, 0.97), (-2.42, 0.6), (-2.36, 0.32)],
              [(1.25, 0.96), (0.5, 1.4), (-0.85, 1.43), (-1.85, 0.98)], 1.6),
    "suv": (1.48, 0.37, 1.92, [(2.32, 0.36), (2.42, 0.62), (2.34, 0.96), (1.45, 1.08), (-2.3, 1.1), (-2.4, 0.95), (-2.43, 0.62), (-2.36, 0.36)],
            [(1.45, 1.06), (0.8, 1.66), (-2.05, 1.7), (-2.28, 1.08)], 1.72),
}


def prism(name, prof, width, mats, cname="Cars"):
    n = len(prof)
    hw = width / 2
    verts = [(x, -hw, z) for x, z in prof] + [(x, hw, z) for x, z in prof]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = mesh_obj(name, verts, faces, mats[0], cname)
    for m in mats[1:]:
        ob.data.materials.append(m)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def car(name, cx, cy, cz, yaw, paint, kind="sedan"):
    wx, wr, wd, upper, cabin, cw = CAR_TYPES[kind]
    root = bpy.data.objects.new(name, None)
    root.location = (cx, cy, cz)
    root.rotation_euler = (0, 0, yaw)
    root["kind"] = kind
    root["paint"] = paint.name
    link(root, "Cars")
    # body outline with wheel-arch cut-outs along the bottom edge (rear -> front)
    bottom_z = upper[-1][1]
    prof = list(upper)
    for c in (-wx, wx):
        r = wr + 0.06
        for t in range(13):
            a = math.pi - math.pi * t / 12
            prof.append((c + r * math.cos(a), wr + 0.02 + r * math.sin(a)))
    prof.append((upper[0][0], bottom_z))
    body = prism(name + "_Body", prof[:-1], wd, [paint])
    bv = body.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.08, 4, "ANGLE", math.radians(40)
    cab = prism(name + "_Cabin", cabin, cw, [M["car_glass"], paint])
    for p in cab.data.polygons:
        if p.normal.z > 0.9:
            p.material_index = 1
    bv = cab.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.05, 3, "ANGLE"
    parts = [body, cab]
    for sx in (-wx, wx):
        for sy in (-1, 1):
            parts.append(cylinder(name + "_Tire", (sx, sy * (wd / 2 - 0.25), wr), (sx, sy * (wd / 2 - 0.02), wr), wr, M["tire"], "Cars", seg=32))
            parts.append(cylinder(name + "_Rim", (sx, sy * (wd / 2 - 0.02), wr), (sx, sy * (wd / 2 - 0.01), wr), wr * 0.62, M["rim"], "Cars", seg=32))
    hz = upper[2][1] - 0.08
    for sy in (-1, 1):
        parts.append(box(name + "_Head", upper[2][0] - 0.02, upper[2][0] + 0.06, sy * 0.45, sy * 0.82, hz - 0.06, hz + 0.06, M["headlight"], "Cars", bevel=0.02))
        parts.append(box(name + "_Tail", upper[5][0] - 0.06, upper[5][0] + 0.03, sy * 0.5, sy * 0.88, upper[5][1] - 0.18, upper[5][1] - 0.06, M["taillight"], "Cars", bevel=0.02))
    for p in parts:
        p.parent = root
    return root


paints = {"b": M["car_black"], "w": M["car_white"], "s": M["car_silver"]}
for side, bay, stall, c in ((-1, 0, 0, "b"), (-1, 0, 2, "s"), (1, 0, 0, "w"), (1, 0, 1, "b"),
                            (-1, 1, 1, "w"), (1, 1, 2, "s"), (-1, 2, 0, "b"), (1, 2, 1, "w"), (-1, 3, 2, "s")):
    yc = col_y[bay] + 0.3 + 1.3 + 2.6 * stall
    car(f"Car_G_{side}_{bay}_{stall}", side * 6.85, yc, ZG, 0.0 if side < 0 else math.pi, paints[c],
        "suv" if (bay + stall) % 2 == 0 else "sedan")
for i, (yy, c) in enumerate(((11.5, "w"), (14.3, "s"), (17.1, "w"))):
    car(f"Car_Out_{i}", 7.6, yy, 0.0, math.pi, paints[c], "sedan" if i != 1 else "suv")
