# OMC lectures — rules for AI assistants

Animated maths lectures for the OMC maths club, built with **Manim Community + manim-slides** and shown
from one offline HTML file on a **touch-only smartboard**. The presenter talks live; there is no narration.
The presenter does not write code: assistants write, render and check everything, and show rendered
frames or videos when a visual choice has to be made.

Two assistants work in this folder: Claude (Claude Code) builds the lectures, and GPT Astra (Codex) is
asked for second opinions. Don't overwrite or reformat each other's work outside what you were asked to do.

## Files

| Path | Role |
|---|---|
| `style.py` | Palette, defaults, `fit_content`, automatic corner logo. Every lecture starts with `from style import *`. |
| `sigma.py` | Sigma, the mascot (poses, looks, bubbles). |
| `ders1.py` | Lecture 1 "Sonsuz Toplamlar"; one `Slide` scene per act (`Acilis`, `Zenon`, …). |
| `plans/ders1_sonsuz_toplamlar.md` | The click-by-click plan for lecture 1 (a guide, not a contract). |
| `build.py` | Render at 1440p60 under a memory cap and export `build/<lecture>.html`. |
| `assets/` | Logo, Twemoji (CC BY 4.0). |

Build: `.venv/bin/python build.py ders1.py Acilis Zenon` · quick check: `.venv/bin/manim render -ql ders1.py Zenon`

## Visual style

- Palette "Two blues" (`style.py`): cream paper `#f4efe4` background, ink `#1f1c19` for text and lines,
  light blue `#b9cbe6` = already explained, cobalt `#1f4fd6` = look here now.
  Colour carries meaning: **exactly one thing is cobalt at a time**; when attention moves on it settles to light blue or ink.
- Plain cream background, no texture. Small muted OMC logo bottom-right on every slide (automatic). Keep that corner empty.
- Maths in classic LaTeX (Computer Modern). **Almost no words on screen**; any unavoidable word is **Turkish**.
- 3Blue1Brown feel: clean, calm, smooth motion, visual continuity (a term transforms into the thing it
  describes instead of new things fading in). One or two "wow" moments per lecture; calm around them.

## Teaching structure

- Inspired by Ali Nesin: **question → the room argues → reveal**. Each act opens with the question; that
  slide ends on a gentle looping pulse so it breathes while people talk. Answers come last.
- Reveal one idea per click. Lecture 1 is 30–40 minutes for mostly beginners; order and pacing may be
  changed whenever it is better for the audience.

## Animation rules

- **One focus at a time.** Several things moving in different places is hard to read. Settle the previous
  thing → point at the next (turn it cobalt) → transform it.
- **Never swap one shape for another in a single frame.** Let motion carry every change
  (e.g. the remaining-distance bar shrinks as the runner eats into it).
- Write equations with `Write`. After `Write`, set the stroke width back to 0 if a later scene recreates the object.
- Slide changes in the HTML are instant cuts, so each slide's video must continue the previous one exactly.
  Between unconnected acts, design a short transition that uses something from the outgoing act.
- No camera zoom in Zeno (removed at the presenter's request).

## Layout rules

- Centre the whole composition; no edge-pinned layouts or lone off-centre objects.
- Labels readable from the back of a classroom (fractions use `\frac`, scaled ~1.1).
- Keep ~0.8 units from the frame edges and clear of the control pad on the left: finish layouts with `fit_content()`.
- Typography: `\ldots\hspace{-0.16em}?`; after `=` write `{?}`.

## Sigma (the mascot)

Cobalt bold serif Σ with plain white eyes on top and curved brows. It behaves like 3b1b's pi creatures:
- **Calm (`sakin`) and watching by default**; a short reaction right after a maths beat lands (hold ~0.8 s), then back to calm.
- Eyes lead: `look()` before `follow()`; `stop_following()` before any `change_pose()`. Nothing on Sigma ever fades.
- Bubbles hold maths (words only when the presenter asks). Sigma's belief at a question is often wrong
  or unsure, so the room argues with it. Sigma never competes with the cobalt focus term; never mirror Sigma.
- Sigma's origin is the bottom middle of the Σ; poses never make it jump.

## Characters

Achilles and the tortoise are **simple emojis** (Twemoji: 🏃 facing right, 🐢 mirrored), in their own colours.
They pop in with `FadeIn(scale=0.6)` (never `Create`), and stand on the number line by their grounded foot.
Credit "Emoji: Twemoji, CC BY 4.0" on the closing slide.

## Hand drawings from the presenter (Mathboard)

The presenter can draw small accents in their own app, Mathboard: arrows, circles, underlines,
check marks, scribbles. Ask for one whenever a slide would be warmer or clearer with it. Ask in chat,
in this shape:

> Can you draw **<what, how big relative to what, which direction, any detail that matters>** in Mathboard?
> Put it on a new board named `omc:<name>`, then menu → *Export backup of all boards*. Tell me when it's done.

Then, in the lecture: `from drawing import mathboard_drawing, draw_like_hand`,
`art = mathboard_drawing("<name>", height=…)`, and `self.play(draw_like_hand(art))` (replays the strokes
in the order they were drawn). Notes:
- `drawing.py` reads the newest `~/Downloads/mathboard-backup-*.json` that has the board and copies it to
  `drawings/<name>.json`; delete that copy to pick up a redrawn version. Board names match with or without
  a space after `omc:`. Small stray marks far from the drawing are dropped automatically.
- Strokes come out in one palette colour (default ink). They are drawn as plain round pen lines, without
  Mathboard's smoothing and tapering, so keep hand drawings to simple accents; characters are emojis.
- Never read Mathboard's own storage; only the exported backup.

## Technical rules (learned the hard way)

- **Memory: never render 4K uncapped.** This machine has 14 GB RAM; an uncapped 4K render crashed the
  desktop. `build.py` runs manim under `systemd-run --user --scope -p MemoryMax=4G`; do the same.
- Strokes don't scale with camera zoom; labels need `set_z_index(2)` so shapes don't bury them.
- `manim.cfg` sets crf 12 for sharpness; final renders are 1440p60 (`-qp`).
- `build.py` adds the touch controls (tap right = next, left = back, swipes, a faint control pad with replay,
  fullscreen and "3/8" counter). Don't add slide transition effects.

## Giving feedback (for second opinions)

Be concrete: name the moment (timestamp/slide) and the element, what's wrong, and how to change it, in
terms of the rules above. If a suggestion breaks one of these rules, say so and explain why it is worth it.
