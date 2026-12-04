"""Make the PWA icons from the hero picture. Needs Pillow (ComfyUI's Python has it)."""
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "icons"
OUT.mkdir(parents=True, exist_ok=True)
hero = Image.open(ROOT / "assets" / "img" / "hero.webp").convert("RGBA")


def icon(size, fill, rounded):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg = Image.new("RGBA", (size, size), (143, 208, 255, 255))
    d = ImageDraw.Draw(bg)
    d.ellipse([size * -0.2, size * 0.55, size * 1.2, size * 1.5], fill=(98, 199, 106, 255))      # a green hill
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.22) if rounded else 0, fill=255)
    im.paste(bg, (0, 0), mask)
    h = hero.copy()
    h.thumbnail((int(size * fill), int(size * fill)), Image.LANCZOS)
    im.alpha_composite(h, ((size - h.width) // 2, (size - h.height) // 2))
    return im


icon(192, 0.86, True).save(OUT / "icon-192.png")
icon(512, 0.86, True).save(OUT / "icon-512.png")
icon(512, 0.62, False).save(OUT / "maskable-512.png")      # extra margin: launchers crop maskable icons
print("icons written")
