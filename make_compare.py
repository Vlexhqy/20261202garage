# python make_compare.py [output name]
# Lays out original photos next to the matched renders (renders/compare/<name>_render.png).
import os
import sys

from PIL import Image, ImageDraw, ImageFont

D = r"D:\hqy\20261202\garage"
PAIRS = [
    ("03", "P03", "原始照片 03：坡道上段看地库口", "Blender 渲染：同一视角"),
    ("06", "P06", "原始照片 06：地库口正面", "Blender 渲染：同一视角"),
]
PW, PH = 800, 600
M, G, CAP, TITLE_H, FOOT_H = 40, 24, 46, 72, 44
FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"

W = M * 2 + PW * 2 + G
H = M + TITLE_H + len(PAIRS) * (CAP + PH) + (len(PAIRS) - 1) * G + FOOT_H + M
img = Image.new("RGB", (W, H), (255, 255, 255))
dr = ImageDraw.Draw(img)
f_title = ImageFont.truetype(FONT_B, 34)
f_cap = ImageFont.truetype(FONT, 24)
f_foot = ImageFont.truetype(FONT, 18)
dr.text((M, M), "地库入口：原始照片与 Blender 三维渲染对比", font=f_title, fill=(30, 30, 30))
y = M + TITLE_H
for photo, render, cap_l, cap_r in PAIRS:
    panels = ((os.path.join(D, "photos", photo + ".png"), cap_l, (40, 110, 200)),
              (os.path.join(D, "renders", "compare", render + "_render.png"), cap_r, (220, 120, 30)))
    for k, (path, cap, accent) in enumerate(panels):
        x = M + k * (PW + G)
        dr.rectangle((x, y + 10, x + 5, y + CAP - 12), fill=accent)
        dr.text((x + 14, y + 6), cap, font=f_cap, fill=(50, 50, 50))
        im = Image.open(path).convert("RGB").resize((PW, PH), Image.LANCZOS)
        img.paste(im, (x, y + CAP))
        dr.rectangle((x - 1, y + CAP - 1, x + PW, y + CAP + PH), outline=(210, 210, 210))
    y += CAP + PH + G
dr.text((M, y - G + 14),
        "原始照片分辨率为 240×180，此处等比放大显示；渲染图由 Blender 5.3 Cycles 输出，相机位置与朝向按照片透视反推。",
        font=f_foot, fill=(130, 130, 130))
out = os.path.join(D, "renders", "compare", (sys.argv[1] if len(sys.argv) > 1 else "photo_vs_render") + ".png")
img.save(out)
print("SAVED", out)
