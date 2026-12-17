"""
PAPER THREAD engine — vertical illustrated voiceover film (1080x1920 @30fps).

Clean extraction of Codex's IfILive_V2/render.py. Differences from the original:
  * ffmpeg/fonts are discovered (env FFMPEG / PAPER_THREAD_FONTS, PATH, candidates),
    never hard-coded;
  * scenes are `Scene(start, end, draw, word, word_at)` objects, not `i == N` branches;
  * no global-`t` mutation and no recursive frame() calls (book wipe -> fade);
  * colours are RGB tuples, converted to BGR only at JPEG encode (keep it that way).

Usage (in your own project folder, `scenes.py` next to this file):
  python build.py                      -> proof.jpg contact sheet (one frame/scene)
  python build.py render voice.mp4     -> out.mp4 (audio copied from voice.mp4)
  python build.py render voice.mp4 --no-captions -o final.mp4
  python build.py render voice.mp4 --seconds 3 -o smoke.mp4   # smoke test

Without scenes.py a 6-scene demo (the If I Live opening motifs) is used.
Fonts ship in ./fonts beside this file (override with PAPER_THREAD_FONTS); missing ones fall
back to the system serif/sans/mono.
"""
import functools, math, os, shutil, subprocess, sys
from dataclasses import dataclass, field
from math import cos, pi, sin
from pathlib import Path

import cv2 as c
import numpy as np
from PIL import Image, ImageDraw, ImageFont

c.setNumThreads(1)
W, H, FPS = 1080, 1920, 30

# --- measured palette (RGB tuples) ------------------------------------------
CREAM = (245, 232, 205); GOLD = (249, 173, 85); BROWN = (103, 76, 57)
CORAL = (243, 77, 47); TEAL_L = (91, 164, 164); INK_NIGHT = (10, 13, 18)
INK = (15, 23, 31); PAPER = (244, 219, 174); RED = (229, 73, 45); TEAL = (38, 96, 102)
CAP_COL = (255, 250, 239)

u = np.linspace(0, 1, 200); a = u * 2 * pi


def ease(x):
    x = min(1.0, max(0.0, float(x)))
    return x * x * (3 - 2 * x)


def blend(x, y, f):
    return tuple(int(i + (j - i) * f) for i, j in zip(x, y))


# --- fonts --------------------------------------------------------------------
def _font_dirs():
    here = Path(__file__).resolve()
    cands = [os.environ.get("PAPER_THREAD_FONTS"), Path.cwd() / "assets" / "fonts",
             Path.cwd() / "fonts", here.parent / "fonts", here.parent / "assets" / "fonts"]
    if len(here.parents) > 2:   # repo layout: skills/paper-thread/template/build.py -> skills/editor-v1/assets/fonts
        cands.append(here.parents[2] / "editor-v1" / "assets" / "fonts")
    return [Path(p) for p in cands if p and Path(p).is_dir()]


FONT_FILES = {"num": "BodoniModa-700.woff2", "display": "PlayfairDisplay-Italic-Var-latin.woff2",
              "cap": "Inter-600.woff2", "mono": "JetBrainsMono-400.woff2"}
FONT_FALLBACK = {
    "num": ["georgia.ttf", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf", "Times New Roman.ttf"],
    "display": ["georgiai.ttf", "DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf", "Times New Roman Italic.ttf"],
    "cap": ["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"],
    "mono": ["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"],
}


def _system_font(name):
    """First existing system font file for a fallback name (Windows, macOS, Linux)."""
    roots = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
             Path("/System/Library/Fonts/Supplemental"), Path("/System/Library/Fonts"),
             Path("/Library/Fonts"), Path.home() / "Library/Fonts",
             Path("/usr/share/fonts"), Path("/usr/share/fonts/truetype/dejavu"),
             Path("/usr/share/fonts/truetype/liberation"), Path("/usr/share/fonts/truetype/msttcorefonts"),
             Path("/usr/local/share/fonts"), Path.home() / ".fonts", Path.home() / ".local/share/fonts"]
    for root in roots:
        if (root / name).exists():
            return str(root / name)
    return None


@functools.lru_cache(512)
def _text_mask(s, size, kind):
    path = None
    for d in _font_dirs():
        if (d / FONT_FILES[kind]).exists():
            path = str(d / FONT_FILES[kind]); break
    if path is None:
        path = next((p for p in (_system_font(n) for n in FONT_FALLBACK[kind]) if p), None)
    if path is None:
        raise SystemExit(f"paper-thread: no font for '{kind}'. Keep template/fonts/ beside build.py "
                         "or set PAPER_THREAD_FONTS to a folder with Bodoni/Playfair/Inter/JetBrains fonts.")
    f = ImageFont.truetype(path, size)
    l, b, r, h = f.getbbox(s)
    m = Image.new("L", (r - l + 6, h - b + 6))
    ImageDraw.Draw(m).text((3 - l, 3 - b), s, font=f, fill=255)
    return np.asarray(m)


# --- deterministic sky/stars/grain (seed 42, as in the original) --------------
_RNG = np.random.default_rng(42)
STARS = _RNG.random((220, 3))
GRAIN = _RNG.integers(0, 10, (H, W), dtype="uint8")
_Y, _X = np.mgrid[-1:1:480j, -1:1:270j]


def _sky(warm):
    glow = np.exp(-((_X * .83) ** 2 + ((_Y - .04) * 1.55) ** 2) * 2)
    return np.uint8(np.array(INK_NIGHT) + glow[:, :, None] * np.array([121, 56, 17] if warm else [13, 22, 26]))


