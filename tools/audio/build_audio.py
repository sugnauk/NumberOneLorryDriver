"""Procedural, original audio for Number One Lorry Driver.

    python3 tools/audio/build_audio.py

Writes assets/audio/*.wav (mono, 16-bit). Godot imports them with QOA
compression. Everything is synthesised from oscillators and noise, so the
sound set is fully original and reproducible (fixed random seed).
"""
import os
import wave

import numpy as np

SR = 22050
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "audio")
rng = np.random.default_rng(1234)


def t(dur):
    return np.arange(int(SR * dur)) / SR


def env(n, a=0.005, d=0.1, curve=4.0):
    x = np.arange(n) / SR
    e = np.minimum(1.0, x / max(a, 1e-4)) * np.exp(-np.maximum(0, x - a) * curve / max(d, 1e-4))
    return e


def adsr(n, a, d, s, r):
    out = np.zeros(n)
    ai, di, ri = int(a * SR), int(d * SR), int(r * SR)
    si = max(0, n - ai - di - ri)
    out[:ai] = np.linspace(0, 1, ai, endpoint=False)
    out[ai:ai + di] = np.linspace(1, s, di, endpoint=False)
    out[ai + di:ai + di + si] = s
    out[ai + di + si:] = np.linspace(s, 0, n - (ai + di + si))
    return out


def noise(n):
    return rng.uniform(-1, 1, n)


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def sine(f, dur, phase=0.0):
    return np.sin(2 * np.pi * f * t(dur) + phase)


