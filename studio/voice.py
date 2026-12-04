"""Natural voiceover for the reels (Kokoro TTS, Apache-2.0 model, runs offline; British voices).

Spec:
  "voice": {"name": "bf_emma", "speed": 1.1}         # optional; these are the defaults
  each scene may have  "say": "Gucci, or Tom Ford?"  # spoken from the start of that scene
                       "say_at": 0.15                # optional: seconds into the scene to start (default 0.15)
Write the words as they should be SPOKEN: "the eye centre dot com", "fifty-six High Street", "P.O.V." etc.
Keep each line short enough to finish before the next line (about 2.5 words per second of scene). If a line would
overrun, the engine speeds it up (max 1.3x) and then prints a WARNING: shorten the line and render again.

British voices: bf_emma, bf_isabella, bf_alice, bf_lily (female); bm_george, bm_lewis, bm_daniel, bm_fable (male).

Setup (once per fresh session, ~350 MB, not committed to git):
    python3 -I studio/voice.py --setup
Check the lines of a spec without rendering video (prints start/end of every line):
    python3 -I studio/voice.py studio/specs/<spec>.json
"""
import os, sys, json, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VDIR = os.path.join(HERE, 'assets', 'voice')
MODEL = os.path.join(VDIR, 'kokoro-v1.0.onnx')
VOICES = os.path.join(VDIR, 'voices-v1.0.bin')
URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
DEFAULT = {'name': 'bf_emma', 'speed': 1.1}
SR_OUT = 48000

_k = None


def setup():
    os.makedirs(VDIR, exist_ok=True)
    try:
        import kokoro_onnx, soundfile  # noqa
    except ImportError:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'kokoro-onnx', 'soundfile'])
    for f in (MODEL, VOICES):
        if not os.path.exists(f) or os.path.getsize(f) < 1_000_000:
            subprocess.check_call(['curl', '-sSL', '--fail', '-o', f, URL + os.path.basename(f)])
    print('voice ready:', MODEL)


def kokoro():
    global _k
    if _k is None:
        if not (os.path.exists(MODEL) and os.path.exists(VOICES)):
            raise SystemExit('voice model missing: run  python3 -I studio/voice.py --setup')
        from kokoro_onnx import Kokoro
        _k = Kokoro(MODEL, VOICES)
    return _k


def _trim(a, sr, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    pad = int(.03 * sr)
    return a[max(0, idx[0] - pad): idx[-1] + pad]


def synth(text, name, speed):
    a, sr = kokoro().create(text, voice=name, speed=speed, lang='en-gb' if name[0] == 'b' else 'en-us')
    return _trim(np.asarray(a, dtype=np.float32), sr), sr


def lines(spec, scenes):
    """[(start, text, scene_end)] for every scene with "say"."""
    out = []
    for a, e, sc in scenes:
        if sc.get('say'): out.append((a + float(sc.get('say_at', .15)), sc['say'], e))
    return out


def build(spec, scenes, total, wav_path):
    """Writes the voice-only track (stereo 48 kHz). Returns [(start, end, text, speed, warning)]."""
    v = dict(DEFAULT, **(spec.get('voice') or {}))
    ls = lines(spec, scenes)
    track = np.zeros(int(total * SR_OUT), dtype=np.float32); report = []
    for i, (t0, text, scene_end) in enumerate(ls):
        limit = (ls[i + 1][0] - .1) if i + 1 < len(ls) else total - .25
        speed = float(v['speed']); a, sr = synth(text, v['name'], speed)
        while t0 + len(a) / sr > limit and speed < 1.3:
            speed = round(speed + .05, 2); a, sr = synth(text, v['name'], speed)
        if sr != SR_OUT:
            x = np.linspace(0, len(a) - 1, int(len(a) * SR_OUT / sr)); a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
        a = a / (np.max(np.abs(a)) + 1e-9) * .9
        s = int(t0 * SR_OUT); j = min(len(track), s + len(a)); track[s:j] += a[:j - s]
        end = t0 + len(a) / SR_OUT
        warn = 'WARNING: line too long, shorten it' if end > limit + .02 else ''
        report.append((round(t0, 2), round(end, 2), text, speed, warn))
    import wave
    st = (np.clip(np.stack([track, track], 1), -1, 1) * 32767).astype(np.int16)
    with wave.open(wav_path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR_OUT); w.writeframes(st.tobytes())
    return report


def mix(video_in, music_wav, voice_wav, out):
    """music ducks under the voice; voice gets a gentle clean-up and sits on top."""
    fc = ('[2:a]highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=120,volume=1.6,asplit[vo][sc];'
          '[1:a][sc]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=350:makeup=1[mus];'
          '[mus]volume=0.9[mus2];[mus2][vo]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', video_in, '-i', music_wav, '-i', voice_wav,
                           '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                           '-shortest', '-movflags', '+faststart', out])


def print_report(rep, v):
    print(f'voice={v["name"]}')
    for t0, end, text, speed, warn in rep:
        print(f'  {t0:5.2f}-{end:5.2f}s  x{speed:<4} "{text}" {warn}')


if __name__ == '__main__':
    if '--setup' in sys.argv: setup(); sys.exit()
    sys.path.insert(0, HERE)
    import engine
    spec_path = sys.argv[1]; spec = json.load(open(spec_path))
    vid = engine.Video(spec, os.path.dirname(os.path.abspath(spec_path)))
    rep = build(spec, vid.scenes, vid.total, os.path.join(tempfile.mkdtemp(), 'voice.wav'))
    print_report(rep, dict(DEFAULT, **(spec.get('voice') or {})))
