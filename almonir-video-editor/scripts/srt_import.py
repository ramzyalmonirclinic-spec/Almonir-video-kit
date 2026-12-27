#!/usr/bin/env python3
"""Turn subtitles into the same tr.json format transcribe.py writes.

Sources: CapCut auto-captions exported as .srt (Text → Auto captions → Export captions → SRT),
ElevenLabs transcription saved as .srt/.vtt, or any .srt/.vtt file.

  python3 srt_import.py captions.srt tr.json [--offset 0.0]

--offset shifts every time (use when the subtitles were made on a different cut of the video).
"""
import argparse, json, re
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--offset', type=float, default=0)
a = ap.parse_args()
txt = open(a.src, encoding='utf-8-sig').read().replace('\r', '')
ts = r'(\d+):(\d\d):(\d\d)[,.](\d{1,3})'
def sec(h, m, s, ms): return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, '0')) / 1000
out = []
for block in re.split(r'\n\s*\n', txt):
    m = re.search(ts + r'\s*-->\s*' + ts, block)
    if not m: continue
    s, e = sec(*m.groups()[:4]) + a.offset, sec(*m.groups()[4:]) + a.offset
    text = ' '.join(l.strip() for l in block[m.end():].split('\n') if l.strip())
    text = re.sub(r'<[^>]+>', '', text)
    if text: out.append({'s': round(s, 2), 'e': round(e, 2), 'text': text, 'words': []}); print(f'{s:6.2f}-{e:6.2f}  {text}')
json.dump(out, open(a.out, 'w'), ensure_ascii=False, indent=1)
print(len(out), 'lines ->', a.out)
