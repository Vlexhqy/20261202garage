import bpy
import bmesh
import math
import os
import random
from mathutils import Matrix, Vector

BASE = r"D:\hqy\20261202\garage"
TEX = os.path.join(BASE, "tex")
FONT_CN = r"C:\Windows\Fonts\simhei.ttf"
FONT_EN = r"C:\Windows\Fonts\arialbd.ttf"

# Ramp profile: ground at z=0 for y<=0, slope eases in over 4 m, 13 % main slope,
# eases out between y=34 and y=38 onto the garage floor.
SLOPE = 0.13
W2 = 3.3            # half clear width of the ramp
PORTAL_Y = 24.0
CLEAR_H = 2.3       # clear height of the covered ramp
GARAGE_Y = 38.2     # garage front wall line


def zf(y):
    s = SLOPE
    if y <= 0:
        return 0.0
    if y <= 4:
        return -s * y * y / 8.0
    if y <= 34:
        return -s * 2.0 - s * (y - 4.0)
    if y <= 38:
        t = y - 34.0
        return -s * 2.0 - s * 30.0 - (s * t - s * t * t / 8.0)
    return zf(38.0)


ZG = zf(38.0)       # garage floor level (about -4.42)
GARAGE_CEIL = ZG + 3.0


def reset_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras,
                 bpy.data.lights, bpy.data.images, bpy.data.node_groups, bpy.data.worlds,
                 bpy.data.textures):
        for b in list(coll):
            try:
                coll.remove(b)
            except Exception:
                pass
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for f in list(bpy.data.fonts):
        if f.users == 0:
            try:
                bpy.data.fonts.remove(f)
            except Exception:
                pass


def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def link(obj, cname):
    coll(cname).objects.link(obj)
    return obj


def mesh_obj(name, verts, faces, mat=None, cname="Structure", smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    return link(ob, cname)


def box(name, x0, x1, y0, y1, z0, z1, mat=None, cname="Structure", bevel=0.0, seg=2):
    xa, xb = sorted((x0, x1))
    ya, yb = sorted((y0, y1))
    za, zb = sorted((z0, z1))
    v = [(xa, ya, za), (xb, ya, za), (xb, yb, za), (xa, yb, za),
         (xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mesh_obj(name, v, f, mat, cname)
    if bevel > 0:
        m = ob.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = seg
        m.limit_method = "ANGLE"
        m.harden_normals = False
    return ob


def strip(name, x0, x1, y0, y1, zfunc, mat=None, cname="Structure", step=0.25, nx=1, flip=False):
    """Surface spanning x0..x1, y0..y1 with height zfunc(y) (and optionally x)."""
    ny = max(1, int(math.ceil((y1 - y0) / step)))
    verts, faces = [], []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            verts.append((x, y, zfunc(y)))
    row = nx + 1
    for j in range(ny):
        for i in range(nx):
            a = j * row + i
            q = (a, a + 1, a + 1 + row, a + row)
            faces.append(tuple(reversed(q)) if flip else q)
    return mesh_obj(name, verts, faces, mat, cname)


def cylinder(name, p0, p1, r, mat=None, cname="Structure", seg=16, cap=True):
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    length = axis.length
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r, depth=length)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = (p0 + p1) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = axis.normalized().to_track_quat("Z", "Y")
    if mat is not None:
        me.materials.append(mat)
    return link(ob, cname)


def beam(name, p0, p1, w, h, mat=None, cname="Structure", bevel=0.01):
    """Rectangular section member between two points (w across, h vertical-ish)."""
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    L = axis.length
    ob = box(name, -w / 2, w / 2, -h / 2, h / 2, 0, L, mat, cname, bevel=bevel, seg=1)
    ob.location = p0
    ob.rotation_mode = "QUATERNION"
    zax = axis.normalized()
    up = Vector((0, 0, 1)) if abs(zax.z) < 0.99 else Vector((0, 1, 0))
    yax = (up - zax * up.dot(zax)).normalized()
    xax = yax.cross(zax)
    ob.rotation_quaternion = Matrix((xax, yax, zax)).transposed().to_quaternion()
    return ob


def text_obj(name, body, loc, size, mat, font=FONT_EN, cname="Signs", rot=(math.radians(90), 0, 0),
             align="CENTER", extrude=0.002):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = rot
    cu.materials.append(mat)
    return link(ob, cname)


def add_displace(ob, strength=0.3, size=0.6, subdiv=2):
    if subdiv:
        s = ob.modifiers.new("Subsurf", "SUBSURF")
        s.levels = subdiv
        s.render_levels = subdiv
    tex = bpy.data.textures.new(ob.name + "_disp", "CLOUDS")
    tex.noise_scale = size
    tex.noise_depth = 3
    d = ob.modifiers.new("Displace", "DISPLACE")
    d.texture = tex
    d.strength = strength
    d.mid_level = 0.5
    return ob


def ico(name, loc, r, mat, cname="Context", subdiv=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    me.materials.append(mat)
    return link(ob, cname)


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")
