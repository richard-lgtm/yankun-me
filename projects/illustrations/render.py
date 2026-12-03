"""Render the case-study illustrations in this folder to PNG.

Each illustration is an HTML file that loads the site's Typekit kit, so the
type matches the case studies. Run with the local server on port 8000:

    python3 projects/illustrations/render.py
"""
import pathlib
import subprocess
import tempfile

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
CHROME = "/opt/google/chrome/chrome"
BASE = "http://127.0.0.1:8000/projects/illustrations"

# name -> (css width, css height, output path relative to repo root)
TARGETS = {
    "process-market-insight": (1000, 700, "projects/market-insight/process.png"),
    "process-za-vision": (1000, 700, "projects/za-vision/process.png"),
    "process-plugin-registry": (1000, 700, "projects/plugin-registry/process.png"),
    "entry-points-market-insight": (1100, 700, "projects/market-insight/entry-points.png"),
}


def render(name, width, height, out):
    repo = HERE.parent.parent
    dest = repo / out
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as profile:
        shot = pathlib.Path(profile) / "shot.png"
        subprocess.run(
            [
                "timeout", "60", CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
                "--hide-scrollbars", f"--user-data-dir={profile}",
                f"--window-size={width},{height}", "--force-device-scale-factor=2",
                "--virtual-time-budget=8000", f"--screenshot={shot}",
                f"{BASE}/{name}.html",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        image = trim_bottom(Image.open(shot).convert("RGB"))
        image.save(dest, optimize=True)
    print(f"{name} -> {out} {image.size}")


def trim_bottom(image, padding=96):
    """Crop empty rows below the content, keeping a bottom margin equal to `padding` px."""
    width, height = image.size
    pixels = image.load()
    background = pixels[0, height - 1]
    for y in range(height - 1, -1, -1):
        if any(sum(abs(a - b) for a, b in zip(pixels[x, y], background)) > 24 for x in range(0, width, 4)):
            return image.crop((0, 0, width, min(height, y + 1 + padding)))
    return image


def equalize_heights(paths):
    """Pad images with white at the bottom so a series shares one height."""
    repo = HERE.parent.parent
    images = {p: Image.open(repo / p).convert("RGB") for p in paths}
    tallest = max(im.height for im in images.values())
    for path, im in images.items():
        if im.height < tallest:
            canvas = Image.new("RGB", (im.width, tallest), "white")
            canvas.paste(im, (0, 0))
            canvas.save(repo / path, optimize=True)


if __name__ == "__main__":
    for name, (w, h, out) in TARGETS.items():
        render(name, w, h, out)
    equalize_heights([out for name, (_, _, out) in TARGETS.items() if name.startswith("process-")])
