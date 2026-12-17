# What Codex actually did — "If I Live" (IfILive_Thread → IfILive_V2)

Source folders in this workspace: `IfILive_Thread/` (film.py → paper.py → edition.py →
folio.py, plus 5 mp4 iterations) and `IfILive_V2/` (build.py *generates* render.py by
patching folio.py; no_captions.py; sync.py + sound-cues.csv). All films: **1080×1920,
30 fps, 3052 frames, 101.73 s**, voiceover only (no on-camera speaker).

## 1 · The renderer (the whole trick)

One function, `frame(t)`, draws everything with OpenCV + Pillow text masks and returns a
1080×1920 uint8 image. Time is a float in seconds.

- **Scene clock:** `T = [0, 5.01, 12.69, 18.32, 24.94, 33.48, 35.02, 39.82, 45.27, 52.36,
  59.16, 65.93, 71.15, 76.62, 80.51, 86.22, 89.19, 93.08, 96.17, 100.08, 101.734]`
  (20 scenes). `i = searchsorted(T,t)-1`, `q = t-T[i]` (in-scene time),
  `p = q/duration`, `v = ease(q/0.65)` (entrance fade), `ease` = smoothstep.
- **Base layer every frame:** near-black navy sky with a radial glow (warm variant
  35–39 s and 85–99 s), 220 seeded stars drifting down (`9+32z` px/s, twinkle
  `sin(j+t)`), then the scene draws over it (most scenes repaint paper/ink as needed),
  then grain: `np.roll(grain, int(t*673), axis=0)` added with `cv2.add`.
- **Helpers closed over `im`:** `line` (antialiased polyline), `dot`, `ring`, `poly`,
  `box`, `label` (Pillow-rendered text mask, alpha-blended, auto-shrunk to ≤930 px
  wide — V2: 910 px with `INTER_AREA`), `blend` (colour lerp), `thread`, `person`,
  `birds`, `hills`, `portal`, `field`, `leaf`, `flower`, `ground`.
- **Colour convention (trap!):** tuples are authored as RGB and only converted at encode
  (`cvtColor(..., COLOR_RGB2BGR)` before JPEG). Reversing this reds/teals swap.
- **Captions:** Thread/Folio burned the SRT with ffmpeg `subtitles=` (Arial 8.6 bold,
  MarginV 34). V2 draws them in-engine: Inter-600, 49 px, `(255,250,239)`, centred
  x=540, y=1637, active cue only, hard in/out. `no_captions.py` = same film, caption pass
  removed (viewers add their own).
- **Encode:** 4-process pool, chunks of 6 frames → MJPEG pipe → ffmpeg libx264
  `veryfast`, CRF 17–20, `yuv420p`, `+faststart`, audio `copy` from the source short.
  `cv2.setNumThreads(1)` per worker. No-argument run writes a contact-sheet proof
  (`frame(T[j] + 0.73·dur)` per scene, 162×288 tiles).

## 2 · Palette & type (measured from the drawings)

| name | RGB | use |
|---|---|---|
| cream `W` | (245,232,205) | stars, text on ink |
| gold `G` | (249,173,85) | thread highlights, lived-days cells, sparks |
| brown `D` | (103,76,57) | mid thread, rings, print lines |
| coral `A`/red | (243,77,47) / (229,73,45) | thread accents, sun, scarf, the chosen door/card |
| teal `C` | (91,164,164) / (38,96,102) | remaining-days cells, hills layers, spirit figure |
| ink `K` | (10,13,18) / (15,23,31) | night ground, silhouette, bottom band |
| paper | (244,219,174) | day scenes, fields, book pages |

Type tiers: display word Playfair italic (V2: uppercase, ~89 px, y≈1420, fade from the
spoken onset over 0.35 s, on an ink band painted from y≈1530 with a 1210→1530 gradient —
in folio.py the word was lowercase Georgia-italic at mixed heights and rode a HUD);
numbers Bodoni Moda (V2) / Georgia (folio) 155–184 px; captions as above. The `titles[]`
list at the top of folio.py is dead code in Folio/V2 (only film.py used it) — V2 replaces
it with a `focus` dict mapping scene → (word, spoken-onset).

## 3 · Scene-by-scene (the 20 scenes of If_I_Live_V2)

