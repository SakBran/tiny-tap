"""Pick seeds, cut the flat studio background away and write assets/img/<name>.webp.

    python tools\\cut_art.py sheet          -> tools/raw/sheet.jpg (every raw render, labelled)
    python tools\\cut_art.py cut            -> assets/img/*.webp for PICKS + tools/raw/cut_sheet.jpg
Needs numpy, Pillow and scipy (ComfyUI's Python has all three).
"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "tools" / "raw", ROOT / "assets" / "img"

# name -> raw file stem (name_s<seed>); edit after looking at sheet.jpg
PICKS = {
    "hero": "hero_s23", "heroswing": "heroswing_s23", "heroshoot": "heroshoot_s11", "cow": "cow_s11", "dog": "dog_s11", "cat": "cat_s11", "duck": "duck_s11",
    "sheep": "sheep_s11", "pig": "pig_s23", "lion": "lion_s11", "frog": "frog_s11",
    "apple": "apple_s11", "banana": "banana_s11", "orange": "orange_s11", "strawberry": "strawberry_s11",
    "basket": "basket_s11",
    "cone": "cone_s11", "cup": "cup_s11", "scoop_strawberry": "scoop_strawberry_s11", "scoop_chocolate": "scoop_chocolate_s11",
    "scoop_vanilla": "scoop_vanilla_s11", "scoop_mint": "scoop_mint_s11", "scoop_blueberry": "scoop_blueberry_s23",
    "cherry": "cherry_s11", "cookie": "cookie_s11", "icecream_icon": "icecream_icon_s11",
    "dough": "dough_s23", "top_tomato": "top_tomato_s11", "top_mushroom": "top_mushroom_s11", "top_pepper": "top_pepper_s11",
    "top_olive": "top_olive_s11", "top_pineapple": "top_pineapple_s11", "sauce_jar": "sauce_jar_s11", "cheese": "cheese_s11",
    "oven": "oven_s23", "tree": "tree_s11", "papa": "papa_photo_nomask_s23", "oven_wide": "oven_wide_s23", "jar_chili": "jar_chili_s11", "jar_herb": "jar_herb_s23", "jar_honey": "jar_honey_s11", "chef": "chef_s23",
    "dough_ball": "dough_ball_s11", "rolling_pin": "rolling_pin_s11", "ladle": "ladle_s11", "grater": "grater_s11",
    "cutter": "cutter_s11", "bowl": "bowl_s11", "top_pepperoni": "top_pepperoni_s23", "top_corn": "top_corn_s23",
    "top_basil": "top_basil_s11", "top_prawn": "top_prawn_s11", "top_ham": "top_ham_s11", "flowers": "flowers_s11", "pizza_icon": "pizza_icon_s11",
}
SCENES = {"bg": "bg_s11", "kitchen": "kitchen_s11"}


def chroma(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return np.stack([-0.169 * r - 0.331 * g + 0.5 * b, 0.5 * r - 0.419 * g - 0.081 * b], -1)


def cut(src, size=512, t0=20.0, t1=46.0):
    """Key out the background by colour (not brightness, so the ground shadow goes too).
    Only regions connected to the picture edge are removed, so a pink tongue on magenta stays."""
    im = np.asarray(Image.open(src).convert("RGB"), np.float32)
    edge = np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3), im[:, :8].reshape(-1, 3), im[:, -8:].reshape(-1, 3)])
    bg = np.median(edge, 0)
    d = np.linalg.norm(chroma(im) - chroma(bg), axis=-1)
    lab, n = ndimage.label(d < t1)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    outside = np.isin(lab, border[border > 0])
    if n:                                             # enclosed gaps (between an arm and the body)
        exact = ndimage.sum(d < 10, lab, np.arange(1, n + 1))
        for i in np.nonzero(exact > 300)[0]:
            outside |= lab == i + 1
    alpha = np.where(outside, np.clip((d - t0) / (t1 - t0), 0, 1), 1.0).astype(np.float32)
    a3 = np.maximum(alpha, 1e-3)[..., None]
    rgb = np.where((alpha[..., None] > 0) & (alpha[..., None] < 1), (im - (1 - a3) * bg) / a3, im)   # remove colour spill
    alpha = ndimage.gaussian_filter(alpha, 0.7)
    out = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    box = Image.fromarray((alpha > 0.06).astype(np.uint8) * 255).getbbox()
    out = out.crop(box)
    out.thumbnail((size, size), Image.LANCZOS)
    return out


def font(px):
    try:
        return ImageFont.truetype("arialbd.ttf", px)
    except OSError:
        return ImageFont.load_default()


def sheet(paths, dest, cols=6, tw=256, bg=(40, 40, 46)):
    rows = -(-len(paths) // cols)
    s = Image.new("RGB", (cols * (tw + 8) + 8, rows * (tw + 34) + 8), bg)
    d = ImageDraw.Draw(s)
    for i, p in enumerate(paths):
        x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (tw + 34)
        im = Image.open(p)
        im.thumbnail((tw, tw))
        if im.mode == "RGBA":
            tile = Image.new("RGB", (tw, tw), (120, 200, 255) if (i + i // cols) % 2 else (255, 240, 170))
            tile.paste(im, ((tw - im.width) // 2, (tw - im.height) // 2), im)
            im = tile
        s.paste(im.convert("RGB"), (x, y))
        d.text((x + 2, y + tw + 4), p.stem, fill=(240, 240, 240), font=font(20))
    s.save(dest, quality=88)
    print(dest)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet(sorted(RAW.glob("*_s*.png")), RAW / "sheet.jpg")
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        made = []
        for name, stem in PICKS.items():
            im = cut(RAW / f"{stem}.png")
            im.save(OUT / f"{name}.webp", quality=86, method=6)
            made.append(OUT / f"{name}.webp")
        for name, stem in SCENES.items():
            Image.open(RAW / f"{stem}.png").convert("RGB").save(OUT / f"{name}.webp", quality=80, method=6)
        sheet(made, RAW / "cut_sheet.jpg", cols=5)
        print(sum(p.stat().st_size for p in OUT.glob("*.webp")) // 1024, "KB total")
