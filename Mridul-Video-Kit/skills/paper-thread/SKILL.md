---
name: paper-thread
description: >-
  Make a vertical (1080x1920, 30fps) poetic voiceover video in the style of Codex's
  "If I Live" films (IfILive_Thread / IfILive_V2): pure procedural OpenCV/PIL illustration,
  no camera and no found footage. One illustrated scene per spoken phrase (~3-8s), a recurring
  silhouette figure with a red scarf, sun/hills/flower/head-portal motifs in ink/paper/red/teal/gold,
  a big italic display word and small burned-in captions over a reserved bottom band, film grain,
  and frame-locked synthesized taps/paper/hits synced to counters and page turns. Use when someone
  gives a voiceover recording + script/SRT and asks for an illustrated, paper/thread,
  "If I Live"-style, animated-quote or quiet reflective vertical edit. Not editor-v1 (16:9
  HyperFrames talking-head) — do not mix the two systems.
---

# PAPER THREAD — the illustrated voiceover film

Reverse-engineered from the videos Codex built in `IfILive_Thread/` and `IfILive_V2/`
(`If_I_Live_Thread/Folio/Edition/Paper.mp4`, final `If_I_Live_V2.mp4`: 1080×1920, 30 fps,
3052 frames, 101.73 s). Full scene-by-scene evidence: `reference/breakdown-if-i-live.md`.
Read that before your first build. This skill is a **clean, parameterized extraction** of
`IfILive_V2/render.py` — same motifs, palette and numbers, none of the hard-coded `M:\…`
paths, global-`t` mutation, or recursive `frame()` calls.

> **What it is:** a silent-paper world drawn in code, one metaphor per line of voiceover.
> The voice carries it; the picture changes every phrase, not every second. There is no
> camera, no stock footage, no screenshots. Everything on screen was drawn by easing
> polygons, circles and sine curves over time.

## ⭐ The six things a first draft gets wrong

1. **One scene per *phrase*, held 3–8 s.** 20 scenes in 101.7 s (median ≈5 s). Inside a
   scene, sub-beats land on spoken words (the list scene cuts money → relationships →
   expectations → failures on the actual word onsets). Do not cut every 0.6 s like editor-v1.
2. **A recurring cast, drawn the same way every time.** One silhouette `person()` (red scarf
   is the colour signature), one `flower()`, layered `hills()`, a red sun disc, a head
   silhouette used as a portal. Cohesion comes from reuse, not variety. Every new metaphor
   is built from these primitives.
3. **Palette is locked:** ink `#0F171F`, paper `#F4DBAE`, thread-red `#E5492D`,
   teal `#266066`, gold `#F9AD55`, cream text `#F5E8CD` (RGB tuples in
   `template/build.py`). Sky is near-black navy with drifting stars and a warm glow that
   only appears in the "beauty/attention" passages. Never add colours per scene.
4. **Three type tiers, nothing between:** captions 49 px Inter-600 sentence-case at
   y≈1637 on a reserved ink band (burned in from the SRT, hard in/out on cue boundaries);
   display word ~89 px Playfair italic **UPPERCASE** at y≈1420, fading in 0.35 s *when the
   word is spoken*; numbers 155–184 px Bodoni. Text wider than 910 px is shrunk to fit.
5. **Motion is only eased primitives:** smoothstep `ease(x)=x²(3−2x)`, sine drift, a walk
   cycle `step=sin(phase)`, growth `ease(q/dur)`. No camera moves except the day-grid
   perspective warp and the book's cylindrical mesh. Every count-up follows the same
   smoothstep curve the sound taps are derived from (see Sound).
6. **Finish is grain + band.** Deterministic grain (seed 42, roll `int(t*673)` rows/frame)
   over every frame, art kept above y≈1530, captions below. If the bottom band is not
   reserved, captions fight the picture — Codex darkens it per scene.

## ⛔ Hard rules

1. **Every word on screen was said.** Captions are the SRT lines verbatim at their cue
   times. The display word is a word from the current line. Numbers are worked out from
   the script (24 years → 8,700 days) and shown exactly as spoken (`8,700`, `13,000–15,000`).
