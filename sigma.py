"""Sigma (Σ), the lecture mascot. Cobalt, pared-down 3Blue1Brown-creature style ("Klasik, az").

The body is the bold serif Σ glyph, solid filled. Two plain white eyes with ink pupils sit on
top of the top bar, touching, with curved eyebrows above them (never all straight). No shine
highlights. Expression comes from the brows, the eyelids (how far down, and their tilt), the
pupils, the small mouth and the body. Poses warp
the glyph smoothly: the top bar bends at an elbow like an arm, the bottom bar like a foot,
the middle point (chest) pushes in or out, and the body can lean and squash.

Use in a lecture:
    from sigma import *
    s = sigma("merhaba", h=2, look_at=eq).next_to(eq, RIGHT, buff=1)
    self.play(enter(s))                                    # grows up from its feet
    self.play(change_pose(s, "dusunuyor", look_at=eq))     # eyes lead, body follows
    self.next_slide(loop=True); self.play(breathe(s))      # idle while the room argues
    self.play(leave(s))

Rules learned the hard way:
- Every part is fully opaque, always. Nothing on Sigma fades: overlapping half-transparent
  parts look doubled. Enter/leave by growing/shrinking. No blinking.
- Eyes are separate from the pose: `look_at=` aims the pupils at a point or mobject, so Sigma
  works on either side of the maths. Sigma is never mirrored (a flipped Σ is not a Σ).
- Exaggerate with the face (lids, pupils) before the body: big warps stop reading as Σ.
- No googly-eye tells: no shine dots. Brows curve; a straight brow is a deliberate choice.
"""
from style import *

SIGMA_COLOR = BLUE_NEW
MOUTH_COLOR = INK

# Lids: how far each upper lid is down (0 open .. 1 shut), one number for both eyes or a pair
# (left, right). lid_tilt: degrees per eye; (+, -) lowers the outer corners (sad, tired),
# (-, +) lowers the inner corners (cross, determined).
# Brows: one (raise, tilt degrees, arch) per eye, left first. raise: up (+)/down (-) as a fraction of h.
# tilt: + turns the brow anticlockwise, so (+, -) lifts the inner ends (sad, worried) and (-, +) drops them
# (cross). arch: curve in the middle, 0 = straight (use rarely), 1 = high arch, negative = sags.
_N = (0.0, 0, 0.45)

POSES = {  # chosen 2026-12-14, style C1 ("Klasik, az": no glints). Every brow keeps some arch.
    "sakin":     dict(look=(0.3, 0.1), mouth="smile", brows=[(0.0, 0, 0.5), (0.0, 0, 0.5)]),
    "merhaba":   dict(arm=55, look=(0.3, 0.15), mouth="smile", brows=[(0.035, 6, 0.75), (0.035, -6, 0.75)]),
    "dusunuyor": dict(arm=-22, look=(0.6, 0.75), mouth="flat", lids=(0.35, 0.0),
                      brows=[(-0.005, -4, 0.35), (0.07, -6, 0.95)]),
    "emin":      dict(arm=32, chest=0.14, lean=-0.10, look=(0.0, 0.0), mouth="smirk", lids=0.5,
                      brows=[(-0.005, -6, 0.3), (0.035, 6, 0.6)]),
    "saskin":    dict(arm=58, foot=18, look=(0.0, 0.1), mouth="gasp", squash=1.06, pupil=0.34, eye=1.22,
                      brows=[(0.12, 6, 1.0), (0.12, -6, 1.0)]),
    "donmus":    dict(arm=-8, lean=-0.08, look=(0.0, 0.0), mouth="ring", pupil=0.4, eye=1.08,
                      brows=[(0.09, 3, 0.85), (0.09, -3, 0.85)]),
    "uzgun":     dict(arm=-15, lean=0.1, squash=0.94, look=(0.0, -0.85), mouth="flat", lids=0.45,
                      lid_tilt=(16, -16), brows=[(0.0, 15, 0.5), (0.0, -15, 0.5)]),
    "supheci":   dict(arm=-8, look=(-0.75, 0.0), mouth="flat", lids=(0.55, 0.3), lid_tilt=(-8, 8),
                      brows=[(-0.015, -8, 0.3), (0.06, 8, 0.9)]),
    "sikilmis":  dict(arm=-5, lean=0.03, look=(0.8, 0.0), mouth="flat", lids=0.62,
                      brows=[(-0.025, 4, 0.35), (-0.025, -4, 0.35)]),
    # added 2026-12-14 for arguing scenes
    "kizgin":    dict(arm=-25, lean=0.08, squash=0.96, look=(0.6, 0.0), mouth="frown", lids=0.32,
                      lid_tilt=(-14, 14), brows=[(-0.035, -16, 0.3), (-0.035, 16, 0.3)]),
    "sevincli":  dict(arm=72, foot=22, lean=-0.05, squash=1.05, look=(0.2, 0.45), mouth="grin",
                      brows=[(0.07, 8, 0.9), (0.07, -8, 0.9)]),
    "karisik":   dict(arm=-12, lean=0.05, look=(-0.35, 0.55), mouth="wobble", lids=(0.0, 0.25),
                      brows=[(0.08, 10, 0.9), (-0.02, -8, 0.4)]),
    "alayci":    dict(arm=28, chest=0.1, lean=-0.06, look=(0.85, 0.05), mouth="smirk", lids=0.45,
                      lid_tilt=(-5, 5), brows=[(0.0, 0, 0.45), (0.06, 6, 0.85)]),
}
POSE_NAMES = {
    "sakin": "Sakin", "merhaba": "Merhaba", "dusunuyor": "Düşünüyor", "emin": "Emin", "saskin": "Şaşkın",
    "donmus": "Donakaldı", "uzgun": "Üzgün", "supheci": "Şüpheci", "sikilmis": "Sıkılmış",
    "kizgin": "Kızgın", "sevincli": "Sevinçli", "karisik": "Kafası karışık", "alayci": "Alaycı",
}


