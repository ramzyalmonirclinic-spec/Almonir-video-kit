// ===== Edit per video =====
// DURATION   = full length of the source video in seconds (ffprobe).
// SHOW_LOGO  = false when the edited video already carries the Almonir logo at the top.
// END        = time (s) the captions finish fading out: ~0.5 s before the white outro starts.
// Each cue: s/e = start/end seconds ON THE VIDEO BEING CAPTIONED.
//   en  = small English line (typewriter).   ar = clear Arabic (فصحى) line; wrap a word in *…* to highlight it green.
//   pills = [name, title]  -> green name pill + purple title pill (use for the doctor's introduction).
//   pillsEnd = [name]      -> green pill after the Arabic line (e.g. closing CTA).
//   badge = "١".."٤" (numbered circle) or short text, item = index into CHECK (optional checklist).
window.DURATION = 37.10;
window.SHOW_LOGO = false;
window.CUES = [
  {s:0.20, e:5.00, en:"Today we came to welcome Dr. Bilqis Bashir", ar:"جئنا اليوم لنرحّب بالدكتورة *بلقيس* *بشير*"},
  {s:5.06, e:10.66, en:"Welcome to our complex, Almonir Clinic", ar:"أهلاً بكِ في *مجمع* *المنير* *الطبي*"},
  {s:14.65, e:19.15, en:"Dr. Bilqis Bashir — Senior Specialist, Diagnostic Radiology", pills:["د. بلقيس بشير","نائب أول أشعة تشخيصية"]},
  {s:29.60, e:32.55, en:"alongside Dr. Khalid Al-Khabi in the Radiology Department", ar:"إلى جانب الدكتور *خالد* *الخبي* في *قسم* *الأشعة*"},
];
// Optional checklist strip (leave empty when not needed)
window.CHECK = [];              // e.g. ["الدماغ","القلب","الأعضاء"]
window.CHECK_RANGE = [999, 1000];
window.END = 32.2;
