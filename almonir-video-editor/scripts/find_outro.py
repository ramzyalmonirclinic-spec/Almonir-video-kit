#!/usr/bin/env python3
"""Find when the standard white Almonir outro starts (bottom area turns near-white).

  python3 find_outro.py video.mp4 [--from 0] [--step 0.1]

Prints the first time the lower band stays > 235 brightness for 0.5 s. Captions must be fully
faded out before this time: set END in cues.js ≈ outro_start - 0.55 and end the last cue ≈ outro_start - 0.2.
"""
import argparse, subprocess
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--from', dest='f0', type=float, default=0); ap.add_argument('--step', type=float, default=0.1)
a = ap.parse_args()
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.src], capture_output=True, text=True).stdout)
def lum(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', a.src, '-frames:v', '1', '-vf', 'crop=iw:ih*0.16:0:ih*0.78,scale=64:-1,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return sum(b) / max(1, len(b))
t = max(a.f0, dur - 15); run = None
while t < dur:
    v = lum(t)
    if v > 235:
        run = run if run is not None else t
        if t - run >= 0.5: print(f'outro starts ≈ {run:.2f}s (video length {dur:.2f}s)'); break
    else: run = None
    t += a.step
else:
    print(f'no white outro found in the last 15 s (video length {dur:.2f}s)')
