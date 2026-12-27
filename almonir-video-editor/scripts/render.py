#!/usr/bin/env python3
"""
Render a time-driven HTML animation to MP4 (or to still frames).

The page must expose:
    window.seek(t)          -> sets every style for time t (seconds). May return a Promise.
and optionally:
    window.COMP = {width, height, fps, duration}
    window.ready            -> a Promise (or async function) resolved when assets are loaded

The script sets window.__RENDER__ = true before the page loads, so the page can
disable its own preview loop / UI.

Examples
  # full render, with music
  python3 render.py page.html out.mp4 --audio music.wav
  # fast preview: half resolution, 15 fps
  python3 render.py page.html preview.mp4 --scale 0.5 --fps 15
  # QA stills at chosen times (writes PNGs + prints paths)
  python3 render.py page.html stills/ --stills 0.5,2,4.25,7
  # render a segment (for long films: render chunks in separate calls, then concat)
  python3 render.py page.html part1.mp4 --start 0 --end 20
  # motion blur: 4 sub-frames averaged per output frame
  python3 render.py page.html out.mp4 --subframes 4
  # transparent overlay for Premiere / Resolve / CapCut (page must not paint a background
  # when window.__ALPHA__ is true): .mov = ProRes 4444 with alpha, .webm = VP9 with alpha
  python3 render.py lower-third.html lower-third.mov --alpha
"""
import argparse
import os
import pathlib
import subprocess
import sys
import time

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright is missing: pip install playwright --break-system-packages && python3 -m playwright install chromium")


def parse():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", help="path to the HTML file")
    ap.add_argument("out", help="output .mp4 path, or a directory when --stills is used")
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--fps", type=float)
    ap.add_argument("--duration", type=float, help="seconds; defaults to window.COMP.duration")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, help="seconds; defaults to duration")
    ap.add_argument("--subframes", type=int, default=1, help="sub-frames averaged per frame for motion blur")
    ap.add_argument("--scale", type=float, default=1.0, help="0.5 = half-resolution preview")
    ap.add_argument("--audio", help="audio file to mux (padded/trimmed to the video length)")
    ap.add_argument("--audio-fade", type=float, default=0.8, help="fade-out seconds at the end of the audio")
    ap.add_argument("--crf", type=int, default=17)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--png", action="store_true", help="capture lossless PNG frames (slower; default is JPEG q95)")
    ap.add_argument("--stills", help="comma-separated times; writes PNGs into OUT directory instead of a video")
    ap.add_argument("--alpha", action="store_true",
                    help="transparent background; output .mov (ProRes 4444) or .webm (VP9 alpha)")
    ap.add_argument("--timeout", type=float, default=60, help="seconds to wait for the page to become ready")
    return ap.parse_args()


