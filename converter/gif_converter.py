```python
import json
import os
from PIL import Image

# ==========================================
# ANIMATED POSTERS - GIF CONVERTER
# ==========================================

# SETTINGS

INPUT_GIF = "advertisement.gif"
OUTPUT_FILE = "../advertisements/poster1.json"

# Monitor resolution in character cells
WIDTH = 20
HEIGHT = 10

# ==========================================
# COMPUTECRAFT COLOR PALETTE
# ==========================================

PALETTE = [
    (240, 240, 240),  # White
    (242, 178, 51),   # Orange
    (229, 127, 216),  # Magenta
    (153, 178, 242),  # Light blue
    (222, 222, 108),  # Yellow
    (127, 204, 25),   # Lime
    (242, 178, 204),  # Pink
    (76, 76, 76),     # Gray
    (153, 153, 153),  # Light gray
    (76, 153, 178),   # Cyan
    (178, 102, 229),  # Purple
    (51, 102, 204),   # Blue
    (127, 102, 76),   # Brown
    (87, 166, 78),    # Green
    (204, 76, 76),    # Red
    (17, 17, 17)      # Black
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
# CONVERT GIF
# ==========================================

def convert_gif():

    if not os.path.exists(INPUT_GIF):
        print("ERROR: GIF file not found!")
        return

    gif = Image.open(INPUT_GIF)

    animation = {
        "width": WIDTH,
        "height": HEIGHT,
        "frames": []
    }

    print("Converting GIF...")
    print("Total frames:", gif.n_frames)

    for frame_number in range(gif.n_frames):

        gif.seek(frame_number)

        duration = gif.info.get("duration", 100)

        # Convert frame to RGB
        frame = gif.convert("RGBA")

        # Resize frame
        frame.thumbnail(
            (WIDTH, HEIGHT),
            Image.Resampling.LANCZOS
        )

        # Center image on black background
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

        print(
            f"Converted frame {frame_number + 1}/{gif.n_frames}"
        )

    # Save JSON
    os.makedirs(
        os.path.dirname(OUTPUT_FILE),
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w") as file:
        json.dump(animation, file, separators=(",", ":"))

    print("\nCONVERSION COMPLETE!")
    print("Saved to:", OUTPUT_FILE)


# ==========================================
# START
# ==========================================

if __name__ == "__main__":
    convert_gif()
```