def sweep(f0, f1, dur):
    tt = t(dur)
    f = f0 * (f1 / f0) ** (tt / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def pad(x, dur):
    n = int(SR * dur)
    return np.concatenate([x, np.zeros(max(0, n - len(x)))])[:n]


def write(name, x, peak=0.85):
    os.makedirs(OUT, exist_ok=True)
    m = np.max(np.abs(x)) or 1.0
    y = np.int16(np.clip(x / m * peak, -1, 1) * 32767)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(y.tobytes())
    print("wrote", name, len(x) / SR, "s")


def thunk(freq=110, dur=0.22, bright=1800):
    n = int(SR * dur)
    body = sine(freq, dur) * env(n, 0.002, 0.08, 3) + 0.5 * sine(freq * 2.3, dur) * env(n, 0.001, 0.04, 4)
    click = lowpass(noise(n), bright) * env(n, 0.001, 0.02, 5)
    return body + click * 1.5


def metal(freq=520, dur=0.4):
    n = int(SR * dur)
    parts = [sine(freq * r, dur) * env(n, 0.001, 0.25 / (i + 1), 3) / (i + 1) for i, r in enumerate([1, 2.76, 5.4, 8.9])]
    return mix(*parts) + 0.3 * highpass(noise(n), 3000) * env(n, 0.001, 0.01, 5)


def tick(freq=3200, dur=0.05, level=1.0):
    n = int(SR * dur)
    return level * (highpass(noise(n), freq) * env(n, 0.0005, 0.008, 5) + 0.4 * sine(freq * 0.6, dur) * env(n, 0.0005, 0.01, 5))


def bell(freq, dur, bright=1.0):
    n = int(SR * dur)
    ratios = [1, 2.0, 3.0, 4.2, 5.4]
    amps = [1, 0.5 * bright, 0.25 * bright, 0.12 * bright, 0.06 * bright]
    return mix(*[a * sine(freq * r, dur) * env(n, 0.002, dur * 0.5 / (1 + i * 0.6), 3) for i, (r, a) in enumerate(zip(ratios, amps))])


def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def epiano(freq, dur):
    n = int(SR * dur)
    mod = sine(freq * 7.0, dur) * 0.9 * env(n, 0.001, 0.3, 3)
    x = np.sin(2 * np.pi * freq * t(dur) + mod) * adsr(n, 0.004, 0.4, 0.35, min(0.3, dur * 0.4))
    x += 0.25 * sine(freq * 2, dur) * env(n, 0.002, 0.2, 3)
    return x


def build_sfx():
    write("place_wood", mix(thunk(95, 0.25, 2200), 0.4 * tick(1800, 0.06)))
    write("place_metal", mix(thunk(140, 0.2), 0.35 * metal(640, 0.35)))
    write("pickup", mix(sweep(300, 520, 0.09) * env(int(SR * 0.09), 0.003, 0.05, 2), 0.3 * tick(2500, 0.05)))
    write("rotate", mix(tick(2400, 0.04), pad(np.zeros(int(SR * 0.045)), 0.045), np.concatenate([np.zeros(int(SR * 0.045)), tick(2900, 0.04)])))
    write("step", mix(tick(3800, 0.05, 0.9), np.concatenate([np.zeros(int(SR * 0.07)), tick(3000, 0.05, 0.6)])))
    write("bump", mix(thunk(70, 0.3, 900), 0.5 * sweep(240, 120, 0.25) * env(int(SR * 0.25), 0.005, 0.15, 3)))
    write("turn", mix(*[np.concatenate([np.zeros(int(SR * 0.025 * i)), tick(2600 + 200 * i, 0.03, 0.7)]) for i in range(3)]))
    write("stamp", mix(thunk(80, 0.3, 1200), np.concatenate([np.zeros(int(SR * 0.06)), 0.5 * bell(1320, 0.6)])))
    n = int(SR * 0.35)
    write("scan", sweep(900, 2400, 0.35) * adsr(n, 0.01, 0.05, 0.6, 0.15) * 0.6 + 0.2 * sine(60, 0.35) * adsr(n, 0.01, 0.1, 0.5, 0.1))
    write("parcel_ok", mix(bell(1046, 0.5), np.concatenate([np.zeros(int(SR * 0.09)), bell(1568, 0.6)])))
    n = int(SR * 0.7)
    shards = mix(*[np.concatenate([np.zeros(int(SR * rng.uniform(0, 0.12))), 0.4 * metal(rng.uniform(1800, 4200), 0.3)]) for _ in range(7)])
    write("crystal", mix(highpass(noise(n), 2500) * env(n, 0.001, 0.15, 3), shards))
    write("arrow", mix(lowpass(noise(int(SR * 0.18)), 1600) * adsr(int(SR * 0.18), 0.05, 0.05, 0.5, 0.08), 0.6 * tick(2000, 0.05)))
    write("toggle", mix(thunk(180, 0.15), np.concatenate([np.zeros(int(SR * 0.05)), 0.4 * metal(880, 0.2)])))
    write("clock", mix(*[np.concatenate([np.zeros(int(SR * 0.16 * i)), tick(4200 if i % 2 == 0 else 3300, 0.05)]) for i in range(4)]))
    n = int(SR * 0.45)
    write("gate", mix(lowpass(noise(n), 500) * adsr(n, 0.03, 0.1, 0.7, 0.15), 0.5 * metal(300, 0.45)))
    n = int(SR * 0.5)
    write("belt", lowpass(noise(n), 300) * adsr(n, 0.05, 0.1, 0.8, 0.15) + 0.2 * sine(55, 0.5) * adsr(n, 0.05, 0.1, 0.8, 0.15))
    write("spin", mix(sweep(200, 420, 0.3) * adsr(int(SR * 0.3), 0.02, 0.05, 0.6, 0.1) * 0.5, 0.3 * tick(2000, 0.05)))
    write("exit", mix(bell(784, 0.6, 0.6), np.concatenate([np.zeros(int(SR * 0.12)), bell(1046, 0.8, 0.6)])))
    # win jingle: cheerful brass-ish arpeggio
    seq = [72, 76, 79, 84]
    parts = []
    for i, m in enumerate(seq):
        dur = 0.5 if i == len(seq) - 1 else 0.16
        n = int(SR * dur)
        tone = sum(np.sign(sine(note(m) * k, dur)) * (0.3 / k) for k in (1, 2, 3))
        tone = lowpass(tone, 2600) * adsr(n, 0.01, 0.08, 0.6, 0.08)
        parts.append(np.concatenate([np.zeros(int(SR * 0.13 * i)), tone]))
    write("win", mix(*parts, np.concatenate([np.zeros(int(SR * 0.39)), 0.5 * bell(note(96), 0.8)])))
    # fail: two descending "wah" notes
    parts = []
    for i, m in enumerate([60, 56]):
        dur = 0.32 if i == 0 else 0.55
        n = int(SR * dur)
        base = note(m) * (1 - 0.04 * t(dur) / dur)
        saw = 2 * ((np.cumsum(base) / SR) % 1) - 1
        parts.append(np.concatenate([np.zeros(int(SR * 0.3 * i)), lowpass(saw, 900) * adsr(n, 0.02, 0.1, 0.7, 0.15)]))
    write("fail", mix(*parts))
    write("ui_click", tick(3000, 0.04))
    write("ui_hover", 0.4 * tick(5000, 0.03))
    n = int(SR * 0.6)
    write("windup", mix(*[np.concatenate([np.zeros(int(SR * 0.05 * i)), tick(2200 + 120 * i, 0.04, 0.5 + 0.05 * i)]) for i in range(9)]))


def build_music():
    """Gentle 'depot radio' loop: electric piano chords, walking bass, brushes."""
    bpm = 84
    beat = 60.0 / bpm
    bars = 16
    dur = bars * 4 * beat
    out = np.zeros(int(SR * dur) + SR)
    # ii-V-I-vi in F, with a bridge
    prog = [[62, 65, 69, 72], [60, 64, 67, 70], [65, 69, 72, 76], [62, 65, 69, 74],
            [58, 62, 65, 69], [60, 64, 67, 70], [57, 60, 64, 67], [62, 65, 69, 72]] * 2
    bass_roots = [50, 48, 41, 50, 46, 48, 45, 50] * 2

    def put(x, start):
        i = int(start * SR)
        out[i:i + len(x)] += x[:len(out) - i]

    for b, chord in enumerate(prog):
        t0 = b * 4 * beat
        for k, m in enumerate(chord):
            put(0.16 * epiano(note(m), beat * 1.7), t0 + 0.012 * k)
            put(0.11 * epiano(note(m), beat * 1.2), t0 + 2.5 * beat + 0.01 * k)
        root = bass_roots[b]
        for q, off in enumerate([0, 7, 12, 10]):
            n = int(SR * beat * 0.9)
            f = note(root - 12 + off)
            tone = (sine(f, beat * 0.9) + 0.3 * sine(f * 2, beat * 0.9)) * adsr(n, 0.01, 0.15, 0.5, 0.1)
            put(0.22 * tone, t0 + q * beat)
        for q in range(8):
            n = int(SR * 0.12)
            brush = highpass(noise(n), 4000 if q % 2 == 0 else 6000) * env(n, 0.002, 0.06, 3)
            put((0.05 if q % 2 else 0.08) * brush, t0 + q * beat / 2 + (0.03 if q % 2 else 0))
        # a soft melody bell every other bar
        if b % 2 == 1:
            for q, m in enumerate([chord[-1] + 12, chord[-2] + 12, chord[1] + 12]):
                put(0.05 * bell(note(m), 1.0, 0.4), t0 + q * beat * 0.75 + beat)
    loop = out[:int(SR * dur)]
    # crossfade the tail into the head for a seamless loop
    tail = out[int(SR * dur):int(SR * dur) + SR // 2]
    loop[:len(tail)] += tail
    write("music_depot", lowpass(loop, 6000), peak=0.6)


def build_ambience():
    dur = 20.0
    n = int(SR * dur)
    hum = lowpass(noise(n), 160) * 0.6 + 0.08 * sine(50, dur) + 0.04 * sine(100, dur)
    out = hum
    for _ in range(5):
        st = rng.uniform(0.5, dur - 2.0)
        beep = np.concatenate([np.zeros(int(SR * st)), 0.05 * pad(sine(1000, 0.25) * adsr(int(SR * 0.25), 0.01, 0.02, 0.8, 0.05), 0.5),
                               0.05 * pad(sine(1000, 0.25) * adsr(int(SR * 0.25), 0.01, 0.02, 0.8, 0.05), 0.25)])
        out = mix(out, beep)
    for _ in range(4):
        st = rng.uniform(0.5, dur - 1.5)
        clank = np.concatenate([np.zeros(int(SR * st)), 0.08 * lowpass(metal(rng.uniform(200, 500), 0.6), 2000)])
        out = mix(out, clank)
    out = out[:n]
    fade = int(SR * 0.5)
    out[:fade] = out[:fade] * np.linspace(0, 1, fade) + out[-fade:] * np.linspace(1, 0, fade)
    write("ambience_depot", out[:n - fade], peak=0.5)


if __name__ == "__main__":
    build_sfx()
    build_music()
    build_ambience()
