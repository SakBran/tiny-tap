"""Generate every spoken line for Tiny Tap with the local Kokoro TTS model.

Run with the shortgen venv (it has kokoro-onnx, soundfile, numpy):
    D:\\AI\\video\\shortgen\\.venv\\Scripts\\python.exe tools\\gen_voice.py [voice] [speed]
Writes assets/audio/<id>.mp3. Existing files are skipped; delete one to redo it.
"""
import os, pathlib, subprocess, sys, tempfile, time
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "audio"
MODELS = pathlib.Path(os.environ.get("SHORTGEN_MODELS", r"D:\AI\video\shortgen\models"))

COLOURS = ["red", "blue", "yellow", "green", "orange", "purple", "pink"]
SHAPES = ["circle", "square", "triangle", "star", "heart"]
ANIMALS = {"cow": "Moooo!", "dog": "Woof! Woof!", "cat": "Meow!", "duck": "Quack! Quack!",
           "sheep": "Baaa!", "pig": "Oink! Oink!", "lion": "Roar!", "frog": "Ribbit! Ribbit!"}
FRUITS = {"apple": "apples", "banana": "bananas", "orange": "oranges", "strawberry": "strawberries"}
FLAVOURS = ["strawberry", "chocolate", "vanilla", "mint", "blueberry"]
PIZZA_TOPPINGS = ["tomato", "mushroom", "pepper", "olive", "pineapple"]
NUMBERS = ["One", "Two", "Three", "Four", "Five"]


def lines():
    d = {
        "hello": "Hi! I'm Webby! Let's play!",
        "g_bubbles": "Bubbles!", "g_animals": "Animals!", "g_find": "Find it!", "g_count": "Let's count!",
        "pop": "Pop the bubbles!", "tap_animal": "Tap an animal!", "try": "Try again!",
        "cheer1": "Great job!", "cheer2": "Yay! You did it!", "cheer3": "Super!",
        "cheer4": "Amazing!", "cheer5": "Wow!",
    }
    d.update({
        "ice_pick": "Pick a cone!", "ice_scoop": "Add some ice cream!", "ice_top": "Put something on top!",
        "ice_eat": "Time to eat!", "yum": "Yummy!",
        "scoop1": "One scoop!", "scoop2": "Two scoops!", "scoop3": "Three scoops!",
        "t_cherry": "A cherry!", "t_sprinkles": "Sprinkles!", "t_cookie": "A cookie!",
        "hs_walls": "Pick the walls!", "hs_roof": "Now the roof!", "hs_door": "Add a door!", "hs_win": "Add the windows!",
        "hs_chim": "Put on the chimney!", "hs_garden": "Decorate the garden!", "hs_done": "What a lovely house!",
        "w_square": "Square windows!", "w_circle": "Round windows!", "w_star": "Star windows!",
        "gd_tree": "A tree!", "gd_flowers": "Flowers!", "gd_dog": "A dog!", "gd_cat": "A cat!",
        "pz_sauce": "Put on the sauce!", "pz_cheese": "Now the cheese!", "pz_top": "Add your toppings!",
        "pz_bake": "Into the oven!", "pz_hot": "Hot pizza! Let's eat!", "pz_done": "All gone! Yummy!", "n6": "Six!",
    })
    for f in FLAVOURS:
        d[f"fl_{f}"] = f"{f.capitalize()}!"
    for t in PIZZA_TOPPINGS:
        d[f"p_{t}"] = f"{t.capitalize()}!"
    for c in COLOURS:
        d[f"c_{c}"] = f"{c.capitalize()}!"
    for a, s in ANIMALS.items():
        d[f"a_{a}"] = f"{a.capitalize()}! The {a} says, {s}"
    for c in COLOURS:
        for s in SHAPES:
            d[f"find_{c}_{s}"] = f"Find the {c} {s}!"
            d[f"yes_{c}_{s}"] = f"Yes! The {c} {s}!"
    for i, n in enumerate(NUMBERS, 1):
        d[f"n{i}"] = f"{n}!"
    for one, many in FRUITS.items():
        d[f"count_{one}"] = f"Count the {many}!"
        for i, n in enumerate(NUMBERS, 1):
            d[f"total_{i}_{one}"] = f"{n}! {n} {one if i == 1 else many}!"
    return d


def trim(a, sr, thr=0.01, keep=0.05):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    return a[max(0, idx[0] - int(keep * sr)): min(len(a), idx[-1] + int(keep * sr))]


def main():
    voice = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
    speed = float(sys.argv[2]) if len(sys.argv) > 2 else 0.9
    OUT.mkdir(parents=True, exist_ok=True)
    todo = {k: v for k, v in lines().items() if not (OUT / f"{k}.mp3").exists()}
    print(f"{len(todo)} lines to make, voice {voice}, speed {speed}", flush=True)
    if not todo:
        return
    k = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "line.wav")
        for i, (key, text) in enumerate(todo.items(), 1):
            a, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
            a = trim(np.asarray(a, np.float32), sr)
            a = a / max(1e-6, float(np.abs(a).max())) * 0.89          # same loudness for every clip
            sf.write(wav, a, sr)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "56k",
                            str(OUT / f"{key}.mp3")], check=True)
    print(f"done: {len(todo)} lines in {time.perf_counter() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
