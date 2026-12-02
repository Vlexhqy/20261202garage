"""Download Poly Haven textures/HDRIs into ./tex (honours HTTPS_PROXY, retries on flaky proxy)."""
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")

TEXTURES = {
    "concrete_floor_worn_001": ["Diffuse", "nor_gl", "Rough"],
    "concrete_floor_02": ["Diffuse", "nor_gl", "Rough"],
    "granite_tile": ["Diffuse", "nor_gl", "Rough"],
    "large_grey_tiles": ["Diffuse", "nor_gl", "Rough"],
    "stone_tiles": ["Diffuse", "nor_gl", "Rough"],
    "white_plaster_02": ["Diffuse", "nor_gl", "Rough"],
}
HDRIS = {"urban_courtyard_02": "4k"}


def get(url, dest=None, tries=8):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "garage-entrance-model/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if dest:
                with open(dest + ".part", "wb") as f:
                    f.write(data)
                os.replace(dest + ".part", dest)
            return data
        except Exception as e:
            print(f"  retry {i + 1}/{tries} {url}: {e}", flush=True)
            time.sleep(2 + i)
    raise RuntimeError(f"failed: {url}")


def main(names=None):
    os.makedirs(TEX, exist_ok=True)
    for name, maps in TEXTURES.items():
        if names and name not in names:
            continue
        files = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
        for m in maps:
            info = files[m]["2k"]["jpg"]
            dest = os.path.join(TEX, os.path.basename(info["url"]))
            if not os.path.exists(dest):
                get(info["url"], dest)
            print("ok", os.path.basename(dest), flush=True)
    for name, res in HDRIS.items():
        if names and name not in names:
            continue
        dest = os.path.join(TEX, f"{name}_{res}.hdr")
        if not os.path.exists(dest):
            get(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/{res}/{name}_{res}.hdr", dest)
        print("ok", os.path.basename(dest), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
