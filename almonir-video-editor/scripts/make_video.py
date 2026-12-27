#!/usr/bin/env python3
"""Burn Almonir captions (EN typewriter + Arabic highlight + name/title pills) onto a 9:16 video.

  python3 make_video.py video.mp4 cues.js out.mp4 [--audio mix.wav] [--work ./work] [--stills-only]

Steps: builds a work dir (overlay template + brand fonts + logo + your cues.js), renders QA stills at
the middle of every cue composited on the real frames (work/qa.jpg — LOOK AT IT), then renders the
transparent overlay in 2 parallel chunks and composites it with ffmpeg (H.264 CRF 19, AAC 192k).
Rendering speed ≈ 4–6 frames/s per chunk on 2 cores: a 40 s video takes ~3–4 min.
"""
import argparse, os, re, shutil, subprocess, sys, json
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); SK = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('cues'); ap.add_argument('out')
ap.add_argument('--audio'); ap.add_argument('--work', default='work'); ap.add_argument('--stills-only', action='store_true')
a = ap.parse_args()
W = os.path.abspath(a.work); OV = os.path.join(W, 'ov'); os.makedirs(OV, exist_ok=True)
shutil.copy(os.path.join(SK, 'templates/captions/overlay.html'), OV)
shutil.copytree(os.path.join(SK, 'brand/fonts'), os.path.join(OV, 'fonts'), dirs_exist_ok=True)
shutil.copy(os.path.join(SK, 'brand/logo.png'), OV); shutil.copy(a.cues, os.path.join(OV, 'cues.js'))
R = os.path.join(HERE, 'render.py'); page = os.path.join(OV, 'overlay.html')
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video], capture_output=True, text=True).stdout)
txt = open(a.cues, encoding='utf-8').read()
m = re.search(r'window\.DURATION\s*=\s*([\d.]+)', txt)
if not m or abs(float(m.group(1)) - dur) > 0.3: print(f'!! set window.DURATION = {dur:.2f} in cues.js'); sys.exit(1)
end = float(re.search(r'window\.END\s*=\s*([\d.]+)', txt).group(1))
times = [round((float(s) + float(e)) / 2, 2) for s, e in re.findall(r'\{s:\s*([\d.]+)\s*,\s*e:\s*([\d.]+)', txt)]
# QA stills
sd = os.path.join(W, 'stills'); shutil.rmtree(sd, ignore_errors=True)
subprocess.run([sys.executable, R, page, sd + '/', '--stills', ','.join(map(str, times)), '--alpha'], check=True, capture_output=True)
from PIL import Image
ims = []
for t, p in zip(times, sorted(os.listdir(sd))):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', a.video, '-frames:v', '1', '/tmp/_bg.png'], check=True)
    ims.append(Image.alpha_composite(Image.open('/tmp/_bg.png').convert('RGBA').resize((1080, 1920)), Image.open(os.path.join(sd, p)).convert('RGBA')).convert('RGB').resize((270, 480)))
cols = min(6, max(1, len(ims))); rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (270 * cols, 480 * rows), 'white')
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
sheet.save(os.path.join(W, 'qa.jpg')); print('QA sheet:', os.path.join(W, 'qa.jpg'))
if a.stills_only: sys.exit(0)
stop = min(dur, end + 0.6); mid = round(stop / 2, 2)
def chunk(args):
    s, e, name = args
    subprocess.run([sys.executable, R, page, os.path.join(W, name), '--alpha', '--start', str(s), '--end', str(e)], check=True, capture_output=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(chunk, [(0, mid, 'ovA.mov'), (mid, stop, 'ovB.mov')]))
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-i', os.path.join(W, 'ovA.mov'), '-itsoffset', str(mid), '-i', os.path.join(W, 'ovB.mov')]
if a.audio: cmd += ['-i', a.audio]
cmd += ['-filter_complex', '[0:v]scale=1080:1920,setsar=1[b];[b][1:v]overlay=eof_action=pass[x];[x][2:v]overlay=eof_action=pass,format=yuv420p[v]',
        '-map', '[v]', '-map', '3:a' if a.audio else '0:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
        '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-movflags', '+faststart', a.out]
subprocess.run(cmd, check=True); print('done:', a.out)
