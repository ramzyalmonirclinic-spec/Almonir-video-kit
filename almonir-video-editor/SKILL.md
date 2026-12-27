---
name: almonir-video-editor
description: Edit Almonir (مجمع المنير الطبي) clinic videos in the house style — transcribe Arabic/English speech, add English typewriter + clear Arabic (فصحى) captions with green highlights and name/title pills, clean and raise the voice, keep music low, stop captions before the white outro; also Almonir brand identity (logo, fonts, colours, doctors' names) and Instagram doctor posts. Use for any Almonir reel, doctor video, ترجمة/كابشن/مونتاج فيديو المنير, رفع صوت الفيديو, or Almonir graphics.
---

# Almonir video editor (مونتاج فيديوهات المنير)

Everything needed is in this folder:

| Path | What it is |
|---|---|
| `brand/style.md` | **Read first.** Colours, fonts, logo use, layout, language, outro, contact info. |
| `brand/logo.png`, `brand/fonts/` | Official logo + «The Year of Handicrafts» (BrandFont) + Poppins for English. |
| `brand/bottom-strip-template.png` | Name/contact bottom bar design (only when asked). |
| `references/doctors.md` | Exact doctor names and titles. Never guess a name or title. |
| `templates/captions/overlay.html` | The caption overlay (EN typewriter line, Arabic words rising in, green highlight bars, green name pill + purple title pill, optional numbered checklist). |
| `templates/captions/cues.example.js` | Example cue file — copy it and edit per video. |
| `templates/instagram-posts/` | 3-post doctor set (welcome / portrait / services) + `shot.py` to export PNGs. |
| `scripts/transcribe.py` | faster-whisper transcription with word timestamps (uses `models/` if present). |
| `scripts/get_model.sh` | Downloads the Whisper model from the public GitHub repo Almonir-video-kit (branches `model-medium` / `model-small`). |
| `scripts/srt_import.py` | CapCut / ElevenLabs .srt or .vtt → the same transcript format. |
| `scripts/speech_segments.py` | Speech start/stop times with ffmpeg only (no transcription). |
| `scripts/align_audio.py` | Maps an edited (CapCut) video back to the raw clip: segments + offsets. |
| `scripts/find_outro.py` | Finds when the white outro starts. |
| `scripts/fix_audio.py` | Loud, clear voice; music ducked under speech; −14 LUFS. |
| `scripts/make_video.py` | QA sheet + transparent overlay render + final composite. |
| `scripts/render.py` | HTML → frames/MP4 renderer (used by make_video.py). |

Requirements: python3, ffmpeg, `pip install faster-whisper playwright pillow numpy --break-system-packages`,
`python3 -m playwright install chromium`. The folder may be read-only: work in a copy (e.g. `~/work/<video>/`).

## Workflow

1. **Look at the video.** `ffprobe` (duration, 1080×1920?, fps). Make a 12-frame contact sheet and view it:
   who is in it, where the empty space is (captions go above people), is there already a logo at the top,
   a bottom strip, a glass card, a white outro?
2. **Transcribe** — try in this order and move on as soon as one works:
   - **A. Local Whisper:** `python3 scripts/transcribe.py video.mp4 tr.json --lang ar` (installs
     faster-whisper and downloads the model from huggingface.co on first use). In many Claude sandboxes
     that download is blocked by the network allowlist. Then get the same model from the user's GitHub
     (GitHub is allowed): `bash scripts/get_model.sh medium` (or `small`), and run transcribe.py again —
     it uses `models/faster-whisper-<size>/` automatically. If GitHub access fails too, go to B.
   - **B. ElevenLabs connector** (if an ElevenLabs tool such as `creative_transcribe_audio` is available):
     transcribe the video's audio once (Arabic). It uses the user's credits: one call per video, never
     repeat it. Save the result as .srt/.txt; with .srt run `python3 scripts/srt_import.py x.srt tr.json`.
   - **C. CapCut captions from the user:** ask for CapCut auto-captions exported as SRT
     (Text → Auto captions → Arabic → Export captions → SRT), then `srt_import.py`.
   - **D. No tool at all:** `python3 scripts/speech_segments.py video.mp4` gives the speech chunks
     (start–end) from ffmpeg alone; ask the user for the spoken text or the key sentences and place one
     caption per chunk. Tell the user plainly which method you used.
   Notes: if speech mixes English, run A with `--lang en` too and combine by meaning. A `--prompt` with
   names helps spelling, but on quiet or music-heavy audio it can be echoed back as fake text; if the output
   repeats the prompt, rerun without it. Any method misspells names: take names/titles from
   `references/doctors.md` or ask the user.
3. **Write cues.js** (copy `templates/captions/cues.example.js`):
   - One cue per spoken phrase, `s`/`e` from the transcript segments/word times; ≤ 7 Arabic words per line.
   - `ar` = clear MSA (فصحى) rendering by meaning, not dialect; `*word*` = green highlight (2–3 key words max).
   - `en` = short natural English line (the small typewriter line).
   - The doctor's introduction uses `pills:["د. الاسم","اللقب"]` instead of `ar`.
   - Set `window.DURATION` = video length, `window.SHOW_LOGO=false` if the video already has the logo.
   - Outro: run `python3 scripts/find_outro.py video.mp4`; end the last cue ≈ outro − 0.2 s and set
     `window.END` ≈ outro − 0.55 s so captions are fully gone before the white screen.
4. **QA before rendering.** `python3 scripts/make_video.py video.mp4 cues.js out.mp4 --work w --stills-only`
   and view `w/qa.jpg`: text above faces, nothing clipped, highlights on the right words, correct name/title,
   no double logo. Fix and repeat.
5. **Audio.**
   - Only the final video: `python3 scripts/fix_audio.py video.mp4 mix.wav` (clarity EQ, light noise
     reduction, compression, −14 LUFS). This raises any music too.
   - The team's edit has music mixed under the voice **and** you have the raw clip (best):
     `python3 scripts/align_audio.py edited.mp4 raw.mp4 --out seg.json`, check the segments
     (score > 0.4; speech before the first segment is usually music-only intro), then
     `python3 scripts/fix_audio.py edited.mp4 mix.wav --raw raw.mp4 --segments seg.json --outro <outro>`.
     It prints how far the voice is above the music; aim for ≥ 15 dB. The bed fades in over 0.8 s so no
     music bursts at the very start, and the raw voice stops at the outro.
   - If the user also gives a raw clip with captions already written for it, re-time those cues with the
     same offsets: `new_time = raw_time − offset` per segment; drop cues for phrases that were cut.
6. **Render.** `python3 scripts/make_video.py video.mp4 cues.js out.mp4 --audio mix.wav --work w`
   (≈ 2–4 min for a 40 s reel). Check 3 frames of the result (intro, pills, last caption + outro) and
   loudness (`ffmpeg -i out.mp4 -af ebur128=framelog=quiet -f null -`, target ≈ −14 to −15 LUFS).
7. **Deliver** a descriptive file name (e.g. `almonir-welcome-dr-<name>-captions.mp4`) and tell the user in
   Arabic فصحى: what was done, any phrase that was unclear in the audio (so they can review the
   translation), and any name you could not confirm.

## Rules that came from the user's feedback
- On-screen Arabic is فصحى; the complex is «مجمع المنير الطبي»; English is small and secondary.
- Never place text on faces/bodies; use the space above people.
- Don't duplicate a logo or a title card that the edit already shows (mention it if they overlap in time).
- Captions must never run into the white outro.
- Voice must be loud and clear; music stays low under speech, no sudden music at the start.
- Ask for the exact name when the audio is unclear (e.g. «خالد الخبي» was misheard as «الخبز»).
- Keep the user's existing edit (cuts, bottom strip, glass card, outro) untouched unless asked.

## Doctor Instagram posts
Edit `templates/instagram-posts/posts.html` (doctor name, title, services, photo `doc.png` = a cut-out
portrait with transparent background, `logo.png` next to it, fonts folder next to it), then
`python3 templates/instagram-posts/shot.py path/to/posts.html` → post1/2/3.png (1080 wide).