def _smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def settle(t, overshoot=0.9):
    """Ease out with a small overshoot, so the body arrives with a little give (follow-through)."""
    u = t - 1
    return 1 + (overshoot + 1) * u ** 3 + overshoot * u ** 2


def _point(target):
    return target.get_center() if isinstance(target, Mobject) else np.array(target, float)


def _pair(v):
    return tuple(v) if isinstance(v, (tuple, list)) else (v, v)


def base(s):
    """Sigma's origin: the middle of the bottom of the Σ, where it stands. Fixed in every pose."""
    return s[4].get_center()


def creature(make, build, poses, color, pose, h, look_at, at, overrides, arm_toward=None):
    """Shared by every mascot (Sigma, Integral): build the pose, stand it at `at`, remember how
    to rebuild it, so change_pose, hop, wave… work on any of them. `make` is the public
    constructor (sigma, integral), `build` draws VGroup(body, mouth, face, brows, base point)."""
    kw = {**poses[pose], **overrides}
    s = build(h=h, color=color, **kw)
    s.shift(np.array(at, float) - base(s))
    s.make, s.poses, s.body_color = make, poses, color  # not s.color: setting that recolours everything
    s.arm_toward = arm_toward or _sigma_arm_toward
    s.pose, s.h, s.kw, s.target = pose, h, dict(overrides), look_at
    s.lid_params = (_pair(kw.get("lids", 0.0)), _pair(kw.get("lid_tilt", 0.0)))
    if look_at is not None:
        _aim(s, _point(look_at))
    return s


def sigma(pose="sakin", h=2.0, look_at=None, at=ORIGIN, **overrides):
    """Sigma in a named pose, standing with its base (bottom middle of the Σ) at `at`.
    Any setting can be overridden: arm/foot (bend degrees, + = up),
    chest, lean, squash, look (pupil direction -1..1), mouth ("smile", "grin", "smirk", "flat",
    "frown", "ring", "gasp", "o"), lids, lid_tilt, pupil (0.52 normal), eye (eye size, 1 normal)."""
    return creature(sigma, _build, POSES, SIGMA_COLOR, pose, h, look_at, at, overrides)


def _sigma_arm_toward(s, p):
    """Arm bend (degrees) that points Sigma's top bar at point p. The bar bends at an elbow just
    right of the eyes and rests pointing straight right; Sigma is never mirrored, so it can
    only point rightward-ish (clamped)."""
    elbow = s[2][0][1].get_center() + RIGHT * 0.12 * s.h
    d = p - elbow
    return float(np.clip(np.degrees(np.arctan2(d[1], max(d[0], 1e-3))), 30, 75))  # a flatter bar reads as resting, not pointing