2. **One metaphor per line, literal where the line is literal.** "24 years" is a 24-tile
   calendar filling up; "60 or 65 years" is a gauge whose red arc stops at 24; "a thin veil"
   is layered wavy contour lines over a doorway; "paying attention" is a book whose pages
   turn. Abstract word → one shape-matched image (eye for consciousness, flower for beauty).
3. **Loop the opening as the ending.** Codex opens and closes on the same thread-ball +
   figure; V2 shrinks that art into a book page (closing pull-back). Bookending is the
   signature — plan scene 1 and the last scene together.
4. **Deterministic.** Seed everything (`np.random.default_rng(42)`). A re-render must be
   frame-identical; proof sheets are compared across iterations.
5. **Proof before render.** Build the contact sheet (`python build.py`, frame at
   `start + 0.73·duration` per scene) and *look at every tile* before any full render.
6. **Sound is frame-locked and quiet.** Cues are placed in frames (1600 samples/frame
   @48 kHz), taps follow the picture's smoothstep (`marks()` in `template/sound.py`),
   peaks < −1.4 dBTP, integrated ≈ −15.6 LUFS (measured on the shipped files). Never mask
   a word onset with a hit. Start from the **clean voice stem**, not a finished mix.
7. **Nothing publishes.** Deliver the mp4 for review; stop.

## Workflow

**Setup** — copy `template/` into the video project (keep the folder name `build.py`):
```powershell
Copy-Item -Recurse <skill>\template <project>\paper-thread
cd <project>\paper-thread
```
Needs: Python 3.11+, `opencv-python`, `numpy`, `Pillow` (with WOFF2 support), and ffmpeg
(found via `$env:FFMPEG`, then `PATH`; pass a path in `FFMPEG` if it is elsewhere). The measured
fonts (Bodoni Moda, Playfair Display, Inter, JetBrains Mono) and their licences ship in
`template/fonts/` and are found automatically; set `PAPER_THREAD_FONTS` to use another folder.
If no bundled font is found it falls back to the system Georgia/DejaVu/Sans/Mono — acceptable,
but the bundled fonts are the measured look.

1. **Voice + timing.** One voiceover file is the clock. Get an SRT (transcribe, fix names by
   hand). Scene boundaries `T[]` go at *line starts* in the SRT. The shipped film's `T` is
   reproduced in `reference/breakdown-if-i-live.md` — copy that table format into your `PLAN.md`.
2. **Plan one page** (`template/PLAN.md`): per scene — time range, spoken line, metaphor
   motif (from the library below), display word + its spoken onset, numbers, sound cues.
   Show the plan, get a go, then build.
3. **Scenes** — write one `draw(ctx)` per scene in `scenes.py`, or reuse the motif functions
   in `build.py` (`scn_opening`, `scn_counter_tiles`, `scn_gauge`, `scn_day_grid`,
   `scn_flower_beauty`, `scn_eye`, `scn_head_portal`, `scn_illusion`, `scn_growing_flower`,
   `scn_choice`, `scn_veil`, `scn_two_figures`, `scn_walk_field`, `scn_list_collapse`,
   `scn_book`, `scn_closing_book`, `scn_time_beat`). `ctx` gives `t, q, p, v, ease, line/dot/poly/box/label/person/flower/
   hills/field/birds/thread_ball/…`. Time everything off `ctx.q` (seconds in-scene) and the
   spoken onsets — never wall-clock.
4. **Proof:** `python build.py` → `proof.jpg` (contact sheet, 5 across). View it. Fix
   placement, overflow (silently dropped labels!), and caption legibility on paper scenes.
