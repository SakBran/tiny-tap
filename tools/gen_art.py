"""Render Tiny Tap art with the local ComfyUI (Qwen-Image 2.1 Turbo).

Run with ComfyUI's Python while ComfyUI is up on :8188:
    D:\\AI\\ComfyUI_windows_portable\\python_embeded\\python.exe tools\\gen_art.py t2i [name,...] [seeds]
    ...                                                           tools\\gen_art.py edit <src.png> <out_name> <seeds> "<instruction>"
Writes tools/raw/<name>_s<seed>.png. Existing files are skipped.
"""
import json, pathlib, shutil, sys, urllib.parse, urllib.request

BENCH = pathlib.Path(r"D:\AI\image-gen-research\bench")
COMFY_INPUT = pathlib.Path(r"D:\AI\ComfyUI_windows_portable\ComfyUI\input")
sys.path.insert(0, str(BENCH))
from comfy_patch import patch_workflow          # noqa: E402
from run_bench import run_one, HOST             # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "tools" / "raw"
MODEL = "qwen_image_21_turbo_int8"

LOOK = "3D animated cartoon character render in the style of a modern family animation film, "
END = (", centered, soft studio light, glossy smooth toy-like materials, vibrant saturated colours, "
       "plain flat solid bright {bg} background, empty background, no text, no watermark")
SIT = "sitting and facing the camera, full body visible"
FACE = "with a tiny cute happy face with big sparkling eyes and a smile, whole fruit visible"

# name: (subject, key colour of the flat background, width, height)
SUBJECTS = {
    "dog":    (f"a cute chubby brown puppy dog with floppy ears and a pink tongue sticking out, {SIT}", "magenta"),
    "cat":    (f"a cute chubby orange tabby kitten with huge sparkling eyes, {SIT}", "magenta"),
    "duck":   (f"a cute chubby fluffy yellow duckling with an orange beak and orange feet, standing and facing the camera, full body visible", "magenta"),
    "sheep":  (f"a cute chubby lamb with very fluffy white wool and a dark grey face, {SIT}", "magenta"),
    "pig":    (f"a cute chubby pink piglet with a big round snout and a curly tail, {SIT}", "blue"),
    "lion":   (f"a cute chubby baby lion cub with a big fluffy orange-brown mane, {SIT}", "magenta"),
    "frog":   (f"a cute chubby bright green baby frog with huge round eyes and a wide smile, {SIT}", "magenta"),
    "apple":      (f"a single shiny red apple with a short brown stem and one green leaf, {FACE}", "blue"),
    "banana":     (f"a single bright yellow banana, {FACE}", "magenta"),
    "orange":     (f"a single round orange fruit with one green leaf on top, {FACE}", "magenta"),
    "strawberry": (f"a single plump red strawberry with green leaves on top, {FACE}", "blue"),
    "basket": ("an empty woven wicker basket seen from the front, wide open top, light brown, no handle, whole basket visible", "magenta"),
}
SCENES = {
    "bg": ("3D animated cartoon background scene in the style of a modern family animation film, a huge clear bright blue sky "
           "with a few fluffy white clouds filling the top three quarters of the picture, far away along the bottom a cheerful "
           "pastel toy city skyline of small rounded colourful buildings, soft green grassy hills in the foreground along the "
           "very bottom edge, a few delicate white spider webs strung between the buildings, soft morning light, wide empty "
           "sky, nobody in the scene, no text, no watermark", 1536, 1024),
}


def fetch(outs, dest):
    for o in outs.values():
        for img in o.get("images", []):
            q = urllib.parse.urlencode({k: img[k] for k in ("filename", "subfolder", "type")})
            dest.write_bytes(urllib.request.urlopen(f"{HOST}/view?{q}").read())
            return True
    return False


def t2i(names, seeds):
    cfg = json.loads((BENCH / "models.json").read_text(encoding="utf-8"))[MODEL]
    base = json.loads((BENCH.parent / cfg["workflow"]).read_text(encoding="utf-8"))
    jobs = []
    for n in names:
        if n in SCENES:
            p, w, h = SCENES[n]
        else:
            subj, bg = SUBJECTS[n]
            p, w, h = LOOK + subj + END.format(bg=bg), 1024, 1024
        jobs += [(n, s, p, w, h) for s in seeds]
    for n, s, p, w, h in jobs:
        dest = RAW / f"{n}_s{s}.png"
        if dest.exists():
            continue
        wf = json.loads(json.dumps(base))
        for node in wf.values():
            if node["class_type"] in ("EmptyLatentImage", "EmptySD3LatentImage", "EmptyFlux2LatentImage"):
                node["inputs"]["width"], node["inputs"]["height"] = w, h
        secs, outs = run_one(patch_workflow(wf, p, s, w, h, cfg["loaders"]))
        fetch(outs, dest)
        print(f"{dest.name}  {secs:.1f}s", flush=True)


def edit(src, name, seeds, instruction):
    shutil.copy(src, COMFY_INPUT / "tinytap_src.png")
    wf = json.loads((BENCH.parent / "workflows/qwen_image_21_turbo_edit.api.json").read_text(encoding="utf-8"))
    for k in ["459:477", "459:479", "459:480", "459:484", "459:485", "459:500", "472"]:
        wf.pop(k, None)                              # optional prompt enhancer + compare widget
    wf["459:474"]["inputs"]["prompt"] = "placeholder"
    wf["470"]["inputs"]["image"] = "tinytap_src.png"
    for s in seeds:
        dest = RAW / f"{name}_s{s}.png"
        if dest.exists():
            continue
        secs, outs = run_one(patch_workflow(wf, instruction, s, 1024, 1024))
        fetch(outs, dest)
        print(f"{dest.name}  {secs:.1f}s", flush=True)


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1]
    if mode == "t2i":
        names = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "all" else list(SUBJECTS) + list(SCENES)
        seeds = [int(s) for s in sys.argv[3].split(",")] if len(sys.argv) > 3 else [11, 23]
        t2i(names, seeds)
    else:
        edit(sys.argv[2], sys.argv[3], [int(s) for s in sys.argv[4].split(",")], sys.argv[5])
