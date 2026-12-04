"""Original background music for the reels (no samples, no copyrighted music: everything is synthesised here).

    spec "music": "house"                          # a preset name, or
    spec "music": {"preset": "lofi", "seed": 1204, "key": 3}

Every preset plays on the engine's 120 bpm grid (1 beat = 0.5 s, 1 bar = 2 s) so cuts still land on the beat.
The seed picks the key, the chord progression and the melody, so the same preset sounds different each day.
Pass a new seed every reel (e.g. the date as MMDD) and rotate presets (STUDIO.md has the rule).

Presets (mood -> good for):
  house      bright four-on-the-floor, piano stabs, offbeat bass    -> offers, launches, energetic reels
  disco      octave bass, strings, claps                            -> fun / party / Christmas-party reels
  garage     UK 2-step shuffle, chopped chords                      -> Leicester / UK flavour, chat hooks
  funk       slap-style bass, clav plucks, 16th hats                -> cheeky chat / POV hooks
  synthwave  driving retro arps, gated snare                        -> glitch / search hooks
  trap       808 slides, hi-hat rolls, dark keys                    -> bold "rate" / "drip" reels
  pop        sparkly marimba-pluck hooks, light beat                -> friendly feature reels, education
  lofi       dusty Rhodes chords, swung boom-bap, vinyl crackle     -> calm / education / cosy reels
  piano      soft piano + pad, gentle pulse                         -> education, trust, eye-test reels
  jingle     sleigh bells, glockenspiel, bouncy bass (no carols)    -> December / Christmas reels only
  classic    the original punchy beat (older reels)                 -> avoid unless asked
  soft       the original soft pad (older reels)                    -> avoid unless asked
"""
import numpy as np
from sfx import SR

BEAT = 0.5
BAR = 4 * BEAT
PRESETS = ['house', 'disco', 'garage', 'funk', 'synthwave', 'trap', 'pop', 'lofi', 'piano', 'jingle', 'classic', 'soft']
CALM = {'lofi', 'piano', 'soft'}            # engine uses softer scene sound effects with these

MAJOR = [0, 2, 4, 5, 7, 9, 11]
MINOR = [0, 2, 3, 5, 7, 8, 10]
PROG_MAJ = [[0, 4, 5, 3], [0, 5, 3, 4], [5, 3, 0, 4], [0, 3, 5, 4], [3, 0, 4, 5], [0, 4, 3, 4], [3, 4, 5, 5]]
PROG_MIN = [[0, 5, 2, 6], [0, 3, 5, 4], [0, 6, 5, 6], [0, 5, 3, 4], [5, 6, 0, 0], [0, 2, 5, 6]]
MOOD = {'house': 'maj', 'disco': 'maj', 'garage': 'min', 'funk': 'min', 'synthwave': 'min', 'trap': 'min',
        'pop': 'maj', 'lofi': 'maj7', 'piano': 'maj', 'jingle': 'maj'}


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ voices (mono numpy arrays)
def _t(dur): return np.arange(int(dur * SR)) / SR

def _env(n, a=.005, d=.3, s=0.0, rel=.05):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-t / max(d, 1e-4)))
    r = int(rel * SR)
    if r and n > r: e[-r:] *= np.linspace(1, 0, r)
    return e

def additive(f, dur, amps, decay=None, detune=0.0):
    t = _t(dur); s = np.zeros_like(t)
    for k, a in enumerate(amps, 1):
        if f * k > SR / 2.2 or a == 0: continue
        ph = 2 * np.pi * f * k * (1 + detune) * t
        s += a * np.sin(ph) * (np.exp(-t * decay * k) if decay else 1)
    return s

def saw(f, dur, n=24, detune=0.0): return additive(f, dur, [1 / k for k in range(1, n + 1)], detune=detune)
def square(f, dur, n=15): return additive(f, dur, [(1 / k if k % 2 else 0) for k in range(1, n + 1)])

def pluck(f, dur, bright=1.0, g=1.0):
    t = _t(dur); s = sum((1 / k) * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (4 + 2.5 * k / bright)) for k in range(1, 12) if f * k < SR / 2.2)
    return s * np.minimum(1, t / .002) * g

def marimba(f, dur=.5, g=1.0):
    t = _t(dur)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / .35) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / .05) + .12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / .015)
    return s * np.minimum(1, t / .001) * g

