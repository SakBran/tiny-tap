# Tiny Tap – Toddler Games

Seven gentle tap games for children aged 2–3, hosted by Webby the little spider hero.
Static files only: `index.html`, pictures in `assets/img/` and voice clips in
`assets/audio/`. No server, no build, no dependencies, no ads, no tracking.

Everything was made on a local PC:

- **Voice** — Kokoro TTS, voice `af_heart` (`tools/gen_voice.py`). To change a line, edit
  the script, delete that mp3 and run it again.
- **Pictures** — Qwen-Image 2.1 Turbo through ComfyUI (`tools/gen_art.py`), then the flat
  studio background is cut away (`tools/cut_art.py`). Webby is an original character.
  Note: this Qwen-Image build has a **non-commercial licence**, so keep the game free.

| Game | What the child does | What it builds |
|---|---|---|
| Bubbles | Pops floating bubbles; hears the colour name | Hand–eye coordination, colour words |
| Animals | Taps an animal; hears its name and sound | Vocabulary, cause and effect |
| Find | Hears "Find the blue star" and taps it | Colour and shape recognition, listening |
| Count | Taps fruit into a basket while counting 1–5 | One-to-one counting, numerals |
| Ice cream | Picks a cone, stacks up to 3 scoops, adds toppings, feeds Webby | Flavour and colour words, counting to 3, sequencing |
| Pizza | Sauce, cheese, toppings where tapped, bakes it, eats 6 slices | Food words, cause and effect, aiming, counting to 6 |
| House | Picks walls, roof, door, windows and chimney one by one, then decorates the garden | Colours and shapes, parts of a house, sequencing |

There is no score, timer or way to lose. A wrong tap only wobbles; after two misses the
right answer glows.

## For grown-ups

- **Leave a game:** tap the home button (top left).
- **Sound:** speaker button at the top right of the home screen. Tap the caption at the
  top of a game to hear it again.
- If a voice clip cannot load, the game falls back to the device's built-in English voice.
- Tip: use "Add to Home Screen" on the phone for a full-screen view.

## Run locally

Open `index.html` in any modern browser.

## Deploy

Every push to `main` runs `.github/workflows/pages.yml`: it checks the page script and that
every picture and voice clip exists (`node tools/check.mjs`), then publishes `index.html` and
`assets/` to GitHub Pages.
