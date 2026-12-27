#!/usr/bin/env python3
"""Find where an EDITED video's speech comes from in the RAW recording.

Use when the team sends a CapCut edit (cuts, music mixed in) and you also have the raw clip:
captions written for the raw clip can be re-timed, and the clean raw voice can replace the
music-mixed audio.

  python3 align_audio.py edited.mp4 raw.mp4 [--step 1.0] [--out segments.json]

Prints, per second of the edited video, the matching raw time and a score (>0.4 = reliable).
Then groups runs with a constant offset into segments:
  [{"new_start":0.0,"new_end":14.6,"offset":2.892}, ...]   raw_time = new_time + offset
Edges are refined to 0.25 s; check the cut point by eye/ear if it matters.
"""
import argparse, json, subprocess
import numpy as np
from numpy.fft import rfft, irfft

ap = argparse.ArgumentParser()
ap.add_argument('edited'); ap.add_argument('raw')
ap.add_argument('--step', type=float, default=1.0); ap.add_argument('--out', default='segments.json')
a = ap.parse_args(); sr = 16000
def load(p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()
e, o = load(a.edited), load(a.raw)
L = sr; N = 1 << int(np.ceil(np.log2(len(o) + L)))
O = rfft(o, N)
en = np.sqrt(np.convolve(o ** 2, np.ones(L), 'valid')); en = np.maximum(en, en.max() * 0.05)
rows = []
for t in np.arange(0, len(e) / sr - 1, a.step):
    seg = e[int(t * sr):int(t * sr) + L]; seg = seg - seg.mean()
    if np.linalg.norm(seg) < 1e-4: rows.append((t, None, 0)); continue
    c = irfft(O * np.conj(rfft(seg, N)), N)[:len(en)] / en / np.linalg.norm(seg)
    k = int(c.argmax()); rows.append((t, k / sr, float(c[k])))
    print(f'{t:6.2f} -> raw {k/sr:6.2f}  score {c[k]:.2f}  offset {k/sr - t:+.2f}')
# group constant offsets
segs = []
for t, r, sc in rows:
    if r is None or sc < 0.4: continue
    off = r - t
    if segs and abs(segs[-1]['offset'] - off) < 0.15 and t - segs[-1]['new_end'] <= a.step * 1.5:
        segs[-1]['new_end'] = t + a.step; segs[-1]['offs'].append(off)
    else:
        segs.append({'new_start': t, 'new_end': t + a.step, 'offset': off, 'offs': [off]})
def sim(tn, to, Lsec):
    n = int(Lsec * sr); i, j = int(tn * sr), int(to * sr)
    x, y = e[i:i + n], o[j:j + n]
    if len(x) < n or len(y) < n or j < 0: return -1
    return float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))
for s in segs:
    d0 = float(np.median(s.pop('offs')))
    probe = np.arange(s['new_start'], max(s['new_start'] + 0.5, s['new_end'] - 0.5), 1.0)
    s['offset'] = round(max(np.arange(d0 - 0.12, d0 + 0.12, 0.002), key=lambda d: sum(sim(t, t + d, 0.5) for t in probe)), 3)
    # grow edges in 0.25 s steps while the audio still matches (catches quiet starts/ends)
    def grow(t, step):
        best, miss = t, 0
        while 0 <= t + step and miss < 3:
            t += step; w = t if step < 0 else t - step
            if sim(w, w + s['offset'], 0.25) > 0.2: best, miss = t, 0
            else: miss += 1
        return best
    s['new_start'] = max(0.0, grow(s['new_start'], -0.25)); s['new_end'] = grow(s['new_end'], 0.25)
    s['new_start'] = round(s['new_start'], 2); s['new_end'] = round(s['new_end'], 2)
# neighbouring segments must not overlap: split at the midpoint
for x, y in zip(segs, segs[1:]):
    if x['new_end'] > y['new_start']: x['new_end'] = y['new_start'] = round((x['new_end'] + y['new_start']) / 2, 2)
print(json.dumps(segs, indent=1)); json.dump(segs, open(a.out, 'w'), indent=1)