def mouth_shape(mouth, h):
    """One of the mouths, centred at the origin, for a creature of size h (ink)."""
    mw = 0.15 * h
    if mouth == "smile":
        m = Arc(radius=mw / 2, start_angle=PI + 0.55, angle=PI - 1.1)
    elif mouth == "grin":
        m = Arc(radius=mw * 0.62, start_angle=PI + 0.35, angle=PI - 0.7)
    elif mouth == "smirk":
        m = Arc(radius=mw / 2, start_angle=PI + 0.9, angle=PI - 1.3).rotate(0.35)
    elif mouth == "frown":
        m = Arc(radius=mw / 2, start_angle=0.55, angle=PI - 1.1)
    elif mouth == "flat":
        m = Line(LEFT * mw * 0.3, RIGHT * mw * 0.3)
    elif mouth == "ring":      # small round "o", filled
        m = Circle(radius=mw * 0.27).set_fill(MOUTH_COLOR, 1)
    elif mouth == "gasp":      # open mouth: flat-ish top, round bottom, filled
        m = VMobject().set_points_smoothly([
            np.array([-0.5, 0.18, 0]), np.array([-0.42, -0.25, 0]), np.array([0, -0.55, 0]),
            np.array([0.42, -0.25, 0]), np.array([0.5, 0.18, 0]), np.array([0, 0.26, 0]),
            np.array([-0.5, 0.18, 0])]).scale(mw * 0.68).set_fill(MOUTH_COLOR, 1)
    elif mouth == "speaking":  # mid-word: small open half-moon, filled (says() switches to it)
        m = VMobject().set_points_smoothly([
            np.array([-0.5, 0.1, 0]), np.array([-0.35, -0.3, 0]), np.array([0, -0.45, 0]),
            np.array([0.35, -0.3, 0]), np.array([0.5, 0.1, 0]), np.array([0, 0.16, 0]),
            np.array([-0.5, 0.1, 0])]).scale(mw * 0.5).set_fill(MOUTH_COLOR, 1)
    elif mouth == "wobble":    # unsure: a small wavy line
        x = np.linspace(-0.32, 0.32, 20) * mw
        m = VMobject().set_points_smoothly(np.column_stack([x, 0.05 * mw * np.sin(x / mw * 2 * TAU), 0 * x]))
    else:  # "o"
        m = Ellipse(width=mw * 0.32, height=mw * 0.4).set_fill(MOUTH_COLOR, 1)
    m.set_stroke(MOUTH_COLOR, 0.024 * h * 100)
    m.cap_style = CapStyleType.ROUND
    return m


def _lid(c, r, frac, tilt, n=36):
    """The part of an eye covered by an upper lid closed `frac` of the way, its edge tilted by
    `tilt` degrees (always n points, so lids morph cleanly)."""
    frac = max(frac, 0.002)
    y = np.clip(1 - 2 * frac, -0.999, 0.999)
    a0 = np.arcsin(y)
    ts = np.linspace(a0, PI - a0, n)
    lid = Polygon(*[c + r * np.array([np.cos(t), np.sin(t), 0]) for t in ts])
    return lid.rotate(np.radians(tilt), about_point=c)