def main():
    a = parse()
    page_path = pathlib.Path(a.page).resolve()
    if not page_path.exists():
        sys.exit(f"not found: {page_path}")

    with sync_playwright() as p:
        largs = ["--disable-web-security", "--allow-file-access-from-files",
                 "--font-render-hinting=none", "--force-color-profile=srgb"]
        try:
            browser = p.chromium.launch(args=largs)
        except Exception:
            browser = p.chromium.launch(args=largs, channel="chrome")  # system Chrome fallback
        # temporary viewport; replaced once COMP is known
        ctx = browser.new_context(viewport={"width": a.width or 1080, "height": a.height or 1920},
                                  device_scale_factor=a.scale)
        page = ctx.new_page()
        page.add_init_script("window.__RENDER__ = true;" + ("window.__ALPHA__ = true;" if a.alpha else ""))
        if a.alpha:
            a.png = True
        logs = []
        page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}"))
        page.on("pageerror", lambda e: logs.append(f"[pageerror] {e}"))
        page.goto(page_path.as_uri(), wait_until="load", timeout=a.timeout * 1000)

        try:
            page.wait_for_function("typeof window.seek === 'function'", timeout=a.timeout * 1000)
        except Exception:
            print("\n".join(logs[-20:]))
            sys.exit("window.seek(t) was not found on the page")

        comp = page.evaluate("window.COMP || {}")
        width = a.width or comp.get("width") or 1080
        height = a.height or comp.get("height") or 1920
        fps = a.fps or comp.get("fps") or 30
        duration = a.duration or comp.get("duration")
        if not duration:
            sys.exit("no duration: set window.COMP.duration or pass --duration")
        page.set_viewport_size({"width": int(width), "height": int(height)})

        # fonts + optional user readiness hook
        page.evaluate("""async () => {
            if (document.fonts && document.fonts.ready) await document.fonts.ready;
            if (window.ready) { const r = typeof window.ready === 'function' ? window.ready() : window.ready; await r; }
        }""")
        bad = [l for l in logs if "pageerror" in l or "[error]" in l]
        if bad:
            print("page reported errors:\n  " + "\n  ".join(bad[:10]))

        seek_js = "async (t) => { await window.seek(t); }"
        shot_kw = {"type": "png"} if a.png else {"type": "jpeg", "quality": 95}
        if a.alpha:
            shot_kw["omit_background"] = True

        # ---------- stills mode ----------
        if a.stills:
            out_dir = pathlib.Path(a.out)
            out_dir.mkdir(parents=True, exist_ok=True)
            for s in a.stills.split(","):
                t = float(s)
                page.evaluate(seek_js, t)
                f = out_dir / f"still_{t:07.3f}.png"
                page.screenshot(path=str(f), type="png", omit_background=a.alpha)
                print(f)
            browser.close()
            return

        # ---------- video mode ----------
        end = min(a.end if a.end is not None else duration, duration)
        start = max(0.0, a.start)
        n_frames = int(round((end - start) * fps))
        sub = max(1, a.subframes)
        out_w, out_h = int(round(width * a.scale)), int(round(height * a.scale))
        out_w -= out_w % 2
        out_h -= out_h % 2

        cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "image2pipe", "-framerate", str(fps * sub), "-i", "-"]
        if a.audio:
            cmd += ["-ss", str(start), "-i", a.audio]
        vf = []
        if sub > 1:
            vf += [f"tmix=frames={sub}", f"select='not(mod(n+1\\,{sub}))'", f"setpts=N/({fps})/TB"]
        ext = pathlib.Path(a.out).suffix.lower()
        if a.alpha and ext not in (".mov", ".webm"):
            sys.exit("--alpha needs a .mov (ProRes 4444) or .webm (VP9) output; MP4/H.264 has no alpha")
        if a.alpha and ext == ".mov":
            vf += [f"scale={out_w}:{out_h}:flags=lanczos", "format=yuva444p10le"]
            cmd += ["-vf", ",".join(vf), "-r", str(fps), "-c:v", "prores_ks", "-profile:v", "4444",
                    "-pix_fmt", "yuva444p10le", "-vendor", "apl0"]
        elif a.alpha:
            vf += [f"scale={out_w}:{out_h}:flags=lanczos", "format=yuva420p"]
            cmd += ["-vf", ",".join(vf), "-r", str(fps), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                    "-b:v", "0", "-crf", "24", "-row-mt", "1", "-auto-alt-ref", "0"]
        else:
            vf += [f"scale={out_w}:{out_h}:flags=lanczos", "format=yuv420p"]
            cmd += ["-vf", ",".join(vf), "-r", str(fps),
                    "-c:v", "libx264", "-preset", a.preset, "-crf", str(a.crf),
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        if a.audio:
            seg = end - start
            af = ["apad"]
            if a.audio_fade > 0 and seg > a.audio_fade:
                af.append(f"afade=t=out:st={seg - a.audio_fade:.3f}:d={a.audio_fade}")
            acodec = ["-c:a", "libopus"] if (a.alpha and ext == ".webm") else (["-c:a", "pcm_s16le"] if a.alpha else ["-c:a", "aac", "-b:a", "192k"])
            cmd += ["-af", ",".join(af)] + acodec + ["-shortest"]
        cmd.append(a.out)
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

        t0 = time.time()
        last_pct = -1
        for i in range(n_frames):
            for k in range(sub):
                # sub-frames are spread across the frame interval, centred on the frame time
                off = ((k + 0.5) / sub - 0.5) / fps if sub > 1 else 0.0
                t = start + i / fps + off
                page.evaluate(seek_js, max(0.0, min(t, duration)))
                ff.stdin.write(page.screenshot(**shot_kw))
            pct = int(100 * (i + 1) / n_frames)
            if pct // 10 != last_pct // 10:
                last_pct = pct
                el = time.time() - t0
                eta = el / (i + 1) * (n_frames - i - 1)
                print(f"  {pct:3d}%  frame {i + 1}/{n_frames}  elapsed {el:5.1f}s  eta {eta:5.1f}s", flush=True)
        ff.stdin.close()
        rc = ff.wait()
        browser.close()
        if rc != 0:
            sys.exit(f"ffmpeg failed with code {rc}")
        size = os.path.getsize(a.out) / 1e6
        print(f"done: {a.out}  {out_w}x{out_h}  {fps}fps  {end - start:.2f}s  {size:.1f} MB  in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
