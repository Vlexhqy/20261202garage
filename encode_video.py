# blender -b --factory-startup --python encode_video.py
# Assembles renders/flythrough/f_####.png into renders/garage_flythrough.mp4 (H.264).
import glob
import os

import bpy

_D = r"D:\hqy\20261202\garage"
FPS = 24
frames = sorted(glob.glob(os.path.join(_D, "renders", "flythrough", "f_*.png")))
assert frames, "no frames rendered"

sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, len(frames)
# frames already carry the AgX view transform of the render; pass them through untouched
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure, sc.view_settings.gamma = 0.0, 1.0

se = sc.sequence_editor_create()
strip = se.strips.new_image(name="flythrough", filepath=frames[0], channel=1, frame_start=1)
for f in frames[1:]:
    strip.elements.append(os.path.basename(f))

imf = sc.render.image_settings
imf.media_type = "VIDEO"
imf.file_format = "FFMPEG"
ff = sc.render.ffmpeg
ff.format, ff.codec = "MPEG4", "H264"
ff.constant_rate_factor, ff.ffmpeg_preset = "HIGH", "GOOD"
ff.gopsize = FPS
ff.audio_codec = "NONE"
sc.render.use_sequencer = True
sc.render.filepath = os.path.join(_D, "renders", "garage_flythrough.mp4")
bpy.ops.render.render(animation=True)
print("ENCODED", len(frames), "frames ->", sc.render.filepath, flush=True)