def _brow(style, er, h, arch, color):
    """One eyebrow, centred at the origin, before tilting. Styles:
    arc (thin curved line), taper (filled, thick in the middle, pointed ends), pill (short bold
    rounded bar), low (thin arc sitting close to the eye), cobalt (body-coloured arc), long (wide thin arc)."""
    half = er * {"long": 1.05, "pill": 0.62, "low": 0.75}.get(style, 0.8)
    if style == "fine":
        # thin brow with round ends along a smooth (parabolic) curve: no kinks, no flat cuts
        t = np.linspace(0, 1, 24)
        x = -half + 2 * half * t
        y = arch * half * 0.36 * (1 - (2 * t - 1) ** 2)
        b = VMobject().set_points_smoothly(np.column_stack([x, y, np.zeros_like(x)]))
        b.set_stroke(INK, 0.027 * h * 100).set_fill(opacity=0)
        b.cap_style = CapStyleType.ROUND
        return b
    if style == "taper":
        t = np.linspace(0, 1, 40)
        x = -half + 2 * half * t
        y = arch * half * 0.55 * (1 - (2 * t - 1) ** 2)
        th = 0.055 * h * np.sin(PI * t) ** 0.8 + 0.005 * h
        top = np.column_stack([x, y + th / 2, np.zeros_like(x)])
        bot = np.column_stack([x, y - th / 2, np.zeros_like(x)])[::-1]
        b = Polygon(*np.vstack([top, bot])).set_fill(INK, 1).set_stroke(width=0)
        return b
    if style == "pill":
        b = RoundedRectangle(width=2 * half, height=0.075 * h, corner_radius=0.0375 * h)
        b.insert_n_curves(20)
        b.apply_function(lambda p: p + np.array([0, arch * half * 0.35 * (1 - (p[0] / half) ** 2), 0]))
        return b.set_fill(INK, 1).set_stroke(width=0)
    width = {"long": 0.02, "cobalt": 0.04}.get(style, 0.026)
    b = ArcBetweenPoints(LEFT * half, RIGHT * half, angle=-arch) if abs(arch) > 1e-3 \
        else Line(LEFT * half, RIGHT * half)
    b.set_stroke(color if style == "cobalt" else INK, width * h * 100).set_fill(opacity=0)
    b.cap_style = CapStyleType.ROUND
    return b


def _build(h=2.0, color=SIGMA_COLOR, arm=0.0, foot=0.0, chest=0.0, lean=0.0, squash=1.0,
           look=(0.0, 0.0), mouth="smile", lids=0.0, lid_tilt=0.0, pupil=0.52, eye=1.0,
           sink=0.0, aspect=1.0, gap=0.0, weight=0.0, brows=None, brow_style="fine"):
    """Design knobs (defaults = current look): sink 0 = eyes sit on the bar, 1 = eyes set into it;
    aspect > 1 = taller oval eyes; gap = space between the eyes (in eye radii);
    weight = extra body thickness (fraction of h), for a chunkier, softer silhouette."""
    body = MathTex(r"\mathbf{\Sigma}").set(height=h)[0][0]
    body.set_fill(color, 1).set_stroke(color, weight * h * 100 if weight else 0)
    body.joint_type = LineJointType.ROUND
    body.insert_n_curves(240)
    L, R = body.get_left()[0], body.get_right()[0]
    B, T = body.get_bottom()[1], body.get_top()[1]
    w = R - L
    origin = np.array([(L + R) / 2, B, 0])   # bottom middle of the unbent Σ: the fixed standing point
    arm_pivot = np.array([L + 0.50 * w, T - 0.075 * h, 0])
    foot_pivot = np.array([L + 0.54 * w, B + 0.075 * h, 0])
    mid_y = (T + B) / 2

    def bend(p, pivot, deg, top_side):
        if deg == 0 or p[0] <= pivot[0]:
            return p
        # the bar itself plus its serif hook at the far right, never the diagonal strokes
        near_bar = (p[1] > T - 0.2 * h) if top_side else (p[1] < B + 0.2 * h)
        hook = p[0] > L + 0.75 * w and ((p[1] > T - 0.43 * h) if top_side else (p[1] < B + 0.43 * h))
        if not (near_bar or hook):
            return p
        s = (p[0] - pivot[0]) / (R - pivot[0])
        th = np.radians(deg) * _smooth(s * 1.15)
        d = p - pivot
        return pivot + np.array([d[0] * np.cos(th) - d[1] * np.sin(th), d[0] * np.sin(th) + d[1] * np.cos(th), 0])

    def warp(p):
        p = bend(p, arm_pivot, arm, True)
        p = bend(p, foot_pivot, foot, False)
        if chest:
            p = p + np.array([chest * w * np.exp(-((p[1] - mid_y) / (0.2 * h)) ** 2), 0, 0])
        if lean:
            p = p + np.array([lean * (p[1] - B), 0, 0])
        return p

    body.apply_function(warp)

    # Eyes: two plain white eyes, touching, perched on the top bar near the corner.
    er = 0.13 * h * eye
    eye_y = T + er * aspect * (0.5 - 1.1 * sink)
    x0 = L + 0.25 * w
    eyes, pupils, lid_m = VGroup(), VGroup(), VGroup()
    for i, (frac, tilt) in enumerate(zip(_pair(lids), _pair(lid_tilt))):
        c = np.array([x0 + i * er * (1.94 + gap), eye_y, 0])
        eyes.add(Circle(radius=er).move_to(c).set_fill(WHITE, 1).set_stroke(width=0).stretch(aspect, 1))
        pc = c + np.array([look[0], look[1] * aspect, 0]) * er * 0.42
        pupils.add(Circle(radius=er * pupil).move_to(pc).set_fill(INK, 1).set_stroke(width=0))
        lid_m.add(_lid(c, er * 1.006, frac, tilt).stretch(aspect, 1, about_point=c)
                  .set_fill(color, 1).set_stroke(width=0))
    face = VGroup(eyes, pupils, lid_m)

    # mouth on the bar, under the eyes (lower when the eyes are set into the bar)
    my = T - 0.065 * h - 0.09 * h * max(eye - 1, 0) if sink == 0 else min(T - 0.065 * h, eye_y - er * aspect - 0.035 * h)
    mx = np.array([(eyes[0].get_x() + eyes[1].get_x()) / 2, my, 0])
    m = mouth_shape(mouth, h).move_to(mx)

    # Brows: curved arcs above the eyes. Always present and opaque, so poses morph cleanly.
    brow_m = VGroup()
    for e, (dy, tilt, arch) in zip(eyes, [] if brows is False else (brows or [(0.0, 0, 0.45)] * 2)):
        b = _brow(brow_style, er, h, arch, color)
        b.rotate(np.radians(tilt))
        gap_up = {"low": 0.025, "pill": 0.065}.get(brow_style, 0.06)
        b.move_to(e.get_top() + UP * (gap_up * h + dy * h))
        brow_m.add(b)

    creature = VGroup(body, m, face, brow_m, VectorizedPoint(origin))
    if squash != 1.0:
        creature.stretch(squash, 1, about_point=origin).stretch(1 / squash, 0, about_point=origin)
    return creature