def epiano(f, dur, g=1.0):
    t = _t(dur); trem = 1 + .12 * np.sin(2 * np.pi * 4.5 * t)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.6) + .35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .6) + .18 * np.sin(2 * np.pi * 7.1 * f * t) * np.exp(-t / .05)
    return s * trem * _env(len(t), .004, 9, 1, .08) * g

def piano(f, dur, g=1.0):
    t = _t(dur)
    s = sum(a * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.1 + .9 * k)) for k, a in [(1, 1), (2, .55), (3, .3), (4, .16), (5, .08), (6, .05)])
    return s * np.minimum(1, t / .003) * _env(len(t), .003, 9, 1, .12) * g

def glock(f, dur=1.0, g=1.0):
    t = _t(dur)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (.9 / m ** .6)) for m, a in [(1, 1), (2.76, .4), (5.4, .2), (8.9, .08)])
    return s * np.minimum(1, t / .001) * g

def sub(f, dur, g=1.0, a=.008):
    t = _t(dur); s = np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)
    return s * _env(len(t), a, dur * .9, .5, .04) * g

def slap(f, dur, g=1.0):
    t = _t(dur); s = saw(f, dur, 14) * np.exp(-t / .12) * .6 + np.sin(2 * np.pi * f * t) * np.exp(-t / .3)
    return np.tanh(s * 1.6) * _env(len(t), .002, 9, 1, .03) * g

def bass808(f, dur, g=1.0, glide_from=None):
    t = _t(dur); f0 = glide_from or f * 1.6
    fr = f + (f0 - f) * np.exp(-t * (30 if glide_from is None else 9))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR)
    return np.tanh(s * 1.8) * _env(len(t), .002, dur * .8, .3, .05) * g

def strings(freqs, dur, g=1.0):
    t = _t(dur); s = sum(saw(f, dur, 16, d) for f in freqs for d in (-.004, .004))
    return s * np.minimum(1, t / .25) * np.minimum(1, (dur - t) / .3).clip(0) * g / max(1, len(freqs))

# drums
_r = np.random.default_rng(7)
def noise(n): return _r.standard_normal(n)
def hp(s, k=3): return s - np.convolve(s, np.ones(k) / k, 'same')

def kick(g=1.0, d=.18, punch=1.0):
    t = _t(.45); f = 48 + 120 * punch * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / d) + noise(len(t)) * np.exp(-t / .003) * .2
    return np.tanh(s * 1.4) * g

def snare(g=.7, d=.09, tone=190):
    t = _t(.3); s = hp(noise(len(t)), 30) * np.exp(-t / d) + np.sin(2 * np.pi * tone * t) * np.exp(-t / .04) * .7
    return s * g

def clap(g=.7):
    t = _t(.3); n = hp(noise(len(t)), 8); e = np.zeros_like(t)
    for o in (0, .011, .022): e += np.where(t >= o, np.exp(-(t - o) / .006), 0)
    e += np.where(t >= .03, np.exp(-(t - .03) / .08), 0) * .8
    return n * e * g * .6

def hat(g=.2, d=.018):
    t = _t(.08); return hp(noise(len(t)), 2) * np.exp(-t / d) * g

def ohat(g=.18): t = _t(.4); return hp(noise(len(t)), 2) * np.exp(-t / .12) * g

def shaker(g=.12):
    t = _t(.09); return hp(noise(len(t)), 2) * np.sin(np.pi * np.minimum(1, t / .09)) ** 2 * g

def rim(g=.3):
    t = _t(.06); return (np.sin(2 * np.pi * 1700 * t) * .6 + hp(noise(len(t)), 4) * .4) * np.exp(-t / .008) * g

def sleigh(g=.2):
    t = _t(.22); s = sum(np.sin(2 * np.pi * f * t + p) for f, p in zip(_r.uniform(5200, 9800, 9), _r.uniform(0, 6, 9)))
    return s * hp(noise(len(t)), 2) * .3 * np.exp(-t / .07) * g

def crash(g=.25):
    t = _t(1.6); return hp(noise(len(t)), 2) * np.exp(-t / .5) * g


# ------------------------------------------------------------------ buses / effects
def lowpass(x, fc, q=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** (2 * q)), len(x))

def highpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 - 1 / np.sqrt(1 + (f / fc) ** 4)), len(x))

def reverb(x, size=1.4, seed=0):
    n = int(size * SR); t = np.arange(n) / SR; rr = np.random.default_rng(seed)
    ir = rr.standard_normal(n) * np.exp(-t / (size / 5)); ir = lowpass(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    m = len(x) + n; F = 1 << int(np.ceil(np.log2(m)))
    return np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[:len(x)]


class Mix:
    def __init__(self, total):
        self.N = int(total * SR); self.buses = {}
    def put(self, bus, sig, t, pan=0.0, g=1.0):
        if bus not in self.buses: self.buses[bus] = np.zeros((2, self.N))
        i = int(round(t * SR))
        if i >= self.N or len(sig) == 0: return
        if i < 0: sig = sig[-i:]; i = 0
        j = min(self.N, i + len(sig)); s = sig[:j - i] * g
        self.buses[bus][0, i:j] += s * np.sqrt((1 - pan) / 2) * 1.414
        self.buses[bus][1, i:j] += s * np.sqrt((1 + pan) / 2) * 1.414
    def bus(self, name): return self.buses.get(name)


def duck_env(N, kicks, depth=.6, rel=.22):
    e = np.ones(N); L = int(rel * SR); shape = 1 - depth * np.exp(-np.arange(L) / (L / 4))
    for t in kicks:
        i = int(t * SR)
        if i < N: j = min(N, i + L); e[i:j] = np.minimum(e[i:j], shape[:j - i])
    return e


# ------------------------------------------------------------------ harmony
class Harmony:
    def __init__(self, preset, seed, key=None):
        r = np.random.default_rng(seed); self.r = r
        mood = MOOD.get(preset, 'maj'); self.minor = mood == 'min'; self.sev = mood == 'maj7'
        self.scale = MINOR if self.minor else MAJOR
        self.key = int(key) if key is not None else int(r.integers(0, 12))
        progs = PROG_MIN if self.minor else PROG_MAJ
        self.prog = progs[int(r.integers(0, len(progs)))]
        self.root = 48 + self.key if self.key < 7 else 36 + self.key     # tonic around C3..F#3 / G2..B2
        pent = [0, 3, 5, 7, 10] if self.minor else [0, 2, 4, 7, 9]
        self.pent = [self.root + 12 + p + 12 * o for o in (0, 1) for p in pent]

    def degree(self, d):
        o, k = divmod(d, 7); return self.root + self.scale[k] + 12 * o

    def chord(self, bar, n=3):
        d = self.prog[bar % len(self.prog)]
        notes = [self.degree(d + 2 * k) for k in range(n)]
        if self.sev and n == 3: notes.append(self.degree(d + 6))
        return notes

    def bass_note(self, bar): return self.degree(self.prog[bar % len(self.prog)]) - 12

    def motif(self, length=8, density=.7):
        """an original 1-bar melody (eighth notes) on the pentatonic scale; None = rest"""
        r = self.r; idx = int(r.integers(2, 6)); out = []
        for k in range(length):
            if k and r.random() > density: out.append(None); continue
            idx = int(np.clip(idx + r.choice([-2, -1, -1, 1, 1, 2, 0]), 0, len(self.pent) - 1)); out.append(self.pent[idx])
        if out[0] is None: out[0] = self.pent[2]
        return out


# ------------------------------------------------------------------ arrangement helpers
def steps(total, div=4, swing=0.0):
    """(time, bar, step-in-bar) for every 16th (div=4) or 8th (div=2) note"""
    st = BEAT / div; n = int(total / st + .5); per_bar = 4 * div
    for k in range(n):
        t = k * st + (swing * st if (div == 4 and k % 2) else 0)
        yield t, k // per_bar, k % per_bar


def compose(total, spec_music=None, scenes=None, fallback='classic'):
    """returns (stereo array (2, N) or None for legacy presets, info dict)"""
    m = spec_music or fallback
    if isinstance(m, str): m = {'preset': m}
    preset = m.get('preset', fallback); seed = int(m.get('seed', 1)); key = m.get('key')
    if preset not in PRESETS: raise SystemExit(f'unknown music preset {preset!r}; use one of {PRESETS}')
    info = {'preset': preset, 'seed': seed}
    if preset in ('classic', 'soft'): return None, info
    hm = Harmony(preset, seed * 31 + sum(map(ord, preset)), key); info.update(key=hm.key, prog=hm.prog, pent=hm.pent)
    mx = Mix(total)
    end_t = None
    if scenes:
        for a, e, sc in scenes:
            if sc.get('type') == 'end': end_t = a
    globals()['_' + preset](mx, hm, total, end_t)
    return master(mx, total, preset), info


def master(mx, total, preset):
    N = mx.N; out = np.zeros((2, N))
    for name, b in mx.buses.items():
        if name.endswith('_rev'):
            for c in range(2): b[c] = b[c] * .55 + reverb(b[c], 1.8, seed=c) * .9
        out += b
    out[0] = highpass(out[0], 28); out[1] = highpass(out[1], 28)
    pk = np.max(np.abs(out)) + 1e-9
    return out / pk * .62


# ------------------------------------------------------------------ presets
def _drop_bars(t, end_t):
    """True during the last ~0.5 s before the end card: a short drum break that makes the end card hit"""
    return end_t is not None and end_t - .5 <= t < end_t

def _house(mx, hm, T, end_t):
    kicks = []
    for t, bar, s in steps(T):
        if _drop_bars(t, end_t): continue
        if s % 4 == 0: mx.put('drums', kick(1.0, .17), t); kicks.append(t)
        if s % 4 == 2: mx.put('drums', ohat(.22), t, .25)
        if s % 2 == 1: mx.put('drums', hat(.08), t, -.3)
        if s in (4, 12): mx.put('drums', clap(.55), t)
        if s % 4 == 2: mx.put('bass', sub(hz(hm.bass_note(bar)), .22, .55), t)
        if s in (0, 3, 6, 10): mx.put('keys_rev', sum(piano(hz(n), .32, .35) for n in hm.chord(bar)), t)
    mx.put('fx', crash(.3), 0)
    if end_t: mx.put('fx', crash(.25), end_t)
    e = duck_env(mx.N, kicks, .55)
    for b in ('bass', 'keys_rev'):
        if mx.bus(b) is not None: mx.buses[b] *= e

def _disco(mx, hm, T, end_t):
    kicks = []
    for t, bar, s in steps(T):
        if _drop_bars(t, end_t): continue
        if s % 4 == 0: mx.put('drums', kick(.9, .15), t); kicks.append(t)
        if s in (4, 12): mx.put('drums', clap(.6), t); mx.put('drums', snare(.35), t)
        if s % 4 == 2: mx.put('drums', ohat(.2), t, .3)
        mx.put('drums', hat(.05), t, -.3) if s % 2 else None
        if s % 2 == 0:
            n = hm.bass_note(bar) + (12 if s % 4 == 2 else 0)
            mx.put('bass', slap(hz(n), .2, .45), t)
    for bar in range(int(T / BAR) + 1):
        mx.put('pad_rev', strings([hz(n + 12) for n in hm.chord(bar)], BAR, .5), bar * BAR)
    mot = hm.motif(8, .6)
    for bar in range(1, int(T / BAR) + 1):
        for k, n in enumerate(mot):
            if n: mx.put('lead_rev', pluck(hz(n + 12), .25, 2.0, .35), bar * BAR + k * BEAT / 2, .2)
    mx.put('fx', crash(.3), 0)
    e = duck_env(mx.N, kicks, .45)
    mx.buses['pad_rev'] *= e

def _garage(mx, hm, T, end_t):
    sw = .32
    for t, bar, s in steps(T, swing=sw):
        if _drop_bars(t, end_t): continue
        if s in (0, 7, 10): mx.put('drums', kick(.95, .14), t)
        if s in (4, 12): mx.put('drums', snare(.55, .08, 220), t); mx.put('drums', clap(.35), t)
        if s % 2 == 1: mx.put('drums', hat(.11), t, .3 if s % 4 == 1 else -.3)
        if s in (2, 14): mx.put('drums', shaker(.12), t, .4)
        if s in (0, 3, 6, 11):
            mx.put('keys_rev', sum(epiano(hz(n + 12), .2, .3) for n in hm.chord(bar)), t, -.15)
        if s in (0, 10): mx.put('bass', bass808(hz(hm.bass_note(bar)), .7, .5), t)

def _funk(mx, hm, T, end_t):
    pat = [0, None, 12, None, None, 0, None, 7, 0, None, None, 10, 12, None, 7, None]
    for t, bar, s in steps(T, swing=.12):
        if _drop_bars(t, end_t): continue
        if s in (0, 6, 10): mx.put('drums', kick(.95, .14), t)
        if s in (4, 12): mx.put('drums', snare(.6, .1, 200), t)
        mx.put('drums', hat(.09 if s % 2 else .14), t, .25)
        if s == 14: mx.put('drums', ohat(.15), t, .25)
        o = pat[s]
        if o is not None: mx.put('bass', slap(hz(hm.bass_note(bar) + (o if o in (0, 12) else (7 if hm.minor else 7))), .14, .55), t)
        if s in (2, 5, 9, 13):
            mx.put('keys', sum(pluck(hz(n + 12), .14, 3.0, .28) for n in hm.chord(bar)), t, .35)
    mx.put('fx', crash(.25), 0)

def _synthwave(mx, hm, T, end_t):
    arp_idx = [0, 1, 2, 1, 0, 2, 1, 2]
    for t, bar, s in steps(T):
        if _drop_bars(t, end_t): continue
        if s in (0, 8): mx.put('drums', kick(1.0, .2), t)
        if s in (4, 12): mx.put('drums_rev', snare(.7, .14, 180), t)
        if s % 2 == 0: mx.put('drums', hat(.07), t, .2)
        if s % 2 == 0: mx.put('bass', lowpass(saw(hz(hm.bass_note(bar)), .23, 20), 900) * .5, t)
        ch = hm.chord(bar)
        mx.put('lead_rev', square(hz(ch[arp_idx[s % 8]] + 24), .11, 9) * _env(int(.11 * SR), .002, .07) * .14, t, .3 if s % 2 else -.3)
    for bar in range(int(T / BAR) + 1):
        mx.put('pad_rev', lowpass(strings([hz(n + 12) for n in hm.chord(bar)], BAR, .45), 2200), bar * BAR)
    mx.put('fx', crash(.3), 0)

def _trap(mx, hm, T, end_t):
    r = hm.r
    for t, bar, s in steps(T):
        if _drop_bars(t, end_t): continue
        if s in (0, 10) or (bar % 2 and s == 3): mx.put('drums', kick(.8, .12), t)
        if s == 8: mx.put('drums', clap(.7), t); mx.put('drums', snare(.4), t)
        if bar % 2 == 1 and s >= 12:                      # hi-hat roll (triplet 32nds)
            for k in range(3): mx.put('drums', hat(.12, .01), t + k * BEAT / 12, .2)
        else: mx.put('drums', hat(.12 if s % 2 == 0 else .07, .012), t, .2)
        if s == 0:
            n = hm.bass_note(bar); prev = hm.bass_note(bar - 1)
            mx.put('bass', bass808(hz(n), 1.4, .7, glide_from=hz(prev) if bar else None), t)
        if s == 8 and r.random() < .5: mx.put('bass', bass808(hz(hm.bass_note(bar) + 12), .5, .45, glide_from=hz(hm.bass_note(bar))), t)
    mot = hm.motif(8, .5)
    for bar in range(int(T / BAR) + 1):
        mx.put('keys_rev', sum(piano(hz(n + 12), BAR * .9, .22) for n in hm.chord(bar)), bar * BAR, -.2)
        for k, n in enumerate(mot):
            if n and k % 2 == 0: mx.put('lead_rev', glock(hz(n + 12), .6, .18), bar * BAR + k * BEAT / 2, .3)

def _pop(mx, hm, T, end_t):
    mot = hm.motif(8, .8); mot2 = hm.motif(8, .7)
    for t, bar, s in steps(T):
        if _drop_bars(t, end_t): continue
        if s in (0, 8, 11): mx.put('drums', kick(.75, .13), t)
        if s in (4, 12): mx.put('drums', clap(.5), t)
        if s % 2 == 1: mx.put('drums', shaker(.12), t, .35)
        if s % 4 == 0: mx.put('bass', sub(hz(hm.bass_note(bar)), .45, .45), t)
        if s % 2 == 0:
            n = (mot if bar % 2 == 0 else mot2)[s // 2]
            if n: mx.put('lead_rev', marimba(hz(n), .5, .38), t, -.2 if s % 4 else .2)
    for bar in range(int(T / BAR) + 1):
        mx.put('pad_rev', lowpass(strings([hz(n + 12) for n in hm.chord(bar)], BAR, .25), 1800), bar * BAR)
    mx.put('fx', marimba(hz(hm.pent[5]), .6, .4), 0)

def _lofi(mx, hm, T, end_t):
    sw = .3
    for t, bar, s in steps(T, swing=sw):
        if _drop_bars(t, end_t): continue
        if s in (0, 7, 10): mx.put('drums', lowpass(kick(.8, .16, .7), 2500), t)
        if s in (4, 12): mx.put('drums', lowpass(snare(.45, .1, 170), 3500), t)
        if s % 2 == 0: mx.put('drums', lowpass(hat(.1, .02), 6000), t, .3)
        if s in (0, 8) or (s == 14 and bar % 2): mx.put('bass', sub(hz(hm.bass_note(bar)), .9 if s != 14 else .25, .45, a=.02), t)
    mot = hm.motif(8, .45)
    for bar in range(int(T / BAR) + 1):
        ch = hm.chord(bar)
        for k, n in enumerate(ch): mx.put('keys_rev', epiano(hz(n + 12), BAR * .95, .22), bar * BAR + k * .012, -.1)
        if bar % 2 == 1:
            for k, n in enumerate(mot):
                if n: mx.put('lead_rev', epiano(hz(n + 12), .45, .16), bar * BAR + k * BEAT / 2 + (.06 if k % 2 else 0), .25)
    n = mx.N; cr = np.zeros(n); idx = _r.integers(0, n, int(T * 18)); cr[idx] = _r.uniform(-.25, .25, len(idx))
    mx.put('fx', np.convolve(cr, np.exp(-np.arange(30) / 6), 'same') + hp(noise(n), 2) * .006, 0)
    mx.buses['keys_rev'] = np.array([lowpass(c, 3200) for c in mx.buses['keys_rev']])

def _piano(mx, hm, T, end_t):
    mot = hm.motif(8, .55)
    for bar in range(int(T / BAR) + 1):
        ch = hm.chord(bar); t0 = bar * BAR
        mx.put('keys_rev', piano(hz(hm.bass_note(bar) + 12), BAR, .3), t0, -.2)
        for k in range(8):                                 # gentle broken chord
            n = ch[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 12
            mx.put('keys_rev', piano(hz(n), .9, .2), t0 + k * BEAT / 2, -.1 + .05 * (k % 3))
        if bar >= 1:
            for k, n in enumerate(mot):
                if n and k % 2 == 0: mx.put('lead_rev', piano(hz(n + 12), .9, .22), t0 + k * BEAT / 2, .2)
        mx.put('pad_rev', lowpass(strings([hz(n) for n in ch], BAR, .3), 1200), t0)
    for t, bar, s in steps(T):
        if _drop_bars(t, end_t): continue
        if s in (0, 8): mx.put('drums', lowpass(kick(.45, .2, .5), 1500), t)
        if s % 4 == 2: mx.put('drums', shaker(.06), t, .3)

def _jingle(mx, hm, T, end_t):
    mot = hm.motif(8, .75)
    for t, bar, s in steps(T):
        if _drop_bars(t, end_t): continue
        if s % 2 == 0: mx.put('drums', sleigh(.22 if s % 4 == 0 else .14), t, .3)
        if s in (0, 8): mx.put('drums', kick(.7, .14), t)
        if s in (4, 12): mx.put('drums', snare(.4, .08, 230), t)
        if s % 4 == 0:
            n = hm.bass_note(bar) + (7 if s in (4, 12) else 0)
            mx.put('bass', pluck(hz(n), .45, 1.2, .55), t)
        if s in (2, 6, 10, 14): mx.put('keys', sum(pluck(hz(n + 12), .16, 2.5, .22) for n in hm.chord(bar)), t, -.25)
        if s % 2 == 0 and bar >= 0:
            n = mot[s // 2]
            if n: mx.put('lead_rev', glock(hz(n + 12), .8, .2), t, .15)
    mx.put('fx', glock(hz(hm.pent[7] + 12), 1.2, .3), 0)
