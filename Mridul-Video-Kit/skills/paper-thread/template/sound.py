"""
PAPER THREAD sound — frame-locked synthesized cues (port of IfILive_V2/sync.py).

Start from a CLEAN voice stem (voice-only wav/mp4 track). Adds:
  * a slow sine-chord pad (-16 dB-ish, 4s crossfades),
  * taps/hits/paper noise placed in FRAMES (1600 samples @48k per video frame),
    pitches climbing through counts — via marks(), which follows the picture's
    smoothstep count curve instead of a metronome.

Usage:
  python sound.py voice.wav --video silent_or_voiced.mp4 -o synced.mp4 [--cues ifilive]
Writes sound-cues.csv (frame,seconds,action) next to the output and asserts peak < 0.97.

Adapt CUES in add_ifilive_cues() to your PLAN: every number-count, page turn, footfall
run and collapse in the build gets one start/duration/count triple taken from the SRT.
"""
import argparse, csv, subprocess as sp, sys
from pathlib import Path

import numpy as np

SR = 48000
SPF = SR // 30  # samples per video frame


def find_ffmpeg():
    import os, shutil
    for cand in (os.environ.get("FFMPEG"), shutil.which("ffmpeg"),
                 r"C:\ffmpeg\bin\ffmpeg.exe"):
        if cand and Path(cand).exists():
            return cand
    raise SystemExit("ffmpeg not found: install ffmpeg or set the FFMPEG env var")


_FF = None


def ffmpeg():
    """Resolved on first use, so importing the cue map never requires ffmpeg."""
    global _FF
    if _FF is None:
        _FF = find_ffmpeg()
    return _FF


