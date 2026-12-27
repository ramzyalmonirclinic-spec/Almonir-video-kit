#!/usr/bin/env python3
"""Find where speech starts and stops (no transcription needed, ffmpeg only).

Use when no transcription tool works: print the speech chunks, ask the user for the spoken text
(or what each person says), then assign one caption per chunk in cues.js.

  python3 speech_segments.py video.mp4 [--noise -32] [--min-silence 0.25]

Prints chunks like "1.52-5.01 (3.5 s)". If everything is one long chunk, music is covering the
pauses: raise --noise (e.g. -28) or run it on the raw clip instead of the edit.
"""
import argparse, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--noise', type=float, default=-32); ap.add_argument('--min-silence', type=float, default=0.25)
a = ap.parse_args()
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.src], capture_output=True, text=True).stdout)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.src, '-vn', '-af', f'highpass=f=150,lowpass=f=4000,loudnorm=I=-20,silencedetect=noise={a.noise}dB:d={a.min_silence}', '-f', 'null', '-'], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
edges, t = [], 0.0
for s, e in zip(starts, ends + [dur]):
    if s - t > 0.25: edges.append((t, s))
    t = e
if dur - t > 0.25: edges.append((t, dur))
for s, e in edges: print(f'{s:6.2f}-{e:6.2f}  ({e-s:.1f} s)')
