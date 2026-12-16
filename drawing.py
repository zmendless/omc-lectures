"""Hand drawings from the Mathboard app, replayed on a slide in the order they were drawn.

How a drawing gets here (the presenter does steps 1-2, no code):
  1. In Mathboard, draw it on a board named  "omc: <name>"  (e.g. "omc: arrow").
  2. Menu -> "Export backup of all boards". The file lands in ~/Downloads.
  3. In a lecture:   art = mathboard_drawing("arrow", height=2)
                     self.play(draw_like_hand(art))

The first time a drawing is used, its strokes are copied into drawings/<name>.json in this
project, so the lecture keeps rendering after Downloads is cleaned out. Delete that file to
pick up a redrawn version from a newer backup.

Only pen and shape strokes are used. Highlighter, invert-pen strokes, typeset maths, graphs,
notes and pictures are skipped (and listed when that happens). Everything is recoloured to one
palette colour so the colour rules of style.py still hold.
"""
import json
import re
from pathlib import Path

import numpy as np

from style import *

HERE = Path(__file__).resolve().parent
DRAWINGS = HERE / "drawings"
DOWNLOADS = Path.home() / "Downloads"
BOARD_PREFIX = "omc: "

# Manim's stroke_width 1 is 1/100 of a scene unit wide.
_STROKE_UNIT = 0.01


def _slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "drawing"


def _finite(*xs):
    return all(isinstance(x, (int, float)) and np.isfinite(x) for x in xs)