def _aim(s, target):
    """Turn both pupils toward a point."""
    eyes, pupils = s[2][0], s[2][1]
    for e, p in zip(eyes, pupils):
        c = e.get_center()
        d = target - c
        n = np.linalg.norm(d[:2])
        d = d / n if n > 1e-6 else d
        p.move_to(c + d * (e.width / 2) * 0.42)
    return s


def look(s, target, run_time=0.35):
    """Eyes turn to `target` (a point or mobject). Quick: eyes move fast."""
    goal = s.copy()
    _aim(goal, _point(target))
    return Transform(s, goal, run_time=run_time, rate_func=smooth)


def _lids_on(eyes, fracs, tilts, color=SIGMA_COLOR):
    """Upper lids for the given eyes, closed `fracs` of the way, edges tilted `tilts` degrees."""
    out = VGroup()
    for e, frac, tilt in zip(eyes, fracs, tilts):
        c, er = e.get_center(), e.width / 2
        out.add(_lid(c, er * 1.006, frac, tilt).stretch(e.height / e.width, 1, about_point=c)
                .set_fill(color, 1).set_stroke(width=0))
    return out


def change_pose(s, pose, look_at=None, run_time=1.0, **overrides):
    """Morph the whole creature into another pose on the same spot: one smooth Transform,
    eyes and body together, like 3b1b's change_mode. Eyelids are the exception: a lid outline
    blended point-by-point would shrink into a floating band, so the lids are re-drawn every
    frame at the in-between openness, as if they really open and close."""
    goal = s.make(pose, h=s.h, **overrides)
    goal.shift(base(s) - base(goal))
    if look_at is not None:
        s.target = look_at
    if s.target is not None:
        _aim(goal, _point(s.target))
    (f0, t0), (f1, t1) = s.lid_params, goal.lid_params
    goal[2][2].become(s[2][2].copy())          # the Transform leaves the lids alone…
    lids = s[2][2]

    def open_close(m, a):                       # …and this draws them at each in-between state
        fr = [x + (y - x) * a for x, y in zip(f0, f1)]
        tl = [x + (y - x) * a for x, y in zip(t0, t1)]
        m.become(_lids_on(s[2][0], fr, tl, s.body_color))

    s.pose, s.kw, s.lid_params = pose, dict(overrides), goal.lid_params
    return AnimationGroup(Transform(s, goal, run_time=run_time, rate_func=smooth),
                          UpdateFromAlphaFunc(lids, open_close, run_time=run_time, rate_func=smooth))