BGS = [_sky(0), _sky(1)]


def warm_at(t, windows):
    w = 0.0
    for s, e in windows:
        w = max(w, ease((t - s) / 2) * (1 - ease((t - e) / 1.5)))
    return w


# --- captions -------------------------------------------------------------------
def stamp(s):
    h, m, b = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(b)


def load_srt(path):
    caps = []
    for block in Path(path).read_text(encoding="utf-8-sig").strip().split("\n\n"):
        lines = block.splitlines()
        if len(lines) < 3:
            continue
        caps.append((*map(stamp, lines[1].split(" --> ")), " ".join(lines[2:])))
    return caps


# --- canvas / drawing context ---------------------------------------------------
class Ctx:
    """One frame. `q` = seconds into the scene, `p` = scene progress 0..1."""

    def __init__(self, im, t, scene):
        self.im = im; self.t = t; self.scene = scene
        self.i = scene.index; self.q = t - scene.start
        self.p = self.q / max(scene.end - scene.start, 1e-6); self.v = ease(self.q / .65)

    def clone(self, im):
        return Ctx(im, self.t, self.scene)

    def line(self, x, y, col=CREAM, w=1):
        pts = np.int32(np.column_stack(np.broadcast_arrays(x, y)))
        c.polylines(self.im, [pts], False, col, w, c.LINE_AA)

    def dot(self, x, y, r, col):
        c.circle(self.im, (int(x), int(y)), max(1, int(r)), col, -1, c.LINE_AA)

    def ring(self, x, y, r, col=BROWN, w=1):
        self.line(x + r * np.cos(a), y + r * np.sin(a), col, w)

    def poly(self, pts, col):
        c.fillPoly(self.im, [np.int32(pts)], col, c.LINE_AA)

    def box(self, x, y, w, h, col):
        c.rectangle(self.im, (int(x), int(y)), (int(x + w), int(y + h)), col, -1, c.LINE_AA)

    def label(self, s, y, size=89, col=CREAM, kind="display", x=540, alpha=1.0, upper=True):
        """Centred text at height y. kind: display|num|cap|mono. Returns False if dropped (overflow)."""
        if not s:
            return True
        if upper and kind != "cap":
            s = s.upper()
        m = _text_mask(s, size, kind); h, w = m.shape
        if w > 910:
            m = c.resize(m, (910, int(h * 910 / w)), interpolation=c.INTER_AREA); h, w = m.shape
        l, b = int(x - w / 2), int(y - h / 2)
        patch = self.im[b:b + h, l:l + w]
        if patch.shape[:2] != (h, w):
            return False  # off-canvas: the original failed silently; proof sheet catches it
        z = m[:, :, None] * (alpha / 255.)
        patch[:] = patch * (1 - z) + np.array(col) * z
        return True

    # --- recurring motifs -----------------------------------------------------
    def thread_ball(self, x, y, r, f=1.0):
        for j in range(48):
            h = j / 48; ang = a + self.t * .4 + h * pi; z = ang * 3 + j * .08
            rr = r * (.73 + .24 * np.cos(z) + f * .22 * np.sin(ang * 5 + j * .23))
            self.line(x + rr * np.cos(ang), y + rr * np.sin(ang) + r * .26 * np.sin(z + self.t),
                      blend(BROWN, GOLD, h) if j % 9 else CORAL, 2 if j % 9 == 0 else 1)

    def person(self, x, y, h, col=INK, step=0.0, phase=0.0):
        """Silhouette figure. `step` in [-1,1] swings the legs; `phase` drives the walk lift."""
        def shape(pts, color):
            self.poly([(x + h * b, y + h * d) for b, d in pts], color)
        for e in (-1, 1):
            b = e * .049 + .123 * step * e
            lift = max(0, math.cos(phase) * e) * .069 if step else 0
            k = b * .46 + .073 * (lift / .069 if lift else 0)
            shape([(e * .05 - .038, -.48), (k - .034, -.22 - lift * .5), (b - .023, -.01 - lift),
                   (b + .069, -.01 - lift), (b + .022, -.045 - lift), (k + .031, -.22 - lift * .5),
                   (e * .05 + .038, -.48)], col)
        shape([(-.045, -.84), (-.105, -.80), (-.138, -.51), (-.11, -.50), (-.079, -.66), (-.116, -.33),
               (.114, -.33), (.085, -.66), (.12, -.51), (.14, -.52), (.107, -.80), (.041, -.85),
               (.03, -.92), (-.034, -.92)], col)
        c.ellipse(self.im, (int(x), int(y - .924 * h)), (int(.06 * h), int(.078 * h)), 0, 0, 360, col, -1, c.LINE_AA)
        # red scarf (paper if the figure itself is red)
        shape([(-.055, -.85), (.05, -.849), (.06, -.81), (-.05, -.816), (-.19, -.79),
               (-.32, -.82 + .046 * sin(5 * self.t)), (-.18, -.83)], RED if col != RED else PAPER)

    def birds(self, x, y):
        for j in range(6):
            bx = x + j * 55 + self.q * 33; by = y + sin(j * 7.5) * 78 - self.q * 14; r = 14 + j * 2
            self.line(bx + r * (u * 2 - 1),
                      by - abs(u * 2 - 1) * sin(self.t * 4 + j) * r * .75 - 6 * np.abs(np.sin(2 * pi * u)), INK, 3)

    def hills(self, y):
        for j in range(5):
            z = y + j * 115 + 100 * np.sin(u * 4.3 + j * 2.5 + .12 * self.q) + 22 * np.sin(u * 19 + j + .25 * self.q) \
                + 9 * np.sin(u * 41 + j) + 4 * np.sin(u * 187 + j)
            self.poly(np.column_stack((np.r_[0, W * u, W], np.r_[H, z, H])), blend(TEAL, INK, j / 4))

    def portal(self, x, y, r, h, col):
        self.dot(x, y, r, col); self.box(x - r, y, 2 * r, h, col)

    def ground(self, y):
        self.poly(np.column_stack((np.r_[0, W * u, W],
              np.r_[H, y + 27 * np.sin(u * 7) + 7 * np.sin(u * 39) + 3 * np.sin(u * 142), H])), INK)

    def field(self):
        """Paper day ground: red sun disc + scanlines + layered hills. Sets the ink band."""
        self.im[:] = PAPER
        self.dot(560, 645 - 85 * self.p, 365, RED)
        for b in range(21):
            self.box(0, 680 + b * 16, W, 1 + b * .25, PAPER)
        self.hills(980)
        self.im[1530:] = INK

    def leaf(self, x, y, h, ang, width, col):
        dx, dy = cos(ang), sin(ang); z = h * u; w = width * np.sin(pi * u) ** .82
        xx, yy = x + z * dx, y + z * dy
        self.poly(np.column_stack([np.r_[xx - w * dy, (xx + w * dy)[::-1]],
                                   np.r_[yy + w * dx, (yy - w * dx)[::-1]]]), col)
        self.line(xx[:160], yy[:160], blend(col, INK, .32), 2)

    def flower(self, x, y, r, bloom):
        for j in range(21):
            hh = j * 2.4; length = r * (1 - j * .022) * (.22 + .78 * bloom)
            self.leaf(x, y, length, -pi / 2 + (hh % (2 * pi) - pi) * (.12 + .88 * bloom),
                      length * .245, blend(RED, CREAM, .036 * j))
        self.dot(x, y, r * .161 * bloom, GOLD)
        for j in range(55):
            d = r * .019 * bloom * math.sqrt(j)
            self.dot(x + d * cos(j * 2.4), y + d * sin(j * 2.4), r * .011, INK)

    def head_silhouette(self, cx=485, portal_cy=632):
        """Big head profile with a circular portal cut out (drawn as ink shape + paper portal)."""
        self.dot(485, 684, 325, INK)
        self.poly([(292, 710), (763, 554), (797, 740), (875, 844), (805, 868), (795, 914), (759, 926),
                   (793, 955), (759, 976), (735, 1068), (591, 1060), (646, 1240), (985, 1460), (1080, 1920),
                   (0, 1920), (0, 1430), (322, 1170), (332, 958)], INK)
        self.portal(475, portal_cy, 103, 211, PAPER)

