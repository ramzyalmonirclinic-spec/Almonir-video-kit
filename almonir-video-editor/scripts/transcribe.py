#!/usr/bin/env python3
"""Transcribe a video/audio file (Arabic by default) with word timestamps.

  python3 transcribe.py input.mp4 out.json [--lang ar|en] [--model medium] [--prompt "أسماء الأطباء ..."]

Writes out.json ([{s,e,text,words:[[s,e,w],...]}]) and prints "start-end text" lines.
Notes
- Decodes with ffmpeg + numpy (avoids a PyAV incompatibility in some faster-whisper builds).
- Mixed Arabic/English speech: run once with --lang ar and once with --lang en and combine by meaning.
- A prompt with names helps spelling, but on quiet/music-heavy audio it can be copied into the output
  (hallucination). If the text repeats the prompt, run again without it.
- Quiet audio is normalised to peak 0.9 before transcription.
"""
import argparse, json, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--lang', default='ar'); ap.add_argument('--model', default='medium')
ap.add_argument('--prompt', default=None); ap.add_argument('--no-vad', action='store_true')
a = ap.parse_args()
FALLBACK = ('\nLocal transcription is not available here. Use a fallback from SKILL.md step 2:\n'
            '  B) ElevenLabs connector: creative_transcribe_audio on the video, save the text/SRT, then srt_import.py\n'
            '  C) Ask the user for CapCut auto-captions exported as .srt, then srt_import.py\n'
            '  D) speech_segments.py for timings + text from the user')
try:
    from faster_whisper import WhisperModel
except ImportError:
    r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'faster-whisper', '--break-system-packages'])
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('could not install faster-whisper.' + FALLBACK)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).copy()
if np.abs(x).max() > 0: x = x / np.abs(x).max() * 0.9
import os
_local = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', f'faster-whisper-{a.model}')
model_ref = os.environ.get('WHISPER_MODEL_DIR') or (_local if os.path.isfile(os.path.join(_local, 'model.bin')) else a.model)
print('model:', model_ref, file=sys.stderr)
try:
    m = WhisperModel(model_ref, compute_type='int8')   # downloads the model from huggingface.co on first use
except Exception as ex:
    sys.exit(f'could not load the Whisper model ({type(ex).__name__}: {str(ex)[:200]}).\n'
             'Usually the sandbox blocks huggingface.co downloads. Get the model from GitHub instead: bash scripts/get_model.sh medium' + FALLBACK)
segs, _ = m.transcribe(x, language=a.lang, word_timestamps=True, vad_filter=not a.no_vad, initial_prompt=a.prompt)
out = []
for s in segs:
    out.append({'s': round(s.start, 2), 'e': round(s.end, 2), 'text': s.text.strip(),
                'words': [[round(w.start, 2), round(w.end, 2), w.word] for w in (s.words or [])]})
    print(f'{s.start:6.2f}-{s.end:6.2f}  {s.text.strip()}')
json.dump(out, open(a.out, 'w'), ensure_ascii=False, indent=1)