def enter(s, run_time=0.6):
    """Grow up from the feet (no fading)."""
    return GrowFromEdge(s, DOWN, run_time=run_time, rate_func=smooth)


def leave(s, run_time=0.4):
    """Sink down into the feet and disappear (no fading)."""
    goal = s.copy().stretch(0.001, 1, about_edge=DOWN).stretch(0.3, 0, about_edge=DOWN)
    return Transform(s, goal, run_time=run_time, rate_func=rush_into, remover=True)


def breathe(s, run_time=1.8):
    """A slow, tiny breath for loop slides, so Sigma never looks frozen while the room talks."""
    return s.animate(run_time=run_time, rate_func=there_and_back).stretch(1.025, 1, about_edge=DOWN)


# ---------------------------------------------------------------------------------------------
# 3Blue1Brown-style moves. Bubbles hold maths, not words. Nothing fades: bubbles grow from the
# mouth and shrink back into it.

def _rebuilt(s, **extra):
    """A fresh Sigma in s's pose and settings (plus `extra`), standing exactly where s stands."""
    kw = {**s.kw, **extra}
    new = s.make(s.pose, h=s.h, **kw)
    new.shift(base(s) - base(new))
    new.lid_params = getattr(s, "lid_params", new.lid_params)
    if s.target is not None:
        _aim(new, _point(s.target))
    return new


def _mouth_point(s):
    return s[1].get_center()


def bubble(s, content, kind="says", side=RIGHT, max_width=3.2):
    """A speech ("says") or thought ("thinks") bubble holding `content` (a mobject, e.g. MathTex),
    above Sigma's head on `side` (RIGHT or LEFT, toward the empty space). Returns VGroup(shape, content)."""
    h = s.h
    content = content.copy()
    if content.width > max_width:
        content.scale(max_width / content.width)
    pad = 0.28 * h
    w, ht = content.width + 2 * pad, content.height + 1.4 * pad
    eyes = s[2][0]
    head = eyes.get_corner(UP + side) + UP * 0.04 * h                  # top of the head, on that side
    lift = 0.34 * h if kind == "says" else 0.5 * h
    centre = head + UP * (lift + ht / 2) + side * (w / 2 - 0.15 * h)
    if kind == "thinks":
        body = Ellipse(width=w * 1.15, height=ht * 1.25).move_to(centre + UP * 0.06 * h)
        bottom = body.get_bottom()
        dots = VGroup(*[Circle(radius=r * h).move_to(head + (bottom - head) * f)
                        for r, f in ((0.03, 0.25), (0.05, 0.62))])
        shape = VGroup(body, *dots)
    else:
        body = RoundedRectangle(width=w, height=ht, corner_radius=min(w, ht) * 0.35).move_to(centre)
        # one continuous outline: the rounded box with a tail cut into its bottom edge
        bx = head[0] + side[0] * 0.18 * h
        bottom = body.get_bottom()[1]
        pts = np.array([body.point_from_proportion(t) for t in np.linspace(0, 1, 400, endpoint=False)])
        gap = (np.abs(pts[:, 1] - bottom) < 1e-3 * h) & (np.abs(pts[:, 0] - bx) < 0.1 * h)
        idx = np.where(gap)[0]
        if len(idx):
            i0 = idx[0]
            pts = np.vstack([pts[:i0], [head + side * 0.02 * h], pts[i0 + len(idx):]])
        shape = VMobject().set_points_as_corners(np.vstack([pts, pts[:1]]))
    shape.set_fill(WHITE, 1).set_stroke(INK, 0.022 * h * 100)
    content.move_to(body.get_center())
    return VGroup(shape, content)


def says(s, content, side=RIGHT, run_time=1.2, max_width=3.2):
    """Sigma says something (maths), the way 3b1b's PiCreatureSays does it: the bubble's outline
    is drawn and filled, then the maths is written. Returns (animation, bubble)."""
    b = bubble(s, content, "says", side, max_width)
    return Succession(_morph(s, 0.25, mouth="speaking"),
                      DrawBorderThenFill(b[0], run_time=run_time * 0.45),
                      Write(b[1], run_time=run_time * 0.45)), b


