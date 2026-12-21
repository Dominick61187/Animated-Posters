#!/usr/bin/env python3
"""Convert a GIF to CC:Tweaked poster JSON and upload it to GitHub."""

from __future__ import annotations

import base64
import getpass
import json
import re
import sys
from pathlib import Path
from tkinter import Tk, filedialog

import requests
from PIL import Image, ImageOps

GITHUB_USER = "Dominick61187"
REPOSITORY = "Animated-Posters"
BRANCH = "main"

# Source animation dimensions. The Lua player resizes to the actual monitor.
OUTPUT_WIDTH = 40
OUTPUT_HEIGHT = 20

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "advertisements"
PALETTE = [
    (240, 240, 240),  # white
    (242, 178, 51),   # orange
    (229, 127, 216),  # magenta
    (153, 178, 242),  # light blue
    (222, 222, 108),  # yellow
    (127, 204, 25),   # lime
    (242, 178, 204),  # pink
    (76, 76, 76),     # gray
    (153, 153, 153),  # light gray
    (76, 153, 178),   # cyan
    (178, 102, 229),  # purple
    (51, 102, 204),   # blue
    (127, 102, 76),   # brown
    (87, 166, 78),    # green
    (204, 76, 76),    # red
    (17, 17, 17),     # black
]


def choose_gif() -> Path:
    root = Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    selected = filedialog.askopenfilename(
        title="Choose a GIF for Animated Posters",
        initialdir=str(ROOT / "input_gifs"),
        filetypes=[("GIF files", "*.gif"), ("All files", "*.*")],
    )
    root.destroy()
    if not selected:
        raise SystemExit("No GIF selected. Nothing was uploaded.")
    return Path(selected)


def nearest_palette_index(rgb: tuple[int, int, int]) -> int:
    return min(
        range(16),
        key=lambda i: sum((rgb[c] - PALETTE[i][c]) ** 2 for c in range(3)),
    )


def safe_poster_name(filename: str) -> str:
    name = Path(filename).stem.lower()
    name = re.sub(r"[^a-z0-9_-]+", "-", name).strip("-_")
    if not name:
        name = "poster"
    return name[:60]


def convert_gif(gif_path: Path) -> tuple[dict, str]:
    gif = Image.open(gif_path)
    frames = []
    total = getattr(gif, "n_frames", 1)

    for frame_number in range(total):
        gif.seek(frame_number)
        duration_ms = int(gif.info.get("duration", 100) or 100)

        # Pillow presents the current composited GIF frame when converted.
        rgba = gif.convert("RGBA")
        fitted = ImageOps.contain(
            rgba, (OUTPUT_WIDTH, OUTPUT_HEIGHT), method=Image.Resampling.LANCZOS
        )
        canvas = Image.new("RGBA", (OUTPUT_WIDTH, OUTPUT_HEIGHT), (0, 0, 0, 255))
        x = (OUTPUT_WIDTH - fitted.width) // 2
        y = (OUTPUT_HEIGHT - fitted.height) // 2
        canvas.alpha_composite(fitted, (x, y))
        rgb_frame = canvas.convert("RGB")

        rows = []
        for y in range(OUTPUT_HEIGHT):
            row = "".join(
                format(nearest_palette_index(rgb_frame.getpixel((x, y))), "x")
                for x in range(OUTPUT_WIDTH)
            )
            rows.append(row)

        frames.append({"duration": max(20, min(duration_ms, 10000)), "rows": rows})
        print(f"Converted frame {frame_number + 1}/{total}")

    animation = {
        "format": "animated-posters-v1",
        "width": OUTPUT_WIDTH,
        "height": OUTPUT_HEIGHT,
        "frames": frames,
    }
    return animation, safe_poster_name(gif_path.name)


def upload_to_github(json_path: Path, poster_name: str, token: str) -> None:
    api_url = (
        f"https://api.github.com/repos/{GITHUB_USER}/{REPOSITORY}"
        f"/contents/advertisements/{poster_name}.json"
    )
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    # GitHub requires the existing file's SHA when updating it.
    check = requests.get(api_url, headers=headers, params={"ref": BRANCH}, timeout=30)
    if check.status_code == 200:
        sha = check.json()["sha"]
    elif check.status_code == 404:
        sha = None
    else:
        raise RuntimeError(
            f"GitHub could not check the destination ({check.status_code}): "
            f"{check.text[:500]}"
        )

    encoded = base64.b64encode(json_path.read_bytes()).decode("ascii")
    payload = {
        "message": f"Add/update poster: {poster_name}",
        "content": encoded,
        "branch": BRANCH,
    }
    if sha:
        payload["sha"] = sha

    response = requests.put(api_url, headers=headers, json=payload, timeout=60)
    if not response.ok:
        raise RuntimeError(
            f"GitHub upload failed ({response.status_code}): {response.text[:800]}"
        )

    raw_url = (
        f"https://raw.githubusercontent.com/{GITHUB_USER}/{REPOSITORY}/"
        f"{BRANCH}/advertisements/{poster_name}.json"
    )
    print("\nUpload successful!")
    print(f"Poster name for Minecraft: {poster_name}")
    print(f"Raw file URL: {raw_url}")


def main() -> None:
    print("=" * 48)
    print("             ANIMATED POSTERS")
    print("=" * 48)

    gif_path = choose_gif()
    print(f"Selected: {gif_path}")

    animation, poster_name = convert_gif(gif_path)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUTPUT_DIR / f"{poster_name}.json"
    json_path.write_text(json.dumps(animation, separators=(",", ":")), encoding="utf-8")

    print(f"\nCreated: {json_path}")
    print(f"Frames: {len(animation['frames'])}")
    print(f"Poster ID: {poster_name}")

    token = getpass.getpass(
        "\nPaste your GitHub fine-grained token (input stays hidden): "
    ).strip()
    if not token:
        raise SystemExit("No token entered. JSON was created locally; upload skipped.")

    upload_to_github(json_path, poster_name, token)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nERROR: {exc}")
        sys.exit(1)
    input("\nPress Enter to close...")
