# هوية مجمع المنير الطبي — Almonir brand identity (for video, posts and graphics)

## Name, slogan, contact
- On screen the complex is «مجمع المنير الطبي» (logo wordmark: «المنير كلينك» / ALMONIR CLINIC).
- Slogan: «رعاية طبية آمنة.. من القلب».
- WhatsApp / bookings: 053 846 6547 · Unified number: 920 017 154 · Website: almonirclinc.com
- Address: مكة – الشرائع – شارع الفردوس، بجانب مطاعم المضياف العربي.
- CTA wording: «تواصلوا معنا» via WhatsApp or the unified number (not "book from the app/phone").

## Colours (sampled from the logo)
- Green #05964d — the person's NAME pill, highlighted words, heartbeat line. Keep it soft, never fluorescent.
- Purple #8e3e87 — specialty / title pill, English caption text tint (#6e2f69), caret.
- Text ink #1d1d1f on a soft white glow; white cards. Nothing else saturated.

## Fonts (in brand/fonts)
- Arabic: «The Year of Handicrafts» → `BrandFont` 400/500/600/700/900. Names 700, titles 600, headlines/captions 900.
  It has NO Latin glyphs → English always in Poppins 500/600 (woff2 included). Fallback Cairo.
- Headlines look better with kashida (ــ), e.g. «نـائب أول أشـعـة تـشـخـيـصـيـة».

## Logo
- brand/logo.png (transparent, cropped). Top-centre, ~290 px wide on 1080×1920, top ≈ 52 px.
- If the edited video already has the logo at the top, do NOT add a second one (cues.js: SHOW_LOGO=false).

## Layout rules for 9:16 reels (1080×1920)
- Captions and cards live in the EMPTY space ABOVE people (usually the ceiling/wall), never on faces or bodies.
- Bottom strip template: brand/bottom-strip-template.png (name/contact bar, rows ≥ 2400 of a 2295×4080 design,
  scaled to 1080 wide) — add only when asked; the team's CapCut edits usually already have it.
- Safe margins 5%; nothing important in the right 130 px (platform buttons).
- Motion: ease-out cubic-bezier(.22,1,.36,1), no bounce/overshoot/glitch; soft wipes or straight cuts.

## Language
- On-screen text in Modern Standard Arabic (فصحى), never Egyptian colloquial — even when the speaker uses dialect
  or mixes English. Translate by meaning, keep it short (≤ 7 words per line).
- Address women in the feminine (أهلاً بكِ، طبيبكِ) when the speaker addresses a woman.
- Names and titles exactly as given (see references/doctors.md).

## Ending
- Every Almonir video ends with the standard outro clip (departments screen + contact/insurers screen).
  Captions must be fully gone before the outro starts; never put a separate contact card before it.

## Voice-over (if a VO is needed)
- ElevenLabs female voice, MSA with correct tashkeel, calm, not fast; no Hijazi dialect. Spend credits carefully:
  one take, no unnecessary regenerations.
