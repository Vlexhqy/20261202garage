# Canopy, surroundings, world, cameras and render settings. Executed from build_scene.py.

frames_y = [-0.2, 4.4, 9.0, 13.6]
xl, xr = -(W2 + 0.15), W2 + 0.15
zl, zr = 4.7, 3.95
for i, y in enumerate(frames_y):
    beam(f"Canopy_PostL_{i}", (xl, y, 1.07), (xl, y, zl), 0.2, 0.2, M["steel_white"], "Canopy")
    beam(f"Canopy_PostR_{i}", (xr, y, 1.07), (xr, y, zr), 0.2, 0.2, M["steel_white"], "Canopy")
    beam(f"Canopy_Rafter_{i}", (xl - 0.4, y, zl + 0.05), (xr + 0.4, y, zr + 0.05), 0.15, 0.32, M["steel_white"], "Canopy")
for x, z in ((xl, zl + 0.05), (xr, zr + 0.05)):
    beam("Canopy_Edge", (x, frames_y[0] - 0.4, z), (x, frames_y[-1] + 0.4, z), 0.15, 0.3, M["steel_white"], "Canopy")


def zline(x):
    return zl + (zr - zl) * (x - xl) / (xr - xl) + 0.27


for x in (-1.65, 0.0, 1.65):
    beam("Canopy_Purlin", (x, frames_y[0] - 0.4, zline(x)), (x, frames_y[-1] + 0.4, zline(x)), 0.1, 0.12,
         M["steel_white"], "Canopy")
for i in range(len(frames_y) - 1):
    a, b = (xl, xr) if i % 2 == 0 else (xr, xl)
    beam("Canopy_Brace", (a, frames_y[i], zline(a)), (b, frames_y[i + 1], zline(b)), 0.08, 0.08, M["steel_white"], "Canopy")

# ---------------------------------------------------------------- surroundings
# Ground over the tunnel and garage footprint goes to the "Roof" collection so it can be hidden as a unit.
W_O, GX_O, GY_E = W2 + 0.3, GX + 0.3, GY1 + 0.3
for s, side in ((-1, "L"), (1, "R")):
    box(f"Ground_{side}_Front", s * W_O, s * 60, -60, GARAGE_Y, -0.3, 0.0, M["paving"], "Context")
    box(f"Ground_{side}_Back", s * W_O, s * 60, GY_E, 110, -0.3, 0.0, M["paving"], "Context")
    box(f"Ground_{side}_Side", s * GX_O, s * 60, GARAGE_Y, GY_E, -0.3, 0.0, M["paving"], "Context")
    box(f"Roof_Ground_{side}", s * W_O, s * GX_O, GARAGE_Y, GY_E, -0.3, 0.0, M["paving"], "Roof")
box("Ground_Front", -W_O, W_O, -60, -8.0, -0.3, 0.0, M["paving"], "Context")
box("Roof_Deck_Tunnel", -W_O, W_O, PORTAL_Y + 0.4, GARAGE_Y, -0.3, 0.0, M["soil"], "Roof")
box("Roof_Deck_Garage", -W_O, W_O, GARAGE_Y, GY_E, -0.3, 0.0, M["soil"], "Roof")
box("Ground_Deck_Back", -W_O, W_O, GY_E, 110, -0.3, 0.0, M["soil"], "Context")
leaf_v = [(0, 0, 0), (0.45, 0.22, 0.03), (1.0, 0, 0), (0.45, -0.22, 0.03)]
leaf_ob = mesh_obj("LeafCard", leaf_v, [(0, 3, 2, 1)], M["leaf"], "Context")
leaf_ob.location = (0, 0, -60)


def leaf_settings(name, count, size):
    ps = bpy.data.particles.new(name)
    ps.type = "HAIR"
    ps.use_advanced_hair = True
    ps.count = count
    ps.hair_length = 0.2
    ps.emit_from = "FACE"
    ps.use_modifier_stack = True
    ps.render_type = "OBJECT"
    ps.instance_object = leaf_ob
    ps.particle_size = size
    ps.size_random = 0.6
    ps.use_rotations = True
    ps.rotation_mode = "NOR"
    ps.rotation_factor_random = 0.8
    ps.phase_factor_random = 2.0
    ps.display_percentage = 5
    return ps


def add_leaves(ob, ps):
    ob.modifiers.new("Leaves", "PARTICLE_SYSTEM")
    ob.particle_systems[-1].settings = ps
    ob.particle_systems[-1].seed = random.randint(0, 9999)


PS_CROWN = leaf_settings("PS_Crown", 1800, 0.17)
PS_HEDGE = leaf_settings("PS_Hedge", 9000, 0.11)

hedge = box("Hedge_Portal", -W2, W2, 24.6, 25.9, 0.0, 1.35, M["leaves"], "Context", bevel=0.25, seg=2)
add_displace(hedge, 0.25, 0.35, 3)
add_leaves(hedge, PS_HEDGE)

box("Bldg_L_Upper", -26, -6.2, -24, 21, 5.3, 22, M["facade"], "Context")
box("Bldg_L_Band", -26, -6.1, -24, 21, 4.4, 5.3, M["plaster"], "Context")
box("Bldg_L_Back", -26, -9.6, -24, 21, 0.0, 4.4, M["facade"], "Context")
for k in range(11):
    yk = -22 + 4.2 * k
    box(f"Bldg_L_Column_{k}", -6.95, -6.45, yk - 0.25, yk + 0.25, 0.0, 4.4, M["plaster"], "Context", bevel=0.01)