def _from_backups(name):
    """Strokes of board "omc: <name>" from the newest Mathboard backup that has it."""
    norm = lambda s: re.sub(r"\s+", "", s).lower()      # "omc: running" and "omc:running" both match
    wanted = norm(BOARD_PREFIX + name)
    for path in sorted(DOWNLOADS.glob("mathboard-backup-*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            data = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict) or data.get("app") != "whiteboard" or not isinstance(data.get("boards"), list):
            continue
        for b in data["boards"]:
            meta = b.get("meta") if isinstance(b, dict) else None
            if isinstance(meta, dict) and norm(str(meta.get("name", ""))) == wanted:
                strokes = b.get("strokes")
                if isinstance(strokes, list):
                    return strokes, path
    return None, None


def load_strokes(name):
    """Saved strokes for a drawing: the project copy, else the newest backup (then copied in)."""
    cached = DRAWINGS / f"{_slug(name)}.json"
    if cached.exists():
        return json.loads(cached.read_text())["strokes"]
    strokes, source = _from_backups(name)
    if strokes is None:
        raise FileNotFoundError(
            f'No drawing "{name}". Draw it in Mathboard on a board named "{BOARD_PREFIX}{name}", '
            f"then choose Export backup of all boards (it goes to {DOWNLOADS})."
        )
    DRAWINGS.mkdir(exist_ok=True)
    cached.write_text(json.dumps({"board": BOARD_PREFIX + name, "from": source.name, "strokes": strokes}))
    return strokes


def _paths(o):
    """Board-space point lists (x right, y down) and the drawn width of one saved stroke, or None."""
    if not isinstance(o, dict) or o.get("k") not in ("i", "s"):
        return None, f"{o.get('k', '?') if isinstance(o, dict) else '?'}-item"
    if o.get("h") == 1:
        return None, "highlighter"
    if o.get("c") == "invert":
        return None, "invert pen"
    w, z = o.get("w"), o.get("z")
    if not _finite(w, z) or not (0 < w <= 5000) or not (0.01 <= z <= 100):
        return None, "damaged"
    width = w / z                                   # pen size is in screen px at the zoom it was drawn
    if o["k"] == "i":
        p = o.get("p")
        if not isinstance(p, list) or len(p) < 3 or not all(_finite(v) for v in p):
            return None, "damaged"
        pts = np.array(p[: len(p) // 3 * 3], float).reshape(-1, 3)[:, :2]
        return [(pts, False)], width
    paths = []
    for g in o.get("g") or []:
        p = g.get("p") if isinstance(g, dict) else None
        if not isinstance(p, list) or len(p) < 4 or not all(_finite(v) for v in p):
            return None, "damaged"
        paths.append((np.array(p[: len(p) // 2 * 2], float).reshape(-1, 2), g.get("c") == 1))
    return (paths, width) if paths else (None, "damaged")


def _curve(pts, closed, smooth):
    pts = np.column_stack([pts, np.zeros(len(pts))])
    keep = [0] + [i for i in range(1, len(pts)) if np.linalg.norm(pts[i] - pts[i - 1]) > 1e-6]
    pts = pts[keep]
    if closed and len(pts) > 2:
        pts = np.vstack([pts, pts[:1]])
    m = VMobject()
    if len(pts) == 1:                                 # a dot: a tiny segment so it still shows
        pts = np.vstack([pts, pts + [0.5, 0, 0]])
    if smooth and len(pts) > 2:
        m.set_points_smoothly(pts)
    else:
        m.set_points_as_corners(pts)
    return m


def mathboard_drawing(name, height=None, width=None, color=INK):
    """The drawing as a VGroup of strokes (in drawing order), sized to `height` or `width`.

    Pen thickness scales with the drawing, so a small copy has proportionally thin lines.
    """
    strokes, widths, skipped = [], [], {}
    for o in load_strokes(name):
        paths, w = _paths(o)
        if paths is None:
            skipped[w] = skipped.get(w, 0) + 1
            continue
        smooth = o["k"] == "i"                        # snapped shapes keep their sharp corners
        strokes.append(VGroup(*[_curve(p, c, smooth) for p, c in paths]))
        widths.append(w)
    if skipped:
        print(f'drawing "{name}": skipped ' + ", ".join(f"{n} {k}" for k, n in skipped.items()))
    if not strokes:
        raise ValueError(f'Drawing "{name}" has no pen strokes to use.')

    strokes, widths = _drop_stray(strokes, widths, name)
    art = VGroup(*strokes)
    art.flip(RIGHT)                                  # board y points down, Manim y points up
    if height is None and width is None:
        height = 3.0
    scale = height / art.height if height is not None and art.height > 0 else width / art.width
    if height is not None and width is not None:
        scale = min(height / max(art.height, 1e-9), width / max(art.width, 1e-9))
    art.scale(scale).move_to(ORIGIN)
    for s, w in zip(art, widths):
        s.set_stroke(color=color, width=w * scale / _STROKE_UNIT, opacity=1).set_fill(opacity=0)
        for m in s.family_members_with_points():    # round pen ends and corners, like ink
            m.cap_style = CapStyleType.ROUND
            m.joint_type = LineJointType.ROUND
    return art


def _drop_stray(strokes, widths, name):
    """Leave out small accidental marks (a pen touch-down) lying well away from the drawing:
    a mark is stray when it is small and its centre is far outside the box of all other marks."""
    keep = list(range(len(strokes)))
    changed = True
    while changed and len(keep) > 2:
        changed = False
        for i in list(keep):
            rest = VGroup(*[strokes[j] for j in keep if j != i])
            lo, hi = rest.get_corner(DL), rest.get_corner(UR)
            diag = np.linalg.norm(hi - lo)
            c = strokes[i].get_center()
            outside = np.linalg.norm(np.maximum(0, np.maximum(lo - c, c - hi)))
            if outside > 0.25 * diag and max(strokes[i].width, strokes[i].height) < 0.25 * diag:
                keep.remove(i)
                changed = True
    if len(keep) < len(strokes):
        print(f'drawing "{name}": left out {len(strokes) - len(keep)} stray mark(s)')
    return [strokes[i] for i in keep], [widths[i] for i in keep]


def draw_like_hand(art, speed=3.0, min_time=0.15, lag=0.08):
    """Redraw each stroke in turn, at a steady pen speed (scene units per second)."""
    anims = []
    for s in art:
        length = sum(_length(m) for m in s.family_members_with_points())
        anims.append(Create(s, run_time=max(min_time, length / speed), rate_func=linear))
        if lag:
            anims.append(Wait(lag))
    return Succession(*anims[:-1] if lag else anims)


def _length(m):
    pts = m.get_points()
    if len(pts) < 2:
        return 0.0
    samples = np.array([m.point_from_proportion(t) for t in np.linspace(0, 1, 40)])
    return float(np.linalg.norm(np.diff(samples, axis=0), axis=1).sum())


def slide_ink(name, color=BLUE_NEW):
    """Replay ink in the coordinates of its reference slide, even across zoom changes."""
    data = json.loads((DRAWINGS / f"{_slug(name)}.json").read_text())
    frame = data["frame"]
    center = np.array([frame["x"] + frame["w"]/2, frame["y"] + frame["h"]/2])
    scale = config.frame_width / frame["w"]
    art = VGroup()
    for stroke in data["strokes"]:
        paths, width = _paths(stroke)
        if not paths:
            continue
        group = VGroup()
        for pts, closed in paths:
            xy = (pts / stroke["z"] - center) * [scale, -scale]
            path = _curve(xy, closed, stroke["k"] == "i")
            path.cap_style = CapStyleType.ROUND
            path.joint_type = LineJointType.ROUND
            group.add(path)
        group.set_stroke(color, width * scale / _STROKE_UNIT).set_fill(opacity=0)
        art.add(group)
    return art
