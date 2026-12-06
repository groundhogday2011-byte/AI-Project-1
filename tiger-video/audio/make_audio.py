"""Builds the soundtrack for thin-line.html: an original retro chiptune score
(written for this video) plus the narration clips, mixed with music ducking.
Usage: python3 make_audio.py <vo_dir> <out.wav> [config.json]
config.json (optional): {"dur": seconds, "finale": seconds, "vo": [[clip_number, start], ...]}"""
import sys, wave, json, numpy as np
CFG = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}

SR = 44100
DUR = CFG.get("dur", 65.0)
FINALE = CFG.get("finale", 58.0)
EIGHTH = 7.0 / 32  # intro = 4 bars of 8 eighths in 7 seconds

def hz(n): return 440.0 * 2 ** ((n - 69) / 12)

def env(n, a=.005, r=.06):
    e = np.ones(n); A = int(a * SR); R = int(r * SR)
    if A: e[:A] = np.linspace(0, 1, A)
    if R and R < n: e[-R:] *= np.linspace(1, 0, R)
    return e

def square(f, d, duty=.25):
    t = np.arange(int(d * SR)) / SR
    return np.where((t * f) % 1 < duty, 1.0, -1.0) * env(len(t))

def tri(f, d):
    t = np.arange(int(d * SR)) / SR
    return (2 * np.abs(2 * ((t * f) % 1) - 1) - 1) * env(len(t), r=.02)

def noise(d):
    n = int(d * SR); return np.random.uniform(-1, 1, n) * np.exp(-np.linspace(0, 12, n))

out = np.zeros(int(DUR * SR))
def put(sig, t, g):
    i = int(t * SR); j = min(len(out), i + len(sig)); out[i:j] += sig[:j - i] * g

# --- original melody (4 bars) and harmony ---
MEL = [72,76,79,84,83,79,76,79, 81,77,81,84,86,84,81,77,
       79,76,79,83,84,83,79,76, 74,77,81,83,84,84,84,0]
BASS_BARS = [(48,55), (41,48), (45,52), (43,50)]  # root, fifth (C, F, Am, G)

def phrase(t0, gain=1.0, bars=4):
    for i, n in enumerate(MEL[:bars * 8]):
        if n: put(square(hz(n), EIGHTH * .92), t0 + i * EIGHTH, .16 * gain)
        if n: put(square(hz(n - 12), EIGHTH * .9, .5), t0 + i * EIGHTH, .05 * gain)  # octave shadow
    for b in range(bars):
        r, f = BASS_BARS[b]
        for q in range(4):
            put(tri(hz(r if q % 2 == 0 else f), EIGHTH * 1.9), t0 + (b * 8 + q * 2) * EIGHTH, .30 * gain)
        for e in range(8):
            put(noise(.05), t0 + (b * 8 + e) * EIGHTH, (.05 if e % 2 else .09) * gain)

# intro: coin-style rising chime, then the full theme
for k, n in enumerate([84, 88, 91, 96]):
    put(square(hz(n), .07, .5), .05 + k * .06, .10)
phrase(0.35)

# bed: soft arpeggios over C - Am - F - G, from 7.3s to 58s
CHORDS = [[60,64,67], [57,60,64], [53,57,60], [55,59,62]]
t = 7.3; k = 0
while t < FINALE - .4:
    ch = CHORDS[(k // 2) % 4]
    for e in range(8):
        put(square(hz(ch[e % 3] + 12), EIGHTH * .6, .125), t + e * EIGHTH, .045)
    for q in range(4):
        put(tri(hz(ch[0] - 12 if q % 2 == 0 else ch[2] - 12), EIGHTH * 1.9), t + q * 2 * EIGHTH, .22)
    for e in range(8):
        if e % 2 == 0: put(noise(.04), t + e * EIGHTH, .04)
    t += 8 * EIGHTH; k += 1

# finale: theme returns, then a held C major chord
phrase(FINALE, .9, bars=3)
end = FINALE + 24 * EIGHTH
for n in [60, 64, 67, 72]:
    s = square(hz(n), 1.6, .25) * np.exp(-np.linspace(0, 3, int(1.6 * SR)))
    put(s, end, .09)
put(tri(hz(36), 1.6) * np.exp(-np.linspace(0, 2, int(1.6 * SR))), end, .35)

# --- narration: (clip number, start time) ---
VO = CFG.get("vo") or [(1, 2.5), (2, 7.6), (3, 12.5), (4, 21.0), (5, 29.0), (6, 34.0), (7, 42.9), (8, 53.5), (9, 58.6)]
vo = np.zeros_like(out)
for n, st in VO:
    with wave.open(f"{sys.argv[1]}/l{n}.wav") as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    a = np.interp(np.arange(0, len(a) / sr, 1 / SR), np.arange(len(a)) / sr, a)
    i = int(st * SR); vo[i:i + len(a)] += a[:len(vo) - i]

# duck music under narration (smoothed)
active = (np.abs(vo) > .01).astype(float)
k = int(.25 * SR); active = np.convolve(active, np.ones(k) / k, 'same')
duck = 1 - .55 * np.clip(active * 4, 0, 1)
mix = out * duck + vo * 1.1
mix[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))
mix /= max(1e-9, np.abs(mix).max()) / .9
with wave.open(sys.argv[2], 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", len(mix) / SR)