# --- scenes ---------------------------------------------------------------------
@dataclass
class Scene:
    start: float
    end: float
    draw: object = None            # callable(Ctx)
    word: str = ""                 # display word (uppercase Playfair italic, bottom band)
    word_at: float = None          # absolute seconds the word is spoken (default: start)
    word_y: int = 1420
    word_size: int = 89
    band: bool = True              # gradient band above y=1540 (off for number scenes: it would fade the digits)
    index: int = field(default=-1, repr=False)

    def __post_init__(self):
        if self.word_at is None:
            self.word_at = self.start


@dataclass
class Config:
    scenes: list
    captions: list = field(default_factory=list)   # (start, end, text)
    warm_windows: list = field(default_factory=list)  # [(s,e), ...] warm sky passages
    show_captions: bool = True

    def __post_init__(self):
        for i, s in enumerate(self.scenes):
            s.index = i
        assert self.scenes and self.scenes[0].start == 0
        assert all(b.start >= a.end for a, b in zip(self.scenes, self.scenes[1:])), "scenes overlap"
        self.duration = self.scenes[-1].end

    def at(self, t):
        for s in self.scenes:
            if s.start <= t < s.end:
                return s
        return self.scenes[-1]


def frame(t, cfg: Config):
    """Render one RGB frame at time t (seconds)."""
    scene = cfg.at(t)
    warm = warm_at(t, cfg.warm_windows)
    im = c.resize(c.addWeighted(BGS[0], 1 - warm, BGS[1], warm, -4), (W, H))
    ctx = Ctx(im, t, scene)
    # drifting stars (skip drawing cost when a scene repaints fully; same result)
    for j, (x, y, z) in enumerate(STARS):
        ctx.dot(x * W, (y * H - t * (9 + 32 * z)) % H, 1 + z * 2,
                blend(INK_NIGHT, CREAM, .12 + .26 * z * (.5 + .5 * sin(j + t))))
    if scene.draw:
        scene.draw(ctx)
    # display word on the reserved band
    if scene.word and t >= scene.word_at:
        im[1540:] = INK
        if scene.band:
            for b in range(1210, 1540, 10):
                m = ease((b - 1210) / 180)
                im[b:b + 10] = c.addWeighted(im[b:b + 10], 1 - m, np.full_like(im[b:b + 10], INK), m, 0)
        ctx.label(scene.word, scene.word_y, scene.word_size, CREAM, "display",
                  alpha=ease((t - scene.word_at) / .35))
    # burned-in caption (V2 in-engine style)
    if cfg.show_captions:
        for s0, s1, text in cfg.captions:
            if s0 <= t < s1:
                ctx.label(text, 1637, 49, CAP_COL, "cap", alpha=1.0, upper=False)
                break
    g = np.roll(GRAIN, int(t * 673), axis=0)
    c.add(im, c.cvtColor(g, c.COLOR_GRAY2RGB), dst=im)
    return im


