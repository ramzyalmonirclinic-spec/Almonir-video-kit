# Almonir video kit — مونتاج فيديوهات مجمع المنير الطبي

Everything a Claude session needs to edit Almonir videos in the house style: brand identity (logo,
fonts, colours, doctors' names), caption template (small English typewriter line + clear Arabic فصحى
with green highlights + green name / purple title pills), transcription, audio clean-up (loud clear
voice, music low under it), outro detection and render scripts.

## Use it
1. Open a new Claude chat (code execution on — no GitHub login needed, this repo is public).
2. Paste everything below the line in [`SETUP-PROMPT.md`](SETUP-PROMPT.md) and attach the video.

Or add `almonir-video-editor/` as a skill and read its `SKILL.md`.

## Whisper model
Speech-to-text models live on separate branches so a normal clone stays small:
`model-medium` (≈1.5 GB, best for Arabic) · `model-small` (≈0.5 GB, faster).
`bash almonir-video-editor/scripts/get_model.sh medium` downloads one into `almonir-video-editor/models/`.
Model files: Systran/faster-whisper (MIT), converted from OpenAI Whisper (MIT).
