"""Render a lecture and export it as one self-contained, offline HTML file for the smartboard.

Usage:  .venv/bin/python build.py ders1.py
        .venv/bin/python build.py sonsuz_toplamlar.py GeometricSeries [MoreScenes ...]
Output: build/<lecture>.html  (copy this single file to a USB stick)

Touch:
  tap right 70% = next, tap left 30% = back; swipe left = next, swipe right = back.
  Every change is an instant cut and the new slide's animation starts at once, so slides flow seamlessly.
  Swipe repeatedly to skip several slides.
  Control pad on the left edge (faint until touched): back, next, replay this slide, fullscreen, and the slide number (3/5) underneath.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
BIN = ROOT / ".venv" / "bin"
RENDER_MEMORY_MAX = "4G"

TOUCH_NAV = """
<style>
  #touch-nav { position: fixed; inset: 0; z-index: 50; touch-action: none; }
  #pad {
    position: fixed; left: 16px; top: 50%; transform: translateY(-50%); z-index: 60;
    display: flex; flex-direction: column; align-items: center; gap: 10px;
    padding: 10px; border-radius: 22px; background: rgba(31, 28, 25, 0.05);
    opacity: 0.3; transition: opacity 0.4s; touch-action: none; user-select: none;
  }
  #pad.awake { opacity: 0.9; }
  #pad button {
    width: 64px; height: 64px; border: none; border-radius: 16px; padding: 0;
    background: rgba(31, 28, 25, 0.08); color: #1f1c19;
    display: grid; place-items: center;
  }
  #pad button:active { background: rgba(31, 79, 214, 0.25); }
  #pad svg { width: 30px; height: 30px; fill: none; stroke: currentColor; stroke-width: 2.4;
             stroke-linecap: round; stroke-linejoin: round; }
  #pad-count { font: 600 16px/1 sans-serif; color: #1f1c19; white-space: nowrap;
               font-variant-numeric: tabular-nums; padding: 2px 0 4px; }
</style>
<div id="touch-nav" aria-label="Tap or swipe to change slide"></div>
<div id="pad" role="toolbar" aria-label="Slide controls">
  <button id="pad-prev" aria-label="Previous slide"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
  <button id="pad-next" aria-label="Next slide"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
  <button id="pad-replay" aria-label="Replay this slide's animation"><svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v5h5"/></svg></button>
  <button id="pad-fs" aria-label="Toggle fullscreen"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/></svg></button>
  <div id="pad-count" role="img" aria-live="polite"></div>
</div>
<script>
  (() => {
    // A single early tap lets the current motion land. A second tap skips immediately.
    const currentVideo = () => document.querySelector('.reveal .backgrounds .slide-background.present video');
    let pending = null;
    function cancelAdvance() {
      if (pending) pending.removeEventListener('ended', finish);
      pending = null;
    }
    function finish() {
      const same = pending === currentVideo();
      cancelAdvance();
      if (same) Reveal.next();
    }
    function advance() {
      const video = currentVideo();
      if (video && !video.loop && !video.ended && !video.paused && pending !== video) {
        cancelAdvance();
        pending = video;
        video.addEventListener('ended', finish);
        return;
      }
      cancelAdvance();
      Reveal.next();
    }
    Reveal.on('slidechanged', cancelAdvance);
    Reveal.on('ready', () => {
      for (const video of document.querySelectorAll('.reveal .backgrounds video')) {
        video.preload = 'auto';
      }
    });
    const nav = document.getElementById('touch-nav');
    const SWIPE = 60;   // px of horizontal travel that counts as a swipe rather than a tap
    let x0 = null, y0 = null;

    nav.addEventListener('pointerdown', (e) => {
      x0 = e.clientX; y0 = e.clientY;
      try { nav.setPointerCapture(e.pointerId); } catch (_) { /* fine without capture */ }
    });
    nav.addEventListener('pointerup', (e) => {
      if (x0 === null) return;
      const dx = e.clientX - x0, dy = e.clientY - y0;
      x0 = null;
      if (Math.abs(dx) >= SWIPE && Math.abs(dx) > Math.abs(dy)) {
        dx < 0 ? advance() : Reveal.prev();        // swipe left = next, swipe right = back
      } else if (Math.abs(dx) < SWIPE && Math.abs(dy) < SWIPE) {
        e.clientX < innerWidth * 0.3 ? Reveal.prev() : advance();   // tap
      }
    });
    nav.addEventListener('pointercancel', () => { x0 = null; });

    // Control pad: faint until touched, then fully visible for a few seconds.
    const pad = document.getElementById('pad');
    let sleepTimer;
    const wake = () => { pad.classList.add('awake'); clearTimeout(sleepTimer);
                         sleepTimer = setTimeout(() => pad.classList.remove('awake'), 2500); };
    const on = (id, fn) => document.getElementById(id).addEventListener('pointerup', (e) => { e.stopPropagation(); fn(); });
    pad.addEventListener('pointerdown', (e) => { e.stopPropagation(); wake(); });

    on('pad-prev', () => Reveal.prev());
    on('pad-next', advance);
    on('pad-replay', () => {
      cancelAdvance();
      const v = currentVideo();
      if (v) { v.currentTime = 0; v.play().catch(() => {}); }
    });
    on('pad-fs', () => document.fullscreenElement ? document.exitFullscreen()
                                                  : document.documentElement.requestFullscreen());

    const count = document.getElementById('pad-count');
    const update = () => {
      const i = Reveal.getState().indexh + 1, n = Reveal.getTotalSlides();
      count.textContent = `${i}/${n}`;
      count.setAttribute('aria-label', `Slide ${i} of ${n}`);
    };
    Reveal.on('slidechanged', update);
    Reveal.isReady() ? update() : Reveal.on('ready', update);
  })();
</script>
"""


DERS1_SCENES = ("Acilis", "Zenon", "Devam")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    source, scenes = sys.argv[1], sys.argv[2:]
    if not scenes and Path(source).name == "ders1.py":
        scenes = DERS1_SCENES
    if not scenes:
        sys.exit(__doc__)

    # 1440p60. Run inside a memory cap: an uncapped 4K render once exhausted RAM and crashed the desktop session.
    subprocess.run(
        ["systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={RENDER_MEMORY_MAX}",
         BIN / "manim", "render", "-qp", source, *scenes],
        cwd=ROOT,
        check=True,
    )
    export(source, scenes)


def export(source, scenes):
    out = ROOT / "build" / (Path(source).stem + ".html")
    out.parent.mkdir(exist_ok=True)
    subprocess.run(
        [
            BIN / "manim-slides", "convert", *scenes, out, "--to", "html",
            "-c", "one_file=true", "-c", "offline=true",
            "-c", f"title={Path(source).stem}", "-c", "margin=0",
            "-c", "background_color=#f4efe4", "-c", "reveal_theme=white",
            "-c", "touch=false",  # our own touch handler below does taps and swipes
        ],
        cwd=ROOT,
        check=True,
    )

    # The inlined reveal.js code contains "</body>" inside strings, so attach to the last one.
    head, sep, tail = out.read_text().rpartition("</body>")
    if not sep:
        sys.exit("Unexpected HTML from manim-slides: no </body> to attach touch controls to.")
    out.write_text(head + TOUCH_NAV + sep + tail)
    print(f"Built {out} ({out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