| # | range (s) | spoken line | picture (motif) | display word |
|---|---|---|---|---|
| 0 | 0.00–5.01 | "Isn't it amazing how life can feel like a beautiful mess?" | sky, paper disc grows, tangled `thread_ball`, walking figure with scarf | BEAUTIFUL MESS (from 3.28 s) |
| 1 | 5.01–12.69 | "…I've already lived 24 years of my life." | 24 calendar tiles fill on smoothstep, last red; big `24` | YEARS |
| 2 | 12.69–18.32 | "If my lifespan is around 60 or 65 years…" | teal gauge disc, tick arc (first 24 red), sweeping hand, `60–65` | YEARS |
| 3 | 18.32–24.94 | "…roughly 8,700 days." | perspective day-grid (100×244) filling gold, white cursor cell, count `8,700` | DAYS |
| 4 | 24.94–33.48 | "…somewhere between 13,000 and 15,000 days." | same grid continues in teal, zoom settles, `13,000–15,000` | DAYS |
| 5 | 33.48–35.02 | "That's not a lot of time." | near-black beat, single gold dot shrinks, `TIME` | TIME |
| 6 | 35.02–39.82 | "…appreciate the beauty of the world more." | teal ground, cream disc, stem-leaf-flower bloom | BEAUTY (37.72) |
| 7 | 39.82–45.27 | "In this world, consciousness is the only real thing we truly experience." | eye/lens curves open, iris rays, teal→red sun grows inside, tiny figure | CONSCIOUSNESS (41.0) |
| 8 | 45.27–52.36 | "Our emotions, our thoughts, and our states of mind…" | head silhouette portal; red orb orbits, teal waves cross the portal, figure inside | MIND (47.81) |
| 9 | 52.36–59.16 | "…we easily fall for the tricks life plays on us." | illusion: 4 horizontal stair bands scrolling opposite ways, figures walking, birds | ILLUSION (56.35) |
| 10 | 59.16–65.93 | "Money issues, relationships, expectations, failures, and many other problems." | list sub-beats on word onsets: teal money stack (figure on coin) → two figures + red thread across a gap → rising bars → falling tilted cards (collapse) → target rings | money/relationships/… (each ≤64.07 s) |
| 11 | 65.93–71.15 | "Life's challenges … make us stronger and help us survive." | warm disc, hills, stem grows, 7 leaves stagger, flower blooms on top | STRONGER (68.4) |
| 12 | 71.15–76.62 | "…the conscious decisions we make." | 3 portal arches rise (2 teal, 1 red), figure walks the red path | CHOICE (74.48) |
| 13 | 76.62–80.51 | "There was a thin veil over my mind…" | `field()` sun disc, head portal, 155 contour lines (the veil) | VEIL (77.1) |
| 14 | 80.51–86.22 | "…reading books, questioning myself, paying more attention to life." | **cylindrical book mesh**: open book, 4 page turns (cover, blank, print, picture), slow zoom, then page-edge wipe into scene 15 | ATTENTION (from q>3.5) |
| 15 | 86.22–89.19 | "…that veil is slowly lifting." | same veil field, contour lines scroll away upward (the lifting) | — (band only) |
| 16 | 89.19–93.08 | "I'm beginning to understand compassion and love better." | two figures converge in the field, arms reach and meet, gold spark burst | COMPASSION → LOVE (word swaps at q=2.5) |
| 17 | 93.08–96.17 | "I'm learning to decode my own emotions." | head portal again, now holding a blooming flower; red leaves drift out | EMOTIONS (94.67) |
| 18 | 96.17–100.08 | "And now I'm trying to live my life to the fullest." | field + birds, figure walks a hill into the sun, grass strokes grow | LIVE (97.64) |
| 19 | 100.08–101.73 | "And that's why I've been thinking" (cut) | opening art reverse-zooms out into a red/paper book frame on ink (pull-back outro) | — |

Patterns to steal: **bookends** (scene 0 = scene 19 art), **motif rhyme** (head portal
returns with new contents at 8/13/17; veil lines scroll down at 13, away at 15), **one
word swap mid-scene** (compassion→love), **numbers always drawn as counting objects**
(tiles, ticks, cells) — never just typed.

## 4 · Iteration history (what improved, in order)

