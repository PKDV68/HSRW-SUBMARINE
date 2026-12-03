"""Generate a soft ambient music bed (stereo WAV) of a given length, entirely in numpy.
usage: python music.py OUT.wav SECONDS [TRANSPOSE] [SEED]"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def pad_voice(freq, n, rng):
    t = np.arange(n) / SR
    out = np.zeros_like(t)
    for det in (-4, 0, 4):                       # cents, light chorus
        f = freq * 2 ** (det / 1200)
        ph = rng.uniform(0, 2 * np.pi)
        lfo = 1 + 0.002 * np.sin(2 * np.pi * rng.uniform(0.1, 0.25) * t)
        out += np.sin(2 * np.pi * f * lfo * t + ph) + 0.28 * np.sin(4 * np.pi * f * t + ph) + 0.1 * np.sin(6 * np.pi * f * t)
    return out / 3


def env(n, a, r):
    e = np.ones(n)
    na, nr = min(int(a * SR), n // 2), min(int(r * SR), n // 2)
    e[:na] = np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    e[-nr:] *= np.cos(np.linspace(0, np.pi / 2, nr)) ** 2
    return e


def make(seconds, transpose=0, seed=1):
    rng = np.random.default_rng(seed)
    N = int(seconds * SR)
    L = np.zeros(N); Rr = np.zeros(N)
    # Am9 - Fmaj7 - C(add9) - G6   (MIDI, around C4)
    prog = [[57, 60, 64, 67, 71], [53, 57, 60, 64, 69], [48, 55, 60, 62, 64], [55, 59, 62, 64, 67]]
    roots = [45, 41, 48, 43]
    step, over = 8.0, 3.0
    t0, k = -1.0, 0
    while t0 < seconds:
        ch, rt = prog[k % 4], roots[k % 4]
        dur = step + over
        s = int(max(0, t0) * SR); e = min(N, int((t0 + dur) * SR))
        if e > s:
            n = e - s
            sig = np.zeros(n)
            for i, m in enumerate(ch):
                v = pad_voice(midi(m + transpose), n, rng) * (0.9 if i else 1.0)
                sig += v
            sig *= env(n, 2.5, 3.0) * 0.16
            bass = np.sin(2 * np.pi * midi(rt + transpose - 12) * np.arange(n) / SR) * env(n, 1.5, 3.0) * 0.22
            pan = rng.uniform(-0.25, 0.25)
            L[s:e] += sig * (1 - pan) + bass; Rr[s:e] += sig * (1 + pan) + bass
        t0 += step; k += 1
    # sparse plucks (pentatonic, high), like drops of light
    pent = [69, 72, 74, 76, 79, 81, 84]
    t = 3.0
    while t < seconds - 4:
        m = pent[rng.integers(len(pent))] + transpose
        n = int(2.8 * SR); s = int(t * SR); e = min(N, s + n); n = e - s
        tt = np.arange(n) / SR
        p = (np.sin(2 * np.pi * midi(m) * tt) + 0.3 * np.sin(4 * np.pi * midi(m) * tt)) * np.exp(-tt / 0.9) * (1 - np.exp(-tt / 0.004)) * 0.06
        pan = rng.uniform(-0.6, 0.6)
        L[s:e] += p * (1 - pan); Rr[s:e] += p * (1 + pan)
        t += rng.uniform(1.6, 3.4)
    # soften: low-pass the mix
    sos = butter(4, 3200, 'low', fs=SR, output='sos')
    L, Rr = sosfilt(sos, L), sosfilt(sos, Rr)
    # reverb: decaying noise impulse response, different per channel
    ir_t = np.arange(int(3.2 * SR)) / SR
    irL = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 1.1); irR = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 1.1)
    irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
    wetL = fftconvolve(L, irL)[:N]; wetR = fftconvolve(Rr, irR)[:N]
    L = 0.65 * L + 0.55 * wetL; Rr = 0.65 * Rr + 0.55 * wetR
    st = np.stack([L, Rr], 1)
    fade = np.ones(N); fi, fo = int(2.0 * SR), int(4.0 * SR)
    fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
    st *= fade[:, None]
    st *= 0.30 / np.max(np.abs(st))           # peak about -10.5 dBFS: a bed, not a song
    return (st * 32767).astype(np.int16)


if __name__ == "__main__":
    out, secs = sys.argv[1], float(sys.argv[2])
    tr = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    wavfile.write(out, SR, make(secs, tr, seed))
    print("wrote", out, secs, "s")