def thinks(s, content, side=RIGHT, run_time=1.3, max_width=3.2):
    """Sigma thinks something (maths): the thought bubble is drawn, then the maths written."""
    b = bubble(s, content, "thinks", side, max_width)
    return Succession(DrawBorderThenFill(b[0], run_time=run_time * 0.55),
                      Write(b[1], run_time=run_time * 0.45)), b


def unbubble(s, b, run_time=0.5):
    """Remove a bubble (it never overlaps Sigma, so fading it out is fine); the mouth closes
    back to the pose's own."""
    return AnimationGroup(FadeOut(b, run_time=run_time), _morph(s, run_time * 0.6))


def follow(s, target):
    """Eyes keep tracking `target` while it moves (until stop_following)."""
    s.target = target
    s._follow = lambda m: _aim(m, _point(target))
    s.add_updater(s._follow)


def stop_following(s):
    if getattr(s, "_follow", None):
        s.remove_updater(s._follow)
        s._follow = None


def _morph(s, run_time, **extra):
    """A smooth Transform of s into itself with some settings changed (s keeps its pose)."""
    return Transform(s, _rebuilt(s, **extra), run_time=run_time, rate_func=smooth)


def hop(s, height=0.3, run_time=0.8):
    """Jump: morph up into a stretched, arms-up shape and back down (two smooth morphs)."""
    up = _rebuilt(s, arm=s.kw.get("arm", s.poses[s.pose].get("arm", 0)) + 20, squash=1.05)
    up.shift(UP * height * s.h)
    down = _rebuilt(s)
    return Succession(Transform(s, up, run_time=run_time / 2, rate_func=smooth),
                      Transform(s, down, run_time=run_time / 2, rate_func=smooth))


def wave(s, times=2, run_time=1.6):
    """Wave: morph the arm up, morph it back and forth, morph it down."""
    base = s.kw.get("arm", s.poses[s.pose].get("arm", 0.0))
    steps = [62] + [48, 72] * times + [base]
    dt = run_time / len(steps)
    return Succession(*[Transform(s, _rebuilt(s, arm=a), run_time=dt, rate_func=smooth) for a in steps])


def shake_no(s, times=2, run_time=1.0):
    """'No': morph leaning left, right, left… and back upright."""
    base = s.kw.get("lean", s.poses[s.pose].get("lean", 0.0))
    steps = [base - 0.06, base + 0.06] * times + [base]
    dt = run_time / len(steps)
    return Succession(*[Transform(s, _rebuilt(s, lean=l), run_time=dt, rate_func=smooth) for l in steps])


def point(s, target, run_time=0.7):
    """Point the arm (Sigma's top bar, İntegral's top curl) at `target` and look at it.
    Stays pointing until the next change_pose."""
    p = _point(target)
    s.kw["arm"] = s.arm_toward(s, p)
    s.target = target
    return _morph(s, run_time)


def nod(s, times=2, run_time=0.9):
    """'Yes': a small squash-and-stretch bob, as if nodding."""
    steps = [0.95, 1.0] * times
    dt = run_time / len(steps)
    return Succession(*[Transform(s, _rebuilt(s, squash=q * s.poses[s.pose].get("squash", 1.0)),
                                  run_time=dt, rate_func=smooth) for q in steps])


def glance(s, target, hold=0.5, run_time=0.25):
    """Eyes dart to `target`, rest there a moment, and come back to what s was watching."""
    back = s.target
    out = s.copy(); _aim(out, _point(target))
    home = s.copy()
    if back is not None:
        _aim(home, _point(back))
    return Succession(Transform(s, out, run_time=run_time, rate_func=smooth), Wait(hold),
                      Transform(s, home, run_time=run_time, rate_func=smooth))


def lean_in(s, amount=0.06, run_time=0.5):
    """Listening harder: lean toward the talker (a small morph; keep it subtle)."""
    s.kw["lean"] = s.poses[s.pose].get("lean", 0.0) + amount
    return _morph(s, run_time)


def together(*anims, lag_ratio=0.3):
    """Several creatures reacting at once, each starting a beat after the last
    (like 3b1b's students). Use it for reactions, not for anything the room must follow."""
    return LaggedStart(*anims, lag_ratio=lag_ratio)
