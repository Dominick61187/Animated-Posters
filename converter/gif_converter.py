import os
import json
import base64
import requests
from pathlib import Path
from PIL import Image

# ==========================================
# ANIMATED POSTERS - GIF CONVERTER
# ==========================================

GITHUB_USER = "Dominick61187"
REPOSITORY = "Animated-Posters"
BRANCH = "main"

# Monitor resolution in character cells
WIDTH = 20
HEIGHT = 10

# Files
ROOT = Path(__file__).resolve().parent.parent

INPUT_GIF = ROOT / "advertisement.gif"
OUTPUT_JSON = ROOT / "advertisements" / "poster1.json"

GITHUB_PATH = "advertisements/poster1.json"

# ==========================================
# COMPUTERCRAFT COLOR PALETTE
# ==========================================

PALETTE = [
    (240, 240, 240),
    (242, 178, 51),
    (229, 127, 216),
    (153, 178, 242),
    (222, 222, 108),
    (127, 204, 25),
    (242, 178, 204),
    (76, 76, 76),
    (153, 153, 153),
    (76, 153, 178),
    (178, 102, 229),
    (51, 102, 204),
    (127, 102, 76),
    (87, 166, 78),
    (204, 76, 76),
    (17, 17, 17)
]


def closest_color(rgb):
    return min(
        range(16),
        key=lambda i: sum(
            (rgb[j] - PALETTE[i][j]) ** 2
            for j in range(3)
        )
    )


# ==========================================
# GIF CONVERSION
# ==========================================

def convert_gif():

    if not INPUT_GIF.exists():
        raise FileNotFoundError(
            f"GIF not found: {INPUT_GIF}"
        )

    gif = Image.open(INPUT_GIF)

    animation = {
        "width": WIDTH,
        "height": HEIGHT,
        "frames": []
    }

    print(f"Found {gif.n_frames} frames.")

    for number in range(gif.n_frames):

        gif.seek(number)

        duration = gif.info.get("duration", 100)

        frame = gif.convert("RGBA")

        frame.thumbnail(
            (WIDTH, HEIGHT),
            Image.Resampling.LANCZOS
        )

        canvas = Image.new(
            "RGBA",
            (WIDTH, HEIGHT),
            (0, 0, 0, 255)
        )

        x = (WIDTH - frame.width) // 2
        y = (HEIGHT - frame.height) // 2

        canvas.alpha_composite(frame, (x, y))

        frame = canvas.convert("RGB")

        rows = []

        for y in range(HEIGHT):

            row = ""

            for x in range(WIDTH):

                rgb = frame.getpixel((x, y))

                color = closest_color(rgb)

                row += format(color, "x")

            rows.append(row)

        animation["frames"].append({
            "duration": max(20, duration),
            "rows": rows
        })

        print(f"Converted frame {number + 1}")

    OUTPUT_JSON.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_JSON, "w") as file:
        json.dump(
            animation,
            file,
            separators=(",", ":")
        )

    print("GIF conversion complete!")

    return OUTPUT_JSON


# ==========================================
# GITHUB UPLOAD
# ==========================================

def upload_to_github():

    token = os.environ.get("GITHUB_TOKEN")

    if not token:
        raise RuntimeError(
            "GITHUB_TOKEN environment variable missing!"
        )

    api_url = (
        f"https://api.github.com/repos/"
        f"{GITHUB_USER}/{REPOSITORY}/contents/"
        f"{GITHUB_PATH}"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    # Check whether the file already exists

    check = requests.get(
        api_url,
        headers=headers,
        params={"ref": BRANCH}
    )

    sha = None

    if check.status_code == 200:
        sha = check.json()["sha"]

    elif check.status_code != 404:
        check.raise_for_status()

    # Read converted JSON

    with open(OUTPUT_JSON, "rb") as file:
        encoded = base64.b64encode(
            file.read()
        ).decode("utf-8")

    payload = {
        "message": "Update animated poster",
        "content": encoded,
        "branch": BRANCH
    }

    if sha:
        payload["sha"] = sha

    # Upload

    response = requests.put(
        api_url,
        headers=headers,
        json=payload
    )

    response.raise_for_status()

    print("\nGitHub upload successful!")

    print(
        f"https://github.com/{GITHUB_USER}/"
        f"{REPOSITORY}/blob/{BRANCH}/{GITHUB_PATH}"
    )


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print("==============================")
    print("     ANIMATED POSTERS")
    print("==============================")

    convert_gif()

    upload_to_github()

    print("\nALL DONE!")
