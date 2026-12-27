#!/usr/bin/env python3
"""Make the voice loud and clear, and keep music low under it.

Mode A — only the video (voice and music already mixed):
  python3 fix_audio.py video.mp4 mix.wav
  -> clarity EQ + gentle compression + loudness -14 LUFS on the whole track.
  Note: this also raises any music. If the team mixed music under the voice and you have the raw clip, use mode B.

Mode B — edited video + raw recording (best):
  python3 fix_audio.py edited.mp4 mix.wav --raw raw.mp4 --segments segments.json [--outro 32.75] [--bed 0.15]
  -> voice taken from the raw clip at the offsets in segments.json (from align_audio.py),
     edited track kept underneath at --bed (0.15 ≈ -16 dB) with a 0.8 s fade-in (no sudden music at the start),
     raw voice stops at --outro, outro audio plays at full level.

Then mux: make_video.py ... --audio mix.wav   (or ffmpeg -map 0:v -map 1:a)
Always print the measured levels and confirm voice is ≥ 15 dB above the bed.
"""
import argparse, json, subprocess, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('out')
ap.add_argument('--raw'); ap.add_argument('--segments'); ap.add_argument('--outro', type=float)
ap.add_argument('--bed', type=float, default=0.15); ap.add_argument('--lufs', type=float, default=-14)
a = ap.parse_args()
VOICE = 'highpass=f=90,afftdn=nf=-30,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=4,acompressor=threshold=-26dB:ratio=3:attack=8:release=180:makeup=5'
def run(*args): subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def rms(p, s, e):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(s), '-to', str(e), '-i', p, '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(b, np.float32); return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9) if len(x) else -180
D = dur(a.video)
if not a.raw:
    run('-i', a.video, '-vn', '-af', f'{VOICE},loudnorm=I={a.lufs}:TP=-1.5:LRA=9', '-ar', '48000', a.out)
else:
    segs = json.load(open(a.segments)); outro = a.outro or D
    parts, labels = [], []
    for i, s in enumerate(segs):
        ns, ne = s['new_start'], min(s['new_end'], outro)
        if ne - ns < 0.1: continue
        rs = ns + s['offset']; L = ne - ns
        parts.append(f"[0:a]aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,atrim=start={rs:.3f}:end={rs+L:.3f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.05,afade=t=out:st={max(0,L-0.12):.3f}:d=0.12,adelay={int(ns*1000)}|{int(ns*1000)}[v{i}]")
        labels.append(f'[v{i}]')
    fc = ';'.join(parts) + f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad=whole_dur={D}[v]"
    run('-i', a.raw, '-filter_complex', fc, '-map', '[v]', '-ac', '1', '/tmp/_voice.wav')
    run('-i', '/tmp/_voice.wav', '-af', VOICE, '/tmp/_voicep.wav')
    run('-i', a.video, '-vn', '-af', f"aresample=48000,volume={a.bed}:enable='lt(t,{outro})',afade=t=in:st=0:d=0.8", '-ac', '1', '/tmp/_bed.wav')
    run('-i', '/tmp/_voicep.wav', '-i', '/tmp/_bed.wav', '-filter_complex', f'[0:a][1:a]amix=inputs=2:normalize=0,loudnorm=I={a.lufs}:TP=-1.5:LRA=9', '-ar', '48000', a.out)
    v = rms('/tmp/_voicep.wav', 1, min(outro, D) - 0.5); b = rms('/tmp/_bed.wav', 1, min(outro, D) - 0.5)
    print(f'voice {v:.1f} dB  bed {b:.1f} dB  -> voice is {v-b:.1f} dB above the music')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.out, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
print([l.strip() for l in r.splitlines() if ' I:' in l][-1], '->', a.out)
