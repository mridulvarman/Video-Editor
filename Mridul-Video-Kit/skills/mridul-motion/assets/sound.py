import argparse, csv, subprocess as sp, sys
from pathlib import Path

import numpy as np

SR = 48000
from settings import FPS
SPF=SR//FPS  # samples per video frame


from settings import FF
def read_audio(path):
    """Any media file -> float32 stereo @48k (tracks.py port)."""
    raw = sp.check_output([FF, "-v", "error", "-i", str(path), "-map", "0:a",
                           "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def marks(start, duration, count, offset=0.0):
    """Frame numbers where smoothstep u^2(3-2u) crosses k/count — cues ride the picture ease."""
    fr = np.arange(int(start * FPS), int((start + duration) * FPS) + 3)
    u = np.clip((fr / FPS - start) / duration, 0, 1)
    return fr[np.searchsorted(count * u * u * (3 - 2 * u), np.arange(count) + offset)]


class CueBus:
    def __init__(self, seconds, seed=11):
        self.n = round(seconds * SR)
        self.bus = np.zeros(self.n)
        self.rng = np.random.default_rng(seed)
        self.events = []

    def _play(self, name, frame, x, gain, center=False):
        k = int(round(frame)); idx = k * SPF - (len(x) // 2 if center else 0)
        x = x * gain / max(abs(x).max(), 1e-9)
        a, b = max(idx, 0), min(idx + len(x), self.n)
        if b > a:
            self.bus[a:b] += x[a - idx:b - idx]
        self.events.append((k, round(k / FPS, 4), name))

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
    total = max(n,int(102 * SR))
    t = np.arange(total) / SR
    pad = np.zeros(total)
    for j, freqs in enumerate([(110, 164.81, 220, 261.63), (87.31, 130.81, 174.61, 220),
                               (130.81, 196, 261.63, 329.63), (98, 146.83, 196, 246.94)]):
        a = max(0,j*total//4-3*SR); b = min(a+total//4+6*SR,total)
        env = np.ones(b - a)
        fade = .5 - .5 * np.cos(np.linspace(0, np.pi, SR * 4))
        env[:len(fade)] = fade; env[-len(fade):] = fade[::-1]
        for f in freqs:
            for h, g in [(1, 1), (2, .35), (3.01, .12)]:
                pad[a:b] += env * g * np.sin(2 * np.pi * f * h * t[a:b] + rng.uniform(0, .6))
    pad = np.convolve(pad, np.ones(48) / 48, "same")[:n]
    peak = np.max(np.abs(pad)) or 1.0
    return (pad * .16 / peak)[:, None]