# --- reusable scene motifs (ports of the If I Live scenes) ----------------------
def opening_art(ctx: Ctx, tt=None):
    """Thread-ball disc + walking figure. tt = local time (scene 0: q; closer: -q)."""
    tt = ctx.q if tt is None else tt
    z = ease(tt / 4.9)
    ctx.dot(540, 755, 365 + 124 * z, PAPER)
    ctx.thread_ball(540, 753, 285 + 122 * z, .7)
    ctx.ground(1090)
    phase = z * 4 * pi
    ctx.person(540, 1081 - 6 * abs(sin(phase)), 252 + 114 * z, INK, sin(phase), phase)


def scn_opening(ctx):
    opening_art(ctx)
    ctx.label("beautiful mess", 1370, 92, CREAM, "display", alpha=ease((ctx.q - 3.28) / .37))


def scn_counter_tiles(ctx, total=24, cols=4, word="years"):
    k = total * ease(ctx.q / 4.65)
    for j in range(total):
        x = 540 + (j % cols - (cols - 1) / 2) * 157; y = 435 + (j // cols) * 130
        f = ease((k - j) * 2)
        c.rectangle(ctx.im, (int(x - 65), y - 50), (int(x + 65), y + 50),
                    blend((46, 54, 54), CORAL if j == total - 1 else CREAM, f), -1)
        ctx.label("%02d" % (j + 1), y, 32, INK_NIGHT if f > .5 else CREAM, "mono", x, upper=False)
    if ctx.q > 4.1:
        ctx.label(str(total), 1332, 184, CREAM, "num", alpha=ease((ctx.q - 4.1) / .48))


def scn_gauge(ctx, lived=24, lo=60, hi=65):
    n = lo + (hi - lo) * ease((ctx.q - 2.6) / .47)
    ctx.dot(540, 820, 325, TEAL); ctx.ring(540, 820, 329, GOLD, 3)
    hnd = -1.57 + ctx.q * .95
    ctx.line([540, 540 + 306 * cos(hnd)], [820, 820 + 306 * sin(hnd)], INK, 19)
    for j in range(81):
        hh = pi * (.72 + j * 1.56 / 80); r = 387 if j % 5 else 353
        ctx.line([540 + r * cos(hh), 540 + 422 * cos(hh)], [820 + r * sin(hh), 820 + 422 * sin(hh)],
                 CORAL if j < lived else CREAM if j <= n else BROWN, 4)
    hh = pi * (.72 + n * 1.56 / 80); ctx.dot(540 + 330 * cos(hh), 820 + 330 * sin(hh), 10, GOLD)
    ctx.label(f"{lo}" if ctx.q < 2.9 else f"{lo}\u2013{hi}", 790, 171, CREAM, "num")
    ctx.label("years", 971, 56, CREAM, "display")


def scn_day_grid(ctx, offset=0, span=8700, dur=3.15, col=GOLD, text="8,700", text_from=99.0):
    """Perspective wall of day-cells filling on a smoothstep; white cursor on the last cell."""
    t_abs = ctx.t
    k = offset + span * ease(ctx.q / dur)
    zoom = 1 + 4 * (1 - ease(ctx.q / 3.2)) + .61 * ease((ctx.q - 3.7) / 3.8) - .69 * ease((ctx.q - 7.7) / 6.1)
    grid = np.zeros((244, 100, 3), np.uint8) + np.array([54, 59, 56], np.uint8)
    grid.reshape(-1, 3)[:int(k)] = col
    tile = c.resize(grid, (800, 1464), interpolation=0)
    tile[::6] = INK_NIGHT; tile[1::6] = INK_NIGHT; tile[:, ::8] = INK_NIGHT; tile[:, 1::8] = INK_NIGHT
    gy, gx = divmod(int(k), 100)
    if gy < 244:
        c.rectangle(tile, (gx * 8, gy * 6), (gx * 8 + 8, gy * 6 + 6), CREAM, -1)
    dst = np.float32([[155, 300], [925, 300], [1040, 1460], [40, 1460]])
    M = c.getPerspectiveTransform(np.float32([[0, 0], [800, 0], [800, 1464], [0, 1464]]),
                                  (dst - [540, 620]).astype("float32") * zoom + np.float32([540, 620]))
    c.warpPerspective(tile, M, (W, H), dst=ctx.im, borderMode=c.BORDER_TRANSPARENT)
    for j in range(1080, H, 10):
        ctx.im[j:j + 10] = c.convertScaleAbs(ctx.im[j:j + 10], alpha=1 - .94 * ease((j - 1080) / 205))
    if ctx.q >= text_from:
        ctx.label(text, 1340, 155, CREAM, "num")


def scn_flower_beauty(ctx):
    ctx.im[:] = TEAL
    ctx.dot(540, 756, 424, PAPER)
    x = 540 + 23 * sin(ctx.t * 2)
    ctx.line(540 + (x - 540) * u + 43 * np.sin(u * 2 * pi), 1570 - 850 * u, INK, 13)
    for j in range(4):
        b = .17 + .151 * j
        ctx.leaf(540 + (x - 540) * b + 43 * sin(b * 2 * pi), 1570 - 850 * b,
                 291 * ease(ctx.q - .28 * j), -.65 - (j % 2) * 1.91 + .09 * sin(ctx.t * 2 + j),
                 77 * ease(ctx.q - .28 * j), INK)
    ctx.flower(x, 720, 370, ease((ctx.q - .21) / 2.77))
    ctx.ground(1500)


def scn_eye(ctx):
    op = .06 + .94 * ctx.v
    for j in range(18):
        y = op * (242 + j * 9) * np.sin(pi * u) ** 1.25
        for s in (-1, 1):
            ctx.line(64 + 952 * u, 800 + s * y, blend(CREAM, BROWN, j / 18))
    for j in range(300):
        hh = j * 2.4; r = (188 + 33 * sin(j * 33)) * op
        ctx.line([540 + r * cos(hh), 540 + 80 * op * cos(hh + .19)],
                 [800 + r * sin(hh), 800 + 80 * op * sin(hh + .19)], GOLD if j % 4 else TEAL_L, 2)
    ctx.dot(540, 800, op * (95 + 35 * sin(ctx.q * 2)), INK_NIGHT)
    radius = op * (72 + 315 * ease((ctx.q - 3.22) / 2.1))
    ctx.dot(540, 800, radius, TEAL); ctx.dot(540, 800 - radius * .21, radius * .53, RED)
    if radius > 32:
        ctx.person(540, 800 + radius * .74, radius * .74, INK)
    ctx.dot(540 + radius * .49, 800 - radius * .54, op * 15, CREAM)


def scn_head_portal(ctx, content="waves"):
    ctx.field()
    ctx.head_silhouette()
    if content == "waves":
        ctx.dot(476 + 122 * sin(ctx.q * .82), 650 + 90 * cos(ctx.q * .82), 81, RED)
        for j in range(4):
            x = np.linspace(250, 702, 150); y = 744 + j * 27 + 23 * np.sin(x * .022 + ctx.q * 2 + j)
            m = (x - 476) ** 2 + (y - 691) ** 2 < 246 ** 2
            ctx.line(x[m], y[m], TEAL, 9)
        ctx.person(475, 837, 176)
    elif content == "flower":
        ctx.flower(476, 691, 224, ease(ctx.q / 2.35))
        for j in range(8):
            f = ease((ctx.q - j * .16) / 2)
            ctx.leaf(453 + f * 449, 678 - f * 530 + 65 * sin(j * 7 + ctx.q), 64 * f, -ctx.q + j, 16 * f, RED)
    else:
        ctx.person(475, 844, 129)


def scn_illusion(ctx):
    ctx.im[:] = PAPER
    ctx.dot(724, 519, 194, RED)
    for j in range(4):
        for b in range(19):
            x = 60 * b; d = 650 + j * 300 + (b if j % 2 else 18 - b) * 24 - 210 * ctx.p
            ctx.box(x, d, 60, 1450, blend(TEAL, INK, j / 3)); ctx.line([x, x + 60], [d, d], PAPER, 2)
        if j < 2:
            x = 60 * (17 * ctx.p if j % 2 == 0 else 17 - 17 * ctx.p) + 30
            ctx.person(x, 650 + j * 300 + (18.5 - x / 60 if j % 2 == 0 else x / 60 - .5) * 24 - 210 * ctx.p,
                       138, INK if j == 0 else PAPER, abs(sin(ctx.p * 17 * pi)), ctx.p * 17 * pi)
    ctx.birds(55, 375)


def scn_growing_flower(ctx):
    ctx.im[:] = PAPER
    ctx.dot(540, 720, 350, (249, 193, 121))
    ctx.hills(1060); ctx.ground(1230)
    for sgn in (-1, 1):
        ctx.line(540 + sgn * 450 * u * ease(ctx.q / .85), 1225 + u * 240 + np.sin(35 * u) * 12, TEAL, 4)
    f = ease((ctx.q - .38) / 2.85)
    ctx.line(540 + 34 * np.sin(u * 7) * f, 1230 - 730 * u * f, INK, 12)
    for j in range(7):
        b = (j + 1) / 8; g = ease((ctx.q - .65 - .29 * j) / .85)
        ctx.leaf(540 + 34 * sin(b * 7) * f, 1230 - 730 * b * f, (285 - 20 * j) * g,
                 -.54 - (j % 2) * 2.07 + .08 * sin(ctx.t * 2 + j), 62 * g, TEAL if j % 2 else INK)
    if ctx.q > 2.54:
        ctx.flower(540 + 34 * sin(7) * f, 1230 - 730 * f, 157, ease((ctx.q - 2.54) / 1.14))


def scn_choice(ctx):
    for j in range(3):
        x = 207 + 333 * j; h = ease((ctx.q - .32 * j) / 1.15)
        ctx.portal(x, 1060 - 401 * h, 133, 401 * h, TEAL if j != 2 else RED)
        if j == 2:
            ctx.dot(x, 901, 81, PAPER)
            ctx.poly([(x - 133, 1060), (x + 133, 1060), (570, 1920), (-75, 1920)], (117, 47, 37))
    f = ease((ctx.q - 1.1) / 4.08); phase = f * 10 * pi
    x = 650 + 216 * f; y = 1295 - 238 * f; h = 229 - 76 * f
    ctx.poly([(x - 35, y), (x + 35, y), (x - 100 - (1 - f) * 260, y + h * .85),
              (x - 240 - (1 - f) * 260, y + h * .85)], (55, 31, 32))
    ctx.person(x, y - 6 * abs(sin(phase)), h, PAPER, sin(phase), phase)


def scn_veil(ctx, lifting=False):
    ctx.field()
    ctx.head_silhouette()
    ctx.person(475, 844, 129)
    shift = 1510 * ease(ctx.q / 2.66) if lifting else 0
    for j in range(155):
        y = 194 + j * 7.3 - shift + 76 * np.sin(u * 7 + ctx.t + j * .017) + 35 * np.sin(u * 15 - 1.3 * ctx.t)
        ctx.line(1080 * u, y, blend(TEAL, CREAM, .5 + .45 * sin(j * .09 + ctx.t)), 3)


def scn_two_figures(ctx):
    ctx.field()
    f = ease(ctx.q / 2.72); phase = f * 4 * pi
    for sgn in (-1, 1):
        x = 540 + sgn * (280 - 202 * f); colr = TEAL if sgn < 0 else INK
        ctx.person(x, 1070 - 4 * abs(sin(phase)), 364, colr, sgn * sin(phase), phase)
        r = ease((ctx.q - 1.66) / 1.12)
        ctx.line([x - 27 * sgn, x - 48 * sgn, x - (45 + 33 * r) * sgn], [792, 845 - 17 * r, 878 - 72 * r], colr, 20)
    if ctx.q > 2.45:
        ctx.dot(540, 807, 14 * ease((ctx.q - 2.45) / .4), GOLD)
        for j in range(9):
            hh = j * pi / 8; d = 100 * ease((ctx.q - 2.45) / 1.18)
            ctx.dot(540 + d * cos(hh), 805 - d * sin(hh), 6 * (1 - ctx.p), PAPER)


def scn_walk_field(ctx):
    ctx.field(); ctx.birds(48, 416)
    ctx.poly([(0, 1460), (328, 1272), (568, 1174), (943, 1319), (1080, 1333), (1080, 1920), (0, 1920)], INK)
    phase = ctx.q * 5.4
    ctx.person(512 + 100 * ctx.p, 1180 + 21 * abs(.5 - ctx.p), 240 - 48 * ctx.p, INK, sin(phase), phase)
    for b in range(106):
        x = b * 11; y = 1398 + 68 * sin(b * .1); hh = 72 + 46 * sin(b * 1.7)
        ctx.line(x + u ** 2 * 32 * sin(ctx.t * 2 + b * .08), y - u * hh, blend(INK, TEAL, .4 + .3 * sin(b)), 3)


def scn_list_collapse(ctx, labels=("money", "relationships", "expectations", "failures")):
    """Sub-beat per spoken word: money stack -> gap+thread -> bars -> falling cards."""
    cuts = [ctx.scene.start, ctx.scene.start + 1.24, ctx.scene.start + 2.44, ctx.scene.start + 3.84]
    j = int(np.searchsorted(cuts, ctx.t, side="right") - 1)
    j = max(0, min(3, j)); f = ctx.t - cuts[j]; m = ease(f / .95)
    if j == 0:
        for b in range(9):
            y = 1050 - b * 64 - 70 * m
            ctx.poly([(132, y), (719, y - 150), (948, y - 15), (358, y + 135)], TEAL)
            ctx.line([132, 719, 948, 358, 132], [y, y - 150, y - 15, y + 135, y], PAPER, 5)
        ctx.dot(540, y - 8, 87, GOLD); ctx.ring(540, y - 8, 64, INK, 3); ctx.person(540, y, 240, PAPER)
    elif j == 1:
        for s in (-1, 1):
            x = 540 + s * (55 + 175 * m); ctx.box(x if s > 0 else x - 600, 942, 600, 230, TEAL)
            ctx.person(x + 65 * s, 942, 350, PAPER)
        ctx.line(540 + (u - .5) * (220 + 350 * m), 694 + (1 - m) * 200 * np.sin(pi * u), RED, 5)
    elif j == 2:
        for b in range(6):
            hh = ease(f * 2 - b * .18); x = 90 + b * 138
            ctx.poly([(x, 1170), (x + 62, 1170), (x + 62 + 475 * sin(hh), 1170 - 475 * cos(hh)),
                      (x + 475 * sin(hh), 1170 - 475 * cos(hh))], RED if b == 0 else blend(TEAL, PAPER, b / 7))
        ctx.person(90, 1170, 196, PAPER)
    else:
        fall = ease((f - 1.38) / 1.26)
        for b in range(11):
            hh = ease((f - .075 * b) / .44)
            tilt = (b % 3 - 1) * .05 + fall * (sin(7 * b) * 2.8)
            x = 540 + sin(b * 9) * 20 + fall * ((b % 2) * 2 - 1) * (162 + 33 * (b % 6))
            y = 895 - b * 62 - 380 * (1 - hh) + fall * (1130 - 34 * (b % 4) - (895 - b * 62))
            rect = c.boxPoints(((float(x), float(y)), (288 - b * 8, 57), tilt * 57.3))
            ctx.poly(rect, RED if b % 4 == 0 else blend(TEAL, PAPER, (b % 5) / 5))
        ctx.person(540, 1217, 290 - 52 * fall, PAPER)
        ctx.line([105, 975], [1221, 1221], GOLD, 2)
    if ctx.t < ctx.scene.start + 4.91:
        ctx.label(labels[j], 1394, 88, CREAM, "display", alpha=ease(f / .19))


def scn_book(ctx):
    """Cylindrical-mesh open book with page turns (port of V2 scene 14, minus the recursive wipe)."""
    q = ctx.q
    ctx.im[:] = INK
    op = ease(q / .94); zoom = ease((q - 2.36) / 2.68)
    scale = .82 + .14 * op + .57 * zoom
    cx = 540 - (1 - op) * 174 - zoom * 306; cy = 843 + 52 * zoom
    pitch = .53 - .19 * zoom; yaw = .092 * (1 - zoom)

    def project(x, y, z):
        X = x * cos(yaw) - y * sin(yaw); Yv = x * sin(yaw) + y * cos(yaw)
        k = scale * 2240 / (2240 - Yv * sin(pitch) - z * cos(pitch))
        return cx + X * k, cy + (Yv * cos(pitch) - z * sin(pitch)) * k

    def page(side, theta=0, hard=False, depth=0):
        bend = 0 if hard else .57 * sin(theta)
        def pt(r, b):
            L = 458 if hard else 432
            if bend > .0001:
                x = L * (sin(theta + bend) - sin(theta + bend - 2 * bend * r)) / (2 * bend)
                z = L * (cos(theta + bend - 2 * bend * r) - cos(theta + bend)) / (2 * bend)
            else:
                x = L * r * cos(theta); z = L * r * sin(theta)
            if not hard:
                z += 45 * sin(pi * r) * (1 - .65 * sin(theta))
            return project(side * x * (ease((op - .47) / .48) if side < 0 else 1),
                           b * (343 if hard else 319), z + depth)
        return pt

    def paint(pt, col, shadow=0):
        for b in range(72):
            l, r = b / 72, (b + 1) / 72
            shade = .69 + .31 * min(1, l * 5) - .11 * l - .18 * shadow * math.sin(pi * l)
            ctx.poly([pt(l, -1), pt(r, -1), pt(r, 1), pt(l, 1)], blend(BROWN, col, shade))

    def printlines(pt):
        for k in range(22):
            y = -.79 + k * .073
            if k in (6, 14):
                continue
            xx, yy = zip(*[pt(r, y) for r in np.linspace(.15, .67 if k in (5, 13, 21) else .86, 19)])
            ctx.line(xx, yy, (136, 99, 69), 2)

    c.ellipse(ctx.im, (int(cx), 1180), (462, 103), 0, 0, 360, INK_NIGHT, -1)
    for side in (1, -1):
        if side < 0 and op < .47:
            continue
        cover = page(side, 0, True, -68)
        ctx.poly([cover(0, -1), cover(1, -1), cover(1, 1), cover(0, 1)], RED)
        for d in range(-53, 0, 4):
            face = page(side, 0, False, d)
            ctx.poly([face(0, -1), face(1, -1), face(1, 1), face(0, 1)], blend(BROWN, CREAM, .54 + .28 * sin(d)))
        pt = page(side); paint(pt, CREAM)
        if side < 0 or q < 1.55:
            printlines(pt)
        else:
            x, y = pt(.52, 0); r = 138 * scale
            ctx.dot(x, y, r, TEAL); ctx.dot(x, y - r * .25, r * .61, RED)
            phase = 4 * pi * zoom
            ctx.person(x - zoom * 32, y + .84 * r, (.84 + .26 * zoom) * r, INK, sin(phase), phase)
            for n in range(3):
                ctx.line([x - r * .65, x + r * .65], [y + 1.22 * r + 12 * n] * 2, BROWN, 2)
    if op > .92:
        ctx.poly([project(x, y, z) for x, y, z in [(-52, -319, 19), (-26, -319, 19), (-26, 433, -58),
                                                  (-39, 405, -58), (-52, 433, -58)]], RED)
    for k, (start, dur) in enumerate([(0, .94), (.94, .61), (1.55, .9), (4.93, .84)]):
        if not start <= q < start + dur:
            continue
        f = ease((q - start) / dur); th = f * pi * (.43 if k == 3 else 1)
        pt = page(1, th, k == 0, 8)
        if k == 0:
            paint(pt, (163, 42, 28))
            for r in (.06, .94):
                xx, yy = zip(pt(r, -.91), pt(r, .91)); ctx.line(xx, yy, GOLD, 3)
            for b in (-.91, .91):
                xx, yy = zip(pt(.06, b), pt(.94, b)); ctx.line(xx, yy, GOLD, 3)
            ctx.poly([pt(.5 + .21 * cos(hh), .28 * sin(hh)) for hh in a], GOLD)
        else:
            paint(pt, CREAM, sin(th)); printlines(pt)
    for y in range(1200, 1570, 10):
        m = ease((y - 1200) / 189)
        ctx.im[y:y + 10] = c.addWeighted(ctx.im[y:y + 10], 1 - m, np.full_like(ctx.im[y:y + 10], INK), m, 0)
    ctx.im[1570:] = INK
    if q > 5.04:  # page-edge fade out (original wiped into the next scene recursively)
        ctx.im[:1530] = (ctx.im[:1530].astype(np.float32) * (1 - ease((q - 5.04) / .66) * .6)
                         + np.array(INK, np.float32) * ease((q - 5.04) / .66) * .6).astype(np.uint8)


def scn_closing_book(ctx):
    """Outro: opening art shrinks into a book frame on ink (V2 scene 19)."""
    opening_art(ctx, tt=-ctx.q)
    art = ctx.im.copy(); ctx.im[:] = INK
    r = ease(ctx.q / 1.48); w = int(W - 748 * r); h = int(H - 1450 * r)
    cx = int(540 + 209 * r); cy = int(960 - 110 * r)
    ctx.box(540 - 459 * r, cy - h / 2 - 64, 918 * r, h + 148, RED)
    ctx.box(540 - 442 * r, cy - h / 2 - 44, 884 * r, h + 102, PAPER)
    ctx.box(536, cy - h / 2 - 44, 9, h + 102, BROWN)
    for b in range(15):
        ctx.box(155, cy - h / 2 + 34 + b * 28, 316 if b % 5 else 245, 3, BROWN)
    ctx.box(502, cy - h / 2, 14, h + 144, RED)
    ctx.im[cy - h // 2:cy - h // 2 + h, cx - w // 2:cx - w // 2 + w] = c.resize(art, (w, h), interpolation=3)


def scn_time_beat(ctx):
    ctx.im[:] = 5
    ctx.dot(540, 740, 20 - 15 * ctx.p, GOLD)


# --- demo config (If I Live opening, 6 scenes) ----------------------------------
def demo_config():
    caps = [(0.0, 1.08, "Isn't it amazing"), (1.08, 3.31, "how life can feel like"),
            (3.31, 4.71, "a beautiful mess?"), (5.01, 6.52, "After giving a deep thought"),
            (8.45, 9.55, "I've already lived"), (9.55, 12.43, "24 years of my life."),
            (12.69, 14.61, "If my lifespan is around"), (14.61, 16.95, "60 or 65 years,")]
    scenes = [
        Scene(0, 5.01, scn_opening),
        Scene(5.01, 12.69, scn_counter_tiles, word="years", word_at=10.6, word_y=1510, word_size=77, band=False),
        Scene(12.69, 18.32, scn_gauge, word="years", word_at=16.5, word_y=1510, word_size=77, band=False),
        Scene(18.32, 24.94, functools.partial(scn_day_grid, text="8,700", text_from=4.2),
              word="days", word_at=22.8, word_y=1510, word_size=77, band=False),
        Scene(24.94, 33.48, functools.partial(scn_day_grid, offset=8700, span=15000, dur=6.4, col=TEAL_L,
                                             text="13,000\u201315,000", text_from=5.6),
              word="days", word_at=31.0, word_y=1510, word_size=77, band=False),
        Scene(33.48, 35.02, scn_time_beat, word="time", word_at=33.9),
    ]
    return Config(scenes, caps, warm_windows=[(35.0, 39.0), (85.0, 99.0)])


def load_config():
    """User project wins: a scenes.py beside this file defining CONFIG."""
    p = Path(__file__).with_name("scenes.py")
    if p.exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location("paper_thread_scenes", p)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        return mod.CONFIG
    return demo_config()


# --- proof + render -----------------------------------------------------------------
def proof(cfg, out="proof.jpg"):
    rows = []
    for k in range(0, len(cfg.scenes), 5):
        row = []
        for s in cfg.scenes[k:k + 5]:
            t = s.start + .73 * (s.end - s.start)
            row.append(c.resize(frame(t, cfg), (162, 288), interpolation=3))
        while len(row) < 5:
            row.append(np.zeros((288, 162, 3), np.uint8))
        rows.append(np.hstack(row))
    Image.fromarray(np.vstack(rows)).save(out, quality=93)
    print(f"proof -> {out}  ({len(cfg.scenes)} scenes)")


def find_ffmpeg():
    for cand in (os.environ.get("FFMPEG"), shutil.which("ffmpeg"),
                 r"C:\ffmpeg\bin\ffmpeg.exe"):
        if cand and Path(cand).exists():
            return cand
    raise SystemExit("ffmpeg not found: install ffmpeg or set the FFMPEG env var")


_G = {}


def _init(cfg):
    global _G
    _G = cfg


def _chunk(n):
    start, end = n
    return b"".join(c.imencode(".jpg", c.cvtColor(frame(j / FPS, _G), c.COLOR_RGB2BGR),
                               [1, 94])[1].tobytes() for j in range(start, end))


def render(cfg, src, out="out.mp4", seconds=None):
    import multiprocessing as mp
    total = int(round((seconds or cfg.duration) * FPS))
    ff = find_ffmpeg()
    cmd = [ff, "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-vcodec", "mjpeg", "-i", "-"]
    if src:
        cmd += ["-i", str(src), "-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    cmd += ["-c:v", "libx264", "-threads", "5", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    spans = [(k, min(k + 6, total)) for k in range(0, total, 6)]
    with mp.Pool(4, initializer=_init, initargs=(cfg,)) as pool:
        for j, data in enumerate(pool.imap(_chunk, spans)):
            proc.stdin.write(data)
            if j % 100 == 0:
                print(f"frame {j * 6}/{total}", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc:
        raise SystemExit(f"ffmpeg failed rc={rc}")
    print(f"render -> {out} ({total} frames)")


if __name__ == "__main__":
    cfg = load_config()
    args = sys.argv[1:]
    if args and args[0] == "render":
        src = args[1] if len(args) > 1 else None
        out = "out.mp4"; seconds = None
        i = 2
        while i < len(args):
            if args[i] == "-o":
                out = args[i + 1]; i += 2
            elif args[i] == "--no-captions":
                cfg.show_captions = False; i += 1
            elif args[i] == "--seconds":
                seconds = float(args[i + 1]); i += 2
            else:
                i += 1
        render(cfg, src, out, seconds)
    else:
        proof(cfg)