`film.py` (Thread.mp4): abstract line-art (thread loops, heart curve), HUD chrome
(progress bar, `I F I L I V E`, scene counter), lowercase Georgia words anywhere.
→ `paper.py`/`edition.py`: paper grounds, sun/hills `field()`, the `person()` figure.
→ `folio.py` (Folio.mp4, the base of V2): paper scenes wired to the script, book with
flat "bound folios", ffmpeg-burned SRT captions, warm sky windows.
→ `build.py`→`render.py` (V2.mp4): vendored Bodoni/Playfair/Inter fonts, uppercase
display words on a fixed band (`focus` dict), in-engine captions, day-grid/gauge
polish, walk cycles, cylindrical book mesh, closing pull-back into a book page,
list-collapse sub-beats. Note `build.py` is a *patch script over folio.py* (string
replaces) — the maintainable artifact is `render.py`, which is why this skill ships a
clean engine instead of another patch chain.

## 5 · Sound (sync.py + sound-cues.csv — read carefully)

`IfILive_V2.mp4` as shipped still carries **copied source audio** (`-c:a copy` in
render.py). The re-mix lives in `sync.py`, whose output `If_I_Live_V2_Synced.mp4` is
**not in this bundle**. Measured on the shipped mp4: integrated **−15.61 LUFS**,
true peak **−1.43 dB**, LRA 4.5 — use that as the loudness target.

What sync.py does (the recipe this skill keeps):
- **Clean stem:** `vo_trimmed.wav` (voice only) + generated pad. Pad = 4 chord sets
  (Am / F / C / G-ish roots 110, 87.3, 130.8, 98 Hz), each 31.5 s starting every
  25.5 s, 4 s raised-cosine crossfades, harmonics 1 / 0.35 / 0.12, smoothed, peak-normalised ×0.16.
- **Old-effect removal** (only if you must start from a finished mix): it knows the old
  cues (¹⁹⁰⁰ Hz ticks, 86.4 s noise swell), synthesises them, and regresses the mix
  against them with a 0.1 s sliding gain (`smooth()`). Fragile — prefer a clean stem.
- **Cue synth (48 kHz, frame = 1600 samples):** `tap` = two sines × `exp(−125x)` + noise
  tick; pitch climbs through counts (tiles 780+21j Hz, calendar 1280→1820 Hz, dial
  950+110j). `hit` = 82→79 Hz pitch-drop sine (count settles, collapse). `noise` =
  bandpassed noise (width param), `sin²` envelope windowed, ×(1+0.24 sin137x…) for paper.
  Gains are peak-normalised per cue: taps 0.04–0.095, hits 0.08–0.12, paper 0.085.
- **Sync trick — `marks(start, dur, count, offset)`:** cue frames are where the
  smoothstep `u²(3−2u)` crosses `k/count`, i.e. cues follow the *picture's ease*, not a
  metronome. Tiles: `marks(5.01, 4.65, 24, .25)`. Calendar: 29 ticks over the 8,700
  count + 50 over the 13–15k count, hit exactly at settle. Page turns: noise per turn at
  80.51/81.45/82.06/85.44 + a tap when each page lands. Footfalls: 10 taps across the
  choice walk. Veil: one 2.56 s noise swell 87.55 s. Bloom: 1.45 s noise at 37 s.
- **Verification built in:** peak assert `<0.97`, cues written to CSV
  (`frame,seconds,action` — 147 cues in the shipped csv), then the muxed file is
  re-read and the effect bus correlated against `mix − clean` (target ≈1.0) with
  per-region std printed. Keep that check.

## 6 · Known rough edges in the original (do better, don't copy)

- `frame()` mutates global `t` for scenes 0/19 and **recursively calls itself**
  (`frame(86.22)`) for the book wipe — the clean engine passes local time and a
  pre-rendered "next scene" hook instead.
- Hard-coded `M:\Video Edit\If i live\…` ffmpeg/source paths; `consola` font assumed.
  Engine discovers ffmpeg (`FFMPEG` env → PATH → candidate) and fonts (`PAPER_THREAD_FONTS`).
- Label overflow fails *silently* (patch shape mismatch → word vanishes). Proof sheet catches it.
- `build.py` patch-chain: string replaces on a copied file, `assert a in s` as the only
  guard. One canonical engine file beats five generations again.
- Captions hard-cut at cue boundaries (no fade) — intentional in V2, keep, but keep cue
  timings from the *final* voice file, not the script read.