box("Bldg_Back", -14, 14, 92, 106, 0.0, 30, M["facade"], "Context")
box("Bldg_R", 20, 38, 22, 50, 0.0, 18, M["facade"], "Context")
box("Cabinet_1", 4.0, 4.6, 3.0, 4.2, 0.0, 1.6, M["cabinet"], "Context", bevel=0.01)
box("Cabinet_2", 4.0, 4.6, 4.4, 5.6, 0.0, 1.4, M["cabinet"], "Context", bevel=0.01)


def tree(name, x, y, h, r):
    top = Vector((x + random.uniform(-0.3, 0.3), y + random.uniform(-0.3, 0.3), h * 0.55))
    cylinder(name + "_Trunk", (x, y, 0), top, 0.17, M["bark"], "Context", seg=10)
    for k in range(9):
        a = random.uniform(0, 2 * math.pi)
        d = random.uniform(0.2, r * 0.7)
        loc = Vector((x + math.cos(a) * d, y + math.sin(a) * d, h * random.uniform(0.6, 0.9)))
        if k < 4:
            cylinder(f"{name}_Branch{k}", top, top.lerp(loc, 0.8), 0.07, M["bark"], "Context", seg=8)
        ob = ico(f"{name}_Crown{k}", loc, r * random.uniform(0.42, 0.62), M["leaves"], "Context", subdiv=3)
        add_displace(ob, r * 0.3, 0.45, 1)
        add_leaves(ob, PS_CROWN)


for i, (x, y, h, r) in enumerate(((-5.0, -4.0, 8.5, 2.6), (-5.3, 8.5, 9.5, 3.0), (-5.0, 19.0, 8.0, 2.5),
                                  (5.6, 0.5, 7.5, 2.4), (11.0, 9.0, 9.0, 3.0), (6.5, 27.5, 8.5, 2.8),
                                  (-2.0, 31.0, 9.0, 3.0), (3.5, 34.0, 10.0, 3.2), (-6.5, 28.0, 8.0, 2.6),
                                  (12.0, 30.0, 9.5, 3.0))):
    tree(f"Tree_{i}", x, y, h, r)

# ---------------------------------------------------------------- world
world = bpy.data.worlds.new("World")
bpy.context.scene.world = world
try:
    world.use_nodes = True
except Exception:
    pass
wn = world.node_tree
wn.nodes.clear()
tc = wn.nodes.new("ShaderNodeTexCoord")
mp = wn.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, 0, math.radians(110))
env = wn.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(TEX, "urban_courtyard_02_4k.hdr"), check_existing=True)
bg = wn.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.0
wo = wn.nodes.new("ShaderNodeOutputWorld")
wn.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
wn.links.new(mp.outputs["Vector"], env.inputs["Vector"])
wn.links.new(env.outputs["Color"], bg.inputs["Color"])
wn.links.new(bg.outputs["Background"], wo.inputs["Surface"])

# ---------------------------------------------------------------- cameras (exposure stored per camera)
CAMS = {
    "CAM_01_RampTop": ((-0.8, -3.0, 1.55), (-0.3, 24.0, -1.7), 0.0),
    "CAM_02_Portal": ((-0.6, 14.5, zf(14.5) + 1.55), (0.0, 30.0, zf(24.0) + 0.9), 0.0),
    "CAM_03_Tunnel": ((-0.4, 27.0, zf(27.0) + 1.5), (-0.4, 40.0, ZG + 1.0), 1.0),
    "CAM_04_Barrier": ((0.4, 35.0, zf(35.0) + 1.5), (-0.6, 46.0, ZG + 0.9), 1.1),
    "CAM_05_Garage": ((1.0, 42.8, ZG + 1.5), (0.4, 70.0, ZG + 1.1), 0.9),
    "CAM_00_Overview": ((8.0, -15.0, 12.0), (-0.5, 15.0, -1.5), 0.0),
}
for name, (loc, tgt, ev) in CAMS.items():
    cd = bpy.data.cameras.new(name)
    cd.lens = 26
    cd.sensor_width = 34.6
    cd.sensor_fit = "HORIZONTAL"
    cd.clip_start = 0.05
    cd.clip_end = 500
    co = bpy.data.objects.new(name, cd)
    co.location = loc
    look_at(co, tgt)
    co["exposure"] = ev
    link(co, "Cameras")
bpy.context.scene.camera = bpy.data.objects["CAM_01_RampTop"]

# ---------------------------------------------------------------- render settings
sc = bpy.context.scene
sc.render.engine = "CYCLES"
cyc = sc.cycles
cyc.device = "CPU"
cyc.samples = 160
cyc.use_adaptive_sampling = True
cyc.adaptive_threshold = 0.02
cyc.use_denoising = True
try:
    cyc.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
cyc.max_bounces = 8
cyc.diffuse_bounces = 4
cyc.glossy_bounces = 4
cyc.transparent_max_bounces = 8
cyc.sample_clamp_indirect = 8.0
sc.render.resolution_x = 1600
sc.render.resolution_y = 1200
sc.render.resolution_percentage = 100
try:
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
except Exception:
    pass

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(_D, "garage_entrance.blend"))
print("objects:", len(bpy.data.objects), "materials:", len(bpy.data.materials), "ZG=%.2f" % ZG)
