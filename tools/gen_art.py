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
    "tree":    ("a cute round leafy green cartoon tree with a short brown trunk, no face, whole tree visible, front view", "magenta"),
    "flowers": ("a small cheerful clump of cartoon flowers, red, yellow and purple blooms with green leaves, no face, whole plant visible, front view", "blue"),
    "papa": ("a friendly young dad superhero with a spider theme, original character design: a Southeast Asian man from Myanmar "
             "with fair light skin, a clean-shaven smooth face with no beard and no moustache, short neat black hair showing under "
             "the hat, warm dark brown eyes and a big kind smile, a normal slim healthy build, not muscular, wearing a teal full-body "
             "hero suit with a round white cobweb emblem on the chest, an orange mask around the eyes that leaves the rest of the face "
             "uncovered, orange gloves, orange boots and a short orange cape, a tall white chef hat and a white cooking apron, "
             "giving a thumbs up, full body visible from head to feet", "magenta"),
    "papa_cute": ("a cute friendly cartoon dad superhero with a spider theme, original character design, stylised with a big round head "
                  "and big sparkling friendly eyes like a children's toy figure, a young Southeast Asian man from Myanmar with fair light "
                  "skin, a clean-shaven smooth face, short neat black hair, a big warm smile, a normal slim build, wearing a teal hero "
                  "suit with a round white cobweb emblem on the chest, an orange mask around the eyes, orange gloves, boots and short "
                  "cape, a tall white chef hat and a white apron, waving hello, full body visible from head to feet", "magenta"),
    "papa_dad": ("a cute friendly cartoon dad superhero with a spider theme, original character design, stylised like a children's toy "
                 "figure with a big round head and big warm friendly dark eyes, a young East Asian man with fair light skin, a round "
                 "full face with soft chubby cheeks, a clean-shaven face, thick short black hair styled up in a textured quiff with "
                 "short faded sides, a gentle kind smile, a sturdy slightly chubby build, wearing a teal hero suit with a round white "
                 "cobweb emblem on the chest, a small thin orange mask around the eyes that leaves the whole face and all the hair "
                 "uncovered, no hood, no hat, orange gloves, orange boots and a short orange cape, a white cooking apron, waving "
                 "hello with one hand, full body visible from head to feet", "magenta"),
    "basket": ("an empty woven wicker basket seen from the front, wide open top, light brown, no handle, whole basket visible", "magenta"),
}
OBJ = "3D animated cartoon food render in the style of a modern family animation film, "
TOP = "seen straight from above, top-down view, whole thing visible"
SCOOP = "one single perfectly round ball scoop of {} ice cream, just the scoop alone, nothing else, front view"
OBJECTS = {
    "cone":   ("one empty golden waffle ice cream cone, pointed bottom, wide open top, no ice cream, front view, whole cone visible", "magenta"),
    "cup":    ("one empty paper ice cream cup with cheerful yellow and white stripes, no ice cream, front view, whole cup visible", "magenta"),
    "scoop_strawberry": (SCOOP.format("pink strawberry"), "blue"),
    "scoop_chocolate":  (SCOOP.format("dark brown chocolate"), "magenta"),
    "scoop_vanilla":    (SCOOP.format("creamy pale yellow vanilla"), "magenta"),
    "scoop_mint":       (SCOOP.format("light green mint with tiny chocolate chips"), "magenta"),
    "scoop_blueberry":  (SCOOP.format("bright blue blueberry"), "magenta"),
    "cherry": ("one shiny red cherry with a curved green stem, front view", "blue"),
    "cookie": ("one round chocolate chip cookie, front view", "magenta"),
    "icecream_icon": ("one waffle ice cream cone with three round scoops stacked, pink, brown and green, a red cherry on top, front view, whole cone visible", "blue"),
    "dough":  (f"one round flat raw pizza dough base with a puffy pale crust rim, plain, no sauce, no toppings, {TOP}", "blue"),
    "top_tomato":    (f"one single round slice of red tomato, {TOP}", "blue"),
    "top_mushroom":  (f"one single slice of white mushroom, {TOP}", "magenta"),
    "top_pepper":    (f"one single ring slice of green bell pepper, {TOP}", "magenta"),
    "top_olive":     (f"one single round slice of black olive with a hole in the middle, {TOP}", "magenta"),
    "top_pineapple": (f"one single chunk of yellow pineapple, {TOP}", "magenta"),
    "sauce_jar":  ("one glass jar full of red tomato sauce with a wooden spoon in it, front view", "blue"),
    "cheese":     ("one wedge of yellow cheese with holes next to a small pile of grated cheese, front view", "magenta"),
    "oven":       ("one cute round brick pizza oven with a big dark arched opening in the front and a warm orange fire glowing inside, small chimney on top, front view, whole oven visible", "blue"),
    "pizza_icon": (f"one whole round baked pizza with melted cheese, tomato slices, mushrooms and green pepper, {TOP}", "blue"),
}
OBJECTS.update({
    "dough_ball":  ("one smooth round ball of raw pizza dough dusted with a little flour, just the dough ball alone, front view", "blue"),
    "rolling_pin": ("one wooden rolling pin lying perfectly horizontal, with two handles, side view, whole rolling pin visible", "blue"),
    "ladle":       ("one metal soup ladle full of red tomato sauce, handle pointing up to the right, whole ladle visible", "blue"),
    "grater":      ("one hand holding nothing, just a small pile of grated yellow mozzarella cheese shreds, top view", "blue"),
    "cutter":      ("one pizza cutter wheel with a red handle, handle pointing up, whole cutter visible, front view", "blue"),
    "bowl":        (f"one empty round white ceramic bowl, {TOP}", "magenta"),
    "top_pepperoni": (f"one single round slice of red pepperoni sausage, {TOP}", "blue"),
    "top_corn":      (f"three yellow sweetcorn kernels close together, {TOP}", "magenta"),
    "top_prawn":     (f"one single cooked pink prawn shrimp curled up, {TOP}", "blue"),
    "top_ham":       (f"one single small square piece of pink ham meat, {TOP}", "blue"),
    "oven_wide":  ("one big wide brick pizza oven seen straight from the front, a very wide low arched opening that takes up most of "
                   "the front, a flat empty stone floor inside the opening, a warm orange fire glowing at the back, no pizza inside, "
                   "whole oven visible", "blue"),
    "jar_chili":  ("one glass spice shaker jar with a metal lid with holes, full of bright red chili flakes, front view, whole jar visible", "blue"),
    "jar_herb":   ("one glass spice shaker jar with a metal lid with holes, full of dried green herbs, front view, whole jar visible", "magenta"),
    "jar_honey":  ("one glass honey jar full of golden honey with a wooden honey dipper stick in it, front view, whole jar visible", "blue"),
    "top_basil":     (f"one single fresh green basil leaf, {TOP}", "magenta"),
})
SCENES = {
    "kitchen": ("3D animated cartoon background scene in the style of a modern family animation film, inside a cozy cheerful pizzeria "
                "kitchen, warm red brick wall with wooden shelves holding jars and plants across the top half, a huge clean light "
                "wooden kitchen counter table top filling the whole bottom half of the picture, the counter is completely empty, "
                "warm soft light, nobody in the scene, no food on the counter, no text, no watermark", 1536, 1024),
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
        elif n in OBJECTS:
            subj, bg = OBJECTS[n]
            p, w, h = OBJ + subj + END.format(bg=bg), 1024, 1024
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
        names = {"all": list(SUBJECTS) + list(SCENES), "food": list(OBJECTS)}.get(sys.argv[2], sys.argv[2].split(","))
        seeds = [int(s) for s in sys.argv[3].split(",")] if len(sys.argv) > 3 else [11, 23]
        t2i(names, seeds)
    else:
        edit(sys.argv[2], sys.argv[3], [int(s) for s in sys.argv[4].split(",")], sys.argv[5])
