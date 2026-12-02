# blender -b garage_entrance.blend --python flythrough.py
# Adds a 6 s fly-through camera (aerial -> ramp entrance -> portal -> covered ramp -> garage),
# opens the barrier, sets video render settings and saves garage_flythrough.blend.
import bisect
import math
import os

_D = r"D:\hqy\20261202\garage"
exec(open(_D + "\\lib.py", encoding="utf-8").read())

FPS, SECONDS = 24, 6.0
N = int(FPS * SECONDS)

# (time s, camera position, look-at target) in model coordinates (Z up)
KEYS = [
    (0.0, (15.0, -21.0, 19.0), (-1.0, 12.0, -1.0)),
    (2.0, (0.0, -6.0, 3.0), (0.0, 18.0, -1.2)),
    (3.0, (0.0, 10.0, zf(10.0) + 1.6), (0.0, 30.0, zf(24.0) + 0.4)),
    (3.9, (0.0, 22.5, zf(22.5) + 1.5), (0.0, 38.0, ZG + 1.0)),
    (4.9, (0.3, 34.0, zf(34.0) + 1.45), (0.2, 52.0, ZG + 1.0)),
    (6.0, (0.5, 47.0, ZG + 1.5), (0.3, 72.0, ZG + 1.1)),
]
SPS = 400  # spline samples per segment


def catmull_rom(points):
    """Centripetal Catmull-Rom through points; returns SPS samples per segment plus the end point."""
    P = [Vector(p) for p in points]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t0 = 0.0
        t1 = t0 + max((p1 - p0).length, 1e-6) ** 0.5
        t2 = t1 + max((p2 - p1).length, 1e-6) ** 0.5
        t3 = t2 + max((p3 - p2).length, 1e-6) ** 0.5
        for k in range(SPS):
            t = t1 + (t2 - t1) * k / SPS
            a1 = p0 * ((t1 - t) / (t1 - t0)) + p1 * ((t - t0) / (t1 - t0))
            a2 = p1 * ((t2 - t) / (t2 - t1)) + p2 * ((t - t1) / (t2 - t1))
            a3 = p2 * ((t3 - t) / (t3 - t2)) + p3 * ((t - t2) / (t3 - t2))
            b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0))
            b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1))
            out.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    out.append(P[-2])
    return out


def monotone_cubic(xs, ys, m0, mn):
    """Fritsch-Carlson monotone Hermite interpolation with given end slopes."""
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [m0] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [mn]
    for i in range(n - 1):
        a, b = m[i] / d[i], m[i + 1] / d[i]
        h = a * a + b * b
        if h > 9:
            tau = 3 / math.sqrt(h)
            m[i], m[i + 1] = tau * a * d[i], tau * b * d[i]

    def f(x):
        i = min(max(bisect.bisect_right(xs, x) - 1, 0), n - 2)
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
        h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1]
    return f


cam_pts = catmull_rom([k[1] for k in KEYS])
tgt_pts = catmull_rom([k[2] for k in KEYS])
cum = [0.0]
for a, b in zip(cam_pts, cam_pts[1:]):
    cum.append(cum[-1] + (b - a).length)
key_s = [cum[i * SPS] for i in range(len(KEYS))]
key_t = [k[0] for k in KEYS]
d0 = (key_s[1] - key_s[0]) / (key_t[1] - key_t[0])
dn = (key_s[-1] - key_s[-2]) / (key_t[-1] - key_t[-2])
s_of_t = monotone_cubic(key_t, key_s, 0.3 * d0, 0.3 * dn)


def sample(pts, s):
    j = min(max(bisect.bisect_right(cum, s) - 1, 0), len(cum) - 2)
    span = cum[j + 1] - cum[j]
    w = 0.0 if span <= 0 else (s - cum[j]) / span
    return pts[j].lerp(pts[j + 1], w)


sc = bpy.context.scene
for ob in [o for o in bpy.data.objects if o.name == "CAM_Flythrough"]:
    bpy.data.objects.remove(ob, do_unlink=True)
cd = bpy.data.cameras.new("CAM_Flythrough")
cd.sensor_width, cd.sensor_fit = 36, "HORIZONTAL"
cd.clip_start, cd.clip_end = 0.05, 500
cd.lens = 26
cd.keyframe_insert("lens", frame=1)
cd.lens = 22
cd.keyframe_insert("lens", frame=int(FPS * KEYS[1][0]) + 1)
cam = bpy.data.objects.new("CAM_Flythrough", cd)
link(cam, "Cameras")
cam.rotation_mode = "QUATERNION"
sc.camera = cam

prev_q = None
y_track = []
for f in range(N):
    t = SECONDS * f / (N - 1)
    s = min(max(s_of_t(t), 0.0), cum[-1])
    p, tg = sample(cam_pts, s), sample(tgt_pts, s)
    q = (tg - p).to_track_quat("-Z", "Y")
    if prev_q is not None and prev_q.dot(q) < 0:
        q.negate()
    prev_q = q
    cam.location, cam.rotation_quaternion = p, q
    cam.keyframe_insert("location", frame=f + 1)
    cam.keyframe_insert("rotation_quaternion", frame=f + 1)
    y_track.append(p.y)

# eye adaptation: brighten once the camera passes under the portal
f_in = next(i for i, y in enumerate(y_track) if y > PORTAL_Y - 2.0) + 1
f_dark = next(i for i, y in enumerate(y_track) if y > 31.0) + 1
sc.view_settings.exposure = 0.0
sc.keyframe_insert(data_path="view_settings.exposure", frame=f_in)
sc.view_settings.exposure = 1.0
sc.keyframe_insert(data_path="view_settings.exposure", frame=f_dark)

# open the barrier arm so the camera does not fly through it
boom = bpy.data.objects.get("Gate_Boom")
if boom is not None:
    boom.rotation_mode = "QUATERNION"
    boom.rotation_quaternion = Vector((0.06, 0.0, 1.0)).normalized().to_track_quat("Z", "Y")

# video render settings
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
sc.render.use_persistent_data = True
# camera-only motion blur: the scene is static, so objects skip motion sync
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
for ob in bpy.data.objects:
    if ob.type != "CAMERA" and hasattr(getattr(ob, "cycles", None), "use_motion_blur"):
        ob.cycles.use_motion_blur = False
cyc = sc.cycles
cyc.samples = 16
cyc.use_adaptive_sampling = True
cyc.adaptive_threshold = 0.05
cyc.use_denoising = True
cyc.max_bounces, cyc.diffuse_bounces, cyc.glossy_bounces = 6, 3, 3
cyc.transmission_bounces, cyc.transparent_max_bounces = 2, 4
cyc.sample_clamp_indirect = 5.0
cyc.blur_glossy = 1.0
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(_D, "renders", "flythrough", "f_####")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(_D, "garage_flythrough.blend"))
print(f"FLYTHROUGH frames={N} path={cum[-1]:.1f} m exposure ramp frames {f_in}-{f_dark}", flush=True)
