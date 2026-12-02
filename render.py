# blender -b garage_entrance.blend --python render.py -- <percent> <samples> CAM_NAME [CAM_NAME ...]
import os
import sys
import time

import bpy

args = sys.argv[sys.argv.index("--") + 1:]
pct, samples, cams = int(args[0]), int(args[1]), args[2:]
sc = bpy.context.scene
sc.render.resolution_percentage = pct
sc.cycles.samples = samples
out_dir = os.path.join(os.path.dirname(bpy.data.filepath), "renders")
os.makedirs(out_dir, exist_ok=True)
for name in cams:
    cam = bpy.data.objects[name]
    sc.camera = cam
    sc.view_settings.exposure = float(cam.get("exposure", 0.0))
    sc.render.filepath = os.path.join(out_dir, f"{name}_{pct}.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name} in {time.time() - t:.0f}s", flush=True)
