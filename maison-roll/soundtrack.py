"""Bande-son MAISON ROLL (15 s) : musique douce + design sonore.
Génère soundtrack.wav (48 kHz, stéréo). Usage : python3 soundtrack.py
"""
import numpy as np
import wave

SR = 48000
DUR = 15.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(42)
L = np.zeros(N)
R = np.zeros(N)


def note_hz(n):  # n = demi-tons depuis A4
    return 440.0 * 2 ** (n / 12)


NOTE = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'Bb': 1, 'B': 2}


def hz(name, octave):
    return note_hz(NOTE[name] + 12 * (octave - 4))


def add(sig, start, pan=0.0, gain=1.0):
    i0 = int(start * SR)
    if i0 >= N:
        return
    sig = sig[: N - i0] * gain
    L[i0:i0 + len(sig)] += sig * np.sqrt((1 - pan) / 2)
    R[i0:i0 + len(sig)] += sig * np.sqrt((1 + pan) / 2)


def env_adsr(n, a, d, s, r):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[na:na + nd] = np.linspace(1, s, nd)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def bandnoise(n, lo, hi):
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(spec, n)
    return y / (np.abs(y).max() + 1e-9)


# ---------- Harmonie : Fmaj9 → Dm9 → Bbmaj9 → Fmaj9 (calée sur les scènes) ----------
CHORDS = [
    (0.0, 3.0, [('F', 3), ('C', 4), ('E', 4), ('A', 4), ('G', 5)]),
    (3.0, 7.0, [('D', 3), ('A', 3), ('F', 4), ('C', 5), ('E', 5)]),
    (7.0, 11.0, [('Bb', 2), ('F', 3), ('D', 4), ('A', 4), ('C', 5)]),
    (11.0, 15.0, [('F', 3), ('C', 4), ('E', 4), ('A', 4), ('G', 5)]),
]

# Nappe (pad) chaleureuse, légèrement désaccordée
for st, en, notes in CHORDS:
    dur = en - st + 1.2
    n = int(dur * SR)
    tt = np.arange(n) / SR
    e = env_adsr(n, 0.9, 0.5, 0.8, 1.3)
    for k, (nm, octv) in enumerate(notes):
        f = hz(nm, octv)
        s = sum(np.sin(2 * np.pi * f * (1 + det) * tt + k) * w
                for det, w in ((0, 1), (0.0025, .6), (-0.0025, .6)))
        s += 0.18 * np.sin(2 * np.pi * 2 * f * tt)
        add(s * e, st, pan=(k - 2) * 0.25, gain=0.035)

# Basse ronde
for st, en, notes in CHORDS:
    if st < 3:
        continue
    n = int((en - st) * SR)
    tt = np.arange(n) / SR
    f = hz(notes[0][0], 2)
    s = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
    add(s * env_adsr(n, 0.02, 0.4, 0.6, 0.3), st, gain=0.09)

# Piano électrique (arpèges) — 96 BPM, croches
BEAT = 60 / 96
E8 = BEAT / 2


def epiano(f, dur=1.6):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt + 0.8 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 6))
         + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 4))
    return s * np.exp(-tt * 2.6) * np.minimum(1, tt * 400)


pattern = [0, 2, 3, 4, 3, 2, 1, 2]
step = 0
tt0 = 0.8
while tt0 < 14.2:
    chord = [c for c in CHORDS if c[0] <= tt0 < c[1]][0][2]
    nm, octv = chord[1:][pattern[step % 8] % 4]
    vel = 0.55 if tt0 < 3 else 0.8
    if 10.6 < tt0 < 11.0:      # respiration avant le final
        vel = 0.3
    add(epiano(hz(nm, octv + 1)), tt0, pan=np.sin(step) * 0.4, gain=0.06 * vel)
    tt0 += E8
    step += 1

# Rythmique feutrée (à partir de 3 s, pause 10.6–11 s, s'arrête à 13.8 s)
def kick():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 50 + 70 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)


def shaker():
    n = int(0.08 * SR)
    return bandnoise(n, 5000, 12000) * np.exp(-np.arange(n) / SR * 60)


def snap():
    n = int(0.18 * SR)
    return bandnoise(n, 1200, 6000) * np.exp(-np.arange(n) / SR * 30)


b = 3.0
i = 0
while b < 13.8:
    if not (10.6 < b < 11.0):
        if i % 4 == 0:
            add(kick(), b, gain=0.32)
        if i % 4 == 2:
            add(snap(), b, gain=0.06, pan=0.1)
        add(shaker(), b + E8, gain=0.035, pan=0.5)
        add(shaker(), b, gain=0.018, pan=-0.5)
    b += BEAT
    i += 1

