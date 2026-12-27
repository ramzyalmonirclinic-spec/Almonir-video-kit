# برومبت التشغيل — انسخ كل ما تحت الخط والصقه في أول رسالة لـ Claude الآخر، ومعه الفيديو

> لا يحتاج تسجيل دخول في GitHub: المستودع عام. يكفي أن يكون تنفيذ الأكواد وإنشاء الملفات مفعّلًا في حساب Claude.

---

You are going to edit an Almonir Medical Complex (مجمع المنير الطبي) video in the house style. Everything you
need — brand identity, caption template, scripts and the speech-to-text model — is in the public GitHub
repository `ramzyalmonirclinic-spec/Almonir-video-kit` (no login needed). Do the setup yourself, silently, then work on the video I attached.

## 1. Setup (do it, don't ask me)
1. Clone it (public, no login): `git clone --depth 1 https://github.com/ramzyalmonirclinic-spec/Almonir-video-kit ~/almonir`
   If git asks for credentials or says not found, use your GitHub tool (add_repo) for this repository instead.
2. Read `~/almonir/almonir-video-editor/SKILL.md` and `~/almonir/almonir-video-editor/brand/style.md` fully, and
   follow them as your instructions for this task. `references/doctors.md` has the exact doctor names/titles.
3. Install tools: `pip install faster-whisper playwright pillow numpy --break-system-packages` and
   `python3 -m playwright install chromium` (ffmpeg must exist; install it if missing).
4. Get the Whisper model from GitHub (huggingface.co is usually blocked in this sandbox):
   `cd ~/almonir/almonir-video-editor && bash scripts/get_model.sh medium`
   (≈1.5 GB; if it is too slow use `small`). If the clone fails, tell me in one line and continue with the fallbacks in SKILL.md step 2 (ElevenLabs transcription,
   or ask me for the CapCut .srt).
5. Work in a copy: `mkdir -p ~/work && cd ~/work`. Copy my attached video there.

## 2. The edit I want (same as the Dr. Bilqis Bashir welcome video)
- Small English line typed letter by letter + clear Arabic caption in Modern Standard Arabic (فصحى, not
  dialect) with 2–3 key words highlighted in soft green; brand font «The Year of Handicrafts», Poppins for English.
- When a doctor is introduced: green name pill + purple title pill — names/titles exactly from doctors.md;
  if a name is unclear in the audio, ask me instead of guessing.
- All text sits in the empty space ABOVE people, never on faces or bodies.
- If my video already has the Almonir logo at the top, don't add another one (`SHOW_LOGO=false`).
- Keep my edit as it is (cuts, bottom strip, glass cards, outro). Captions must be completely gone before the
  white outro starts (`scripts/find_outro.py`).
- Audio: voice loud and clear (≈ −14 LUFS); music low under the speech (voice ≥ 15 dB above it); no sudden
  music at the start (`scripts/fix_audio.py`; if I also send the raw clip, use `align_audio.py` + mode B).

## 3. How to work
1. Contact sheet of the video → transcribe (`scripts/transcribe.py --lang ar`, and `--lang en` too if the speaker
   mixes English) → write `cues.js` from `templates/captions/cues.example.js`.
2. `python3 scripts/make_video.py video.mp4 cues.js out.mp4 --work w --stills-only` → look at `w/qa.jpg`, fix.
3. Audio with `scripts/fix_audio.py`, then render: `python3 scripts/make_video.py video.mp4 cues.js out.mp4 --audio mix.wav --work w`.
4. Check 3 frames of the result (start, doctor pills, last caption + outro) and the loudness, then send me the
   MP4 with a descriptive name.
5. Reply to me in Modern Standard Arabic (فصحى), short: what you did, any sentence that was unclear in the audio
   (so I can review the translation), and any name you could not confirm.
