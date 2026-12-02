# blender -b garage_entrance.blend --python compare_render.py -- <percent> <samples> [NAME ...]
# Renders cameras matched to the viewpoints of the original photos into renders/compare/.
import math
import os
import sys
import time

_D = r"D:\hqy\20261202\garage"
exec(open(_D + "\\lib.py", encoding="utf-8").read())

# photo -> (x, y, eye height above ramp floor, yaw deg (+ = right), pitch deg (+ = up), lens mm)
MATCH = {
    "P03": (0.3, 5.4, 1.35, 5.4, -9.5, 26.0),
    "P06": (0.6, 16.3, 1.5, 0.0, -9.7, 26.0),
}

args = sys.argv[sys.argv.index("--") + 1:]
pct, samples = int(args[0]), int(args[1])
names = args[2:] or list(MATCH)

sc = bpy.context.scene
sc.render.resolution_percentage = pct
sc.cycles.samples = samples
sc.view_settings.exposure = 0.0
out_dir = os.path.join(_D, "renders", "compare")
os.makedirs(out_dir, exist_ok=True)

for name in names:
    x, y, eye, yaw, pitch, lens = MATCH[name]
    cd = bpy.data.cameras.new("CAM_" + name)
    cd.lens, cd.sensor_width, cd.sensor_fit = lens, 34.6, "HORIZONTAL"
    cd.clip_start, cd.clip_end = 0.05, 500
    cam = bpy.data.objects.new("CAM_" + name, cd)
    link(cam, "Cameras")
    cam.location = (x, y, zf(y) + eye)
    a, b = math.radians(yaw), math.radians(pitch)
    look_at(cam, cam.location + Vector((math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b))) * 10)
    sc.camera = cam
    sc.render.filepath = os.path.join(out_dir, f"{name}_render.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name} in {time.time() - t:.0f}s", flush=True)
