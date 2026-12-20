#!/usr/bin/env python3
"""Make sounds/jackin.wav: a tiny "jacking in" glitch blip for new terminal tabs.

Three quick rising chirps with a bit of digital crunch, ~0.3 s, kept quiet.
Stdlib only:  python3 make_jackin.py
"""
import math
import os
import random
import struct
import wave

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jackin.wav")
random.seed(2077)


def chirp(f0, f1, dur, vol):
    n = int(RATE * dur)
    out, phase = [], 0.0
    for i in range(n):
        t = i / n
        f = f0 + (f1 - f0) * t
        phase += 2 * math.pi * f / RATE
        s = math.sin(phase) + 0.3 * math.sin(2 * phase)  # a little edge
        env = min(1.0, i / (RATE * 0.004)) * (1 - t) ** 1.5  # fast attack, quick fade
        out.append(s * env * vol)
    return out


def crush(samples, steps=24, hold=3):
    """Bit-crush + sample-hold for a digital, glitchy texture."""
    out, last = [], 0.0
    for i, s in enumerate(samples):
        if i % hold == 0:
            last = round(s * steps) / steps
        out.append(last)
    return out


def silence(dur):
    return [0.0] * int(RATE * dur)


sound = []
sound += crush(chirp(600, 1400, 0.045, 0.5))
sound += silence(0.02)
sound += crush(chirp(900, 2100, 0.045, 0.45))
sound += silence(0.015)
# short noise "static" tick, then the final settle tone
sound += [random.uniform(-1, 1) * 0.18 * (1 - i / 900) for i in range(900)]
sound += crush(chirp(1800, 1500, 0.12, 0.4), steps=32, hold=2)

with wave.open(OUT, "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s)) * 32767 * 0.6)) for s in sound))
print("wrote", OUT, "%.2fs" % (len(sound) / RATE))