def read_audio(path):
    """Any media file -> float32 stereo @48k (tracks.py port)."""
    raw = sp.check_output([ffmpeg(), "-v", "error", "-i", str(path), "-map", "0:a",
                           "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def marks(start, duration, count, offset=0.0):
    """Frame numbers where smoothstep u^2(3-2u) crosses k/count — cues ride the picture ease."""
    fr = np.arange(int(start * 30), int((start + duration) * 30) + 3)
    u = np.clip((fr / 30 - start) / duration, 0, 1)
    return fr[np.searchsorted(count * u * u * (3 - 2 * u), np.arange(count) + offset)]


class CueBus:
    def __init__(self, seconds, seed=11):
        self.n = int(seconds * SR)
        self.bus = np.zeros(self.n)
        self.rng = np.random.default_rng(seed)
        self.events = []

    def _play(self, name, frame, x, gain, center=False):
        k = int(round(frame)); idx = k * SPF - (len(x) // 2 if center else 0)
        x = x * gain / max(abs(x).max(), 1e-9)
        a, b = max(idx, 0), min(idx + len(x), self.n)
        if b > a:
            self.bus[a:b] += x[a - idx:b - idx]
        self.events.append((k, round(k / 30, 4), name))

    def tap(self, frame, pitch, gain, name="tile"):
        x = np.arange(5760) / SR
        y = (np.sin(x * pitch * 6.283) + .4 * np.sin(x * pitch * 10.73)) * np.exp(-x * 125) \
            + .21 * self.rng.normal(size=len(x)) * np.exp(-x * 390)
        self._play(name, frame, y, gain)

    def noise(self, frame, dur, gain, name, width, center=True):
        x = np.arange(int(SR * dur)) / SR
        y = self.rng.normal(size=len(x))
        y = np.convolve(y, np.ones(width) / width, "same") - np.convolve(y, np.ones(width * 4) / (width * 4), "same")
        env = np.sin(np.pi * x / dur) ** 2 if center else np.exp(-x * 6 / dur)
        if name == "paper":
            env *= 1 + .24 * np.sin(137 * x) + .13 * np.cos(76 * x)
        self._play(name, frame, y * env, gain, center)

    def hit(self, frame, gain, name="hit"):
        x = np.arange(int(SR * .44)) / SR
        self._play(name, frame, np.sin(2 * np.pi * (82 * x + 2.8 * (1 - np.exp(-50 * x)))) * np.exp(-x * 14), gain)


def pad_chords(n, seed=11):
    """Four slow chord loops (31.5s each, starts every 25.5s, 4s crossfade), quiet under voice."""
    rng = np.random.default_rng(seed)
    total = int(102 * SR)
    t = np.arange(total) / SR
    pad = np.zeros(total)
    for j, freqs in enumerate([(110, 164.81, 220, 261.63), (87.31, 130.81, 174.61, 220),
                               (130.81, 196, 261.63, 329.63), (98, 146.83, 196, 246.94)]):
        a = int(max(0, j * 25.5 - 3) * SR); b = min(a + int(31.5 * SR), total)
        env = np.ones(b - a)
        fade = .5 - .5 * np.cos(np.linspace(0, np.pi, SR * 4))
        env[:len(fade)] = fade; env[-len(fade):] = fade[::-1]
        for f in freqs:
            for h, g in [(1, 1), (2, .35), (3.01, .12)]:
                pad[a:b] += env * g * np.sin(2 * np.pi * f * h * t[a:b] + rng.uniform(0, .6))
    pad = np.convolve(pad, np.ones(48) / 48, "same")[:n]
    peak = np.max(np.abs(pad)) or 1.0
    return (pad * .16 / peak)[:, None]


def add_ifilive_cues(bus: CueBus):
    """The shipped film's cue map (sync.py). Replace timings with your PLAN's."""
    for j, f in enumerate(marks(5.01, 4.65, 24, .25)):          # year tiles
        bus.tap(f, 780 + j * 21, .061 if j < 23 else .095)
    for j, f in enumerate(marks(15.29, .47, 5, .5)):            # gauge dial
        bus.tap(f, 950 + 110 * j, .046, "dial")
    for a, d, count in [(18.32, 3.15, 29), (24.94, 6.4, 50)]:   # day counters
        for j, f in enumerate(marks(a, d, count, 1)):
            bus.tap(f, 1280 + 540 * j / count, .039 if j < count - 1 else .076, "calendar")
        bus.hit((a + d) * 30, .082, "count settles")
    for f in marks(72.25, 4.08, 10, 1):                         # choice walk
        bus.noise(f, .16, .051, "footfall", 43, center=False)
    for start, dur in [(80.51, .94), (81.45, .61), (82.06, .9), (85.44, .78)]:  # book pages
        bus.noise((start + dur / 2) * 30, dur * .89, .085, "paper", 9)
        if start < 85:
            bus.tap((start + dur) * 30, 364, .048, "page lands")
    bus.noise(87.55 * 30, 2.56, .058, "veil", 86)
    bus.noise(37 * 30, 1.45, .032, "bloom", 36)
    for j in range(11):                                         # list stack
        bus.tap((61.6 + .075 * j + .44) * 30, 585 - 16 * j, .043, "stack")
    bus.hit(64.24 * 30, .118, "collapse")
    for j in range(5):
        bus.noise((64.07 + .065 * j) * 30, .14, .042, "debris", 19, center=False)
    bus.noise(100.82 * 30, 1.24, .043, "pull back", 42)
    return bus


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voice", help="clean voice stem (wav, or mp4 with voice track)")
    ap.add_argument("--video", required=True, help="rendered video to mux onto")
    ap.add_argument("-o", default="synced.mp4")
    ap.add_argument("--cues", choices=["ifilive", "none"], default="none")
    ap.add_argument("--no-pad", action="store_true")
    args = ap.parse_args()

    vo = read_audio(args.voice)
    n = len(vo)
    bus = CueBus(n / SR)
    if args.cues == "ifilive":
        add_ifilive_cues(bus)
    mix = vo + bus.bus[:, None]
    if not args.no_pad:
        mix = mix + pad_chords(n)
    peak = float(np.max(np.abs(mix)))
    print(f"peak {peak:.3f}  cues {len(bus.events)}")
    assert peak < .97, "peak too hot — lower cue/pad gains"
    cues_path = Path(args.o).with_name("sound-cues.csv")
    with open(cues_path, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["frame", "seconds", "action"]); w.writerows(sorted(bus.events))
    frames = int(np.ceil(n / SPF))
    pcm = np.pad(mix, ((0, frames * SPF - n), (0, 0))).astype("f").tobytes()
    sp.run([ffmpeg(), "-v", "error", "-y", "-i", str(args.video), "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
            "-movflags", "+faststart", str(args.o)], input=pcm, check=True)
    print(f"synced -> {args.o}  cues -> {cues_path}")
    print("loudness check: ffmpeg -i %s -af loudnorm=print_format=json -f null -  (target ~-15.6 LUFS, TP<=-1.4)" % args.o)


if __name__ == "__main__":
    main()