5. **Render:** `python build.py render voice.mp4 [--no-captions] -o out.mp4`
   (multiprocessing chunks of 6 frames → MJPEG pipe → libx264 `veryfast`, CRF 20, audio
   copy by default; `--no-captions` is Codex's `no_captions.py` variant).
6. **Sound:** adapt `template/sound.py`: taps on counters via `marks(start, dur, count)`,
   paper noise on page turns, one hit when a count *settles*, footfalls on walks. Export
   `sound-cues.csv` (`frame,seconds,action`) and keep the peak assertion.
7. **Verify final:** probe duration/size/fps, extract a frame per scene, re-check captions
   against the SRT, loudness (`ffmpeg loudnorm=print_format=json`), then hand over.

## Motif library (measured — use before inventing)

| motif | line it serves | key numbers |
|---|---|---|
| `opening_thread` / `thread_ball` | a tangled mind, the hook, the closer | paper disc grows `365+124·ease(t/4.9)`; 48 rotating loops, red every 9th |
| `person(x,y,h,col,step,phase)` | the narrator in-world | scarf polygon trails `sin(5t)`; legs swing with `step`, lift `cos(phase)` |
| `counter_tiles` | "24 years", any small count | tiles fill on smoothstep; last tile red; number lands +0.5 s later |
| `gauge` | "60 or 65 years" | tick arc from worked years (red) through spoken range; hand sweeps `−π/2+q·0.95` |
| `day_grid` | "8,700 days … 13,000–15,000 left" | 100×244 cells, gold = lived, teal = left, white cursor cell, perspective warp + zoom settle |
| `flower_beauty` / `leaf` / `flower` | beauty, growth, stronger | stem grows `ease((q−0.38)/2.85)`, leaves stagger 0.29 s apart, bloom `ease((q−2.54)/1.14)` |
| `head_portal` | mind / consciousness / emotions | head silhouette polygon, circular portal, sun disc behind; content swaps per line |
| `eye` (in `head_portal` scene 7 of the film) | consciousness | expanding lens curves, gold iris rays, teal→red sun grows inside |
| `veil_field` | "a thin veil over my mind" | 155 wavy contour lines scrolling `1510·ease(q/2.66)` (the lifting) |
| `choice_portals` | "the choice" | 3 arches rise staggered 0.32 s, third is red, figure walks the lit path |
| `list_collapse` | money / relationships / expectations / failures | sub-beat per word onset; stack → gap+thread → bars → falling cards + collapse hit |
| `book_turns` | reading, attention | cylindrical page mesh (72 strips/page), 4 turns, page-print lines; zoom `ease((q−2.36)/2.68)` |
| `two_figures` | compassion → love | figures converge, hands meet `ease((q−1.66)/1.12)`, spark burst; display word swaps mid-scene |
| `closing_book` | outro | opening art scales into a red/paper book frame on ink over 1.48 s |

Full per-scene table for the reference film: `reference/breakdown-if-i-live.md`.

## Sound (summary — details in breakdown §5)

- Pad: four slow sine-chord loops (~25.5 s each, 4 s raised-cosine crossfades, 1/f levels,
  gentle 48-sample smoothing), mixed ≈ −16 dB under voice. Only from a clean stem.
- Taps: `sin(2π·f·x)·exp(−125x)` + noise tick, pitch *rising* through a count
  (780 + 21·j Hz over 24 tiles). Paper: bandpassed noise, width 9. Hit: 82 Hz pitch-drop
  sine, only when a count settles — never on a name.
- `marks(start, dur, count, offset)`: cue frames = where the smoothstep count curve crosses
  each integer — picture and sound ease together. This is Codex's core sync trick; reuse it.

## Files

- `SKILL.md` (this) · `reference/breakdown-if-i-live.md` — what Codex actually did, scene by scene
- `template/build.py` — engine + motif library + demo scenes (run it: proof sheet, then render)
- `template/sound.py` — frame-locked cue synth (taps, paper, hits, pad, cues.csv)
- `template/PLAN.md` — beat-sheet template
- `template/fonts/` — the measured fonts (Bodoni Moda, Playfair Display, Inter, JetBrains Mono;
  SIL OFL, licences beside them), found automatically by `build.py`
- Fonts/palette: `editor-v1/assets/tokens.css` is *not* reused here; the palette lives in
  `build.py`. Do not import editor-v1 devices into this style.