# ---------- Design sonore ----------
def whoosh(dur=0.7, lo=300, hi=4000):
    n = int(dur * SR)
    x = bandnoise(n, lo, hi)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * e


for cut in (2.85, 6.85, 10.85):
    add(whoosh(), cut, pan=-0.3, gain=0.10)

# Coulée de crème pistache (3.0–4.0) : bruit doux modulé, effet « liquide »
n = int(1.1 * SR); tt = np.arange(n) / SR
pour = bandnoise(n, 150, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt)) * np.sin(np.linspace(0, np.pi, n))
add(pour, 3.0, gain=0.10)
# Gouttes « bloop »
for k, st in enumerate((3.55, 3.75, 3.9, 4.35, 4.6)):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    f = 500 + 900 * tt / 0.12
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 40), st, pan=(k % 3 - 1) * 0.4, gain=0.05)
# Glaçage (chocolat 4–5) : frottement doux
n = int(0.9 * SR)
add(bandnoise(n, 800, 5000) * np.sin(np.linspace(0, np.pi, n)) ** 3, 4.05, gain=0.05)
# Découpe au couteau (5.0)
n = int(0.25 * SR); tt = np.arange(n) / SR
add(bandnoise(n, 3000, 14000) * np.exp(-tt * 18), 4.98, gain=0.10, pan=0.2)
# Noisettes qui tombent (5.0–5.7) et cubes de pomme (6.0–6.6)
def tick(f0):
    n = int(0.05 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * tt) + bandnoise(n, 2000, 8000) * 0.5) * np.exp(-tt * 90)


for st in np.sort(rng.uniform(5.1, 5.7, 12)):
    add(tick(rng.uniform(1800, 2600)), st, pan=rng.uniform(-.6, .6), gain=0.05)
for st in np.sort(rng.uniform(6.05, 6.6, 10)):
    add(tick(rng.uniform(700, 1100)), st, pan=rng.uniform(-.6, .6), gain=0.06)
# Ouverture de la box (7.5–9.0) : glissement carton/papier
n = int(1.6 * SR); tt = np.arange(n) / SR
paper = bandnoise(n, 400, 6000) * (np.sin(np.linspace(0, np.pi, n)) ** 2) * (0.7 + 0.3 * rng.standard_normal(n).cumsum() / np.sqrt(n))
add(paper, 7.5, gain=0.07, pan=0.15)
# Scintillement doux à l'apparition des textes et du logo
def chime(f):
    n = int(2.5 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 3)) * np.exp(-tt * 1.8) * np.minimum(1, tt * 800)


for k, (st, f) in enumerate(((11.3, hz('C', 6)), (11.7, hz('E', 6)), (12.1, hz('G', 6)), (12.5, hz('A', 6)))):
    add(chime(f), st, pan=(k - 1.5) * 0.3, gain=0.025)
for k, f in enumerate((hz('F', 5), hz('A', 5), hz('C', 6), hz('E', 6), hz('G', 6))):
    add(chime(f), 13.95 + k * 0.06, pan=(k - 2) * 0.3, gain=0.035)

# ---------- Réverbération (convolution) ----------
irn = int(2.2 * SR)
ir_t = np.arange(irn) / SR
irL = rng.standard_normal(irn) * np.exp(-ir_t * 3.0)
irR = rng.standard_normal(irn) * np.exp(-ir_t * 3.0)
irL[0] = irR[0] = 0


def conv(x, ir):
    m = len(x) + len(ir)
    nfft = 1 << (m - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return y / (np.abs(y).max() + 1e-9)


wet = 0.22
Lw, Rw = conv(L, irL), conv(R, irR)
Lm = L + wet * Lw * np.abs(L).max()
Rm = R + wet * Rw * np.abs(R).max()

# Master : légère saturation douce, fondu de sortie, normalisation -1 dBFS
mix = np.stack([Lm, Rm], axis=1)
mix = np.tanh(mix * 1.4) / 1.4
fade = np.ones(N); fn = int(0.5 * SR); fade[-fn:] = np.linspace(1, 0, fn) ** 2
fade[: int(0.02 * SR)] = np.linspace(0, 1, int(0.02 * SR))
mix *= fade[:, None]
mix = mix / np.abs(mix).max() * 10 ** (-1 / 20)

with wave.open('soundtrack.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('soundtrack.wav OK')
