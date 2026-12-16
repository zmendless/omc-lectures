"""İntegral (∫), Sigma's sparring partner. Brick red, tall and thin where Sigma is short and wide.

Same face language as Sigma (plain white eyes, ink pupils, lids, curved brows, small mouth),
set on the stem just under the top curl, so the curl arches over the face like a quiff.
The body is drawn by hand as one smooth band along the ∫'s centre line, thickest in the
middle, with round ends (the font glyph's ball ends turned into blobs when thickened).

Everything in sigma.py works on it too (change_pose, enter, leave, look, says, hop, wave…):
    from integral import *
    i = integral("supheci", h=2, look_at=s).next_to(s, RIGHT, buff=1)
    self.play(change_pose(i, "emin"))

Poses: the top curl is the arm (arm + = flicks its tip up and out, - = curls it in), the bottom curl the foot,
chest bows the stem, lean tilts it, squash stretches it. h is the same scale as Sigma's h,
so sigma(h=2) and integral(h=2) have the same size faces; ∫ stands about 1.55 h tall.
"""
from sigma import *
from sigma import _pair, _lid, _brow, _smooth, creature, mouth_shape

INTEGRAL_COLOR = "#c8372d"
TALL = 1.55          # glyph height, in units of h
THICK, END = 0.075, 0.045   # band width in the middle and at the round ends (fractions of glyph height)

# centre line of the ∫ in units of its height (x right, y up), from the bottom tip to the top tip
SPINE = [(-0.115, 0.075), (-0.085, 0.01), (-0.03, 0.0), (0.02, 0.06), (0.06, 0.25), (0.11, 0.6),
         (0.15, 0.88), (0.2, 0.985), (0.255, 0.995), (0.285, 0.945)]
ARM_PIVOT, FOOT_PIVOT = np.array([0.23, 0.99]), np.array([0.0, 0.1])  # top of the curl, bottom of the stem

_FACE = {k: {f: v[f] for f in ("look", "mouth", "lids", "lid_tilt", "pupil", "eye", "brows") if f in v}
         for k, v in POSES.items()}
INTEGRAL_POSES = {  # Sigma's faces, with the ∫ body's own gestures
    "sakin":     dict(_FACE["sakin"]),
    "merhaba":   dict(_FACE["merhaba"], arm=40, lean=-0.03),
    "dusunuyor": dict(_FACE["dusunuyor"], arm=-25, chest=0.05),
    "emin":      dict(_FACE["emin"], arm=20, chest=-0.06, lean=-0.06),
    "saskin":    dict(_FACE["saskin"], arm=45, foot=25, squash=1.06),
    "donmus":    dict(_FACE["donmus"], arm=-10, lean=-0.06),
    "uzgun":     dict(_FACE["uzgun"], arm=-40, lean=0.08, chest=0.08, squash=0.95),
    "supheci":   dict(_FACE["supheci"], arm=-10, lean=-0.04),
    "sikilmis":  dict(_FACE["sikilmis"], arm=-30, lean=0.05, chest=0.06),
    "kizgin":    dict(_FACE["kizgin"], arm=-35, lean=-0.07, chest=-0.04, squash=0.96),
    "sevincli":  dict(_FACE["sevincli"], arm=60, foot=25, lean=-0.03, squash=1.05),
    "karisik":   dict(_FACE["karisik"], arm=-15, lean=0.05, chest=0.04),
    "alayci":    dict(_FACE["alayci"], arm=30, lean=-0.05, chest=0.05),
}


def integral(pose="sakin", h=2.0, look_at=None, at=ORIGIN, **overrides):
    """İntegral in a named pose, standing with its base (lowest point of the bottom curl) at `at`.
    Takes the same settings as sigma()."""
    return creature(integral, _build, INTEGRAL_POSES, INTEGRAL_COLOR, pose, h, look_at, at, overrides,
                    arm_toward=_arm_toward)


def _arm_toward(s, p):
    """Arm (degrees) that swings the top curl's tip toward point p. The tip turns about the top
    of the curl and rests pointing down-right (about -39°); it can swing up and over to the
    left like a raised hand, but not all the way round (clamped)."""
    band = s[0][1].get_points()
    top = band[np.argmax(band[:, 1])]
    d = p - top
    a = (np.degrees(np.arctan2(d[1], d[0])) + 39) % 360
    return float(np.clip(a if a < 250 else a - 360, -40, 140))


def _rot(p, pivot, deg):
    th = np.radians(deg)
    d = p - pivot
    return pivot + np.array([d[0] * np.cos(th) - d[1] * np.sin(th), d[0] * np.sin(th) + d[1] * np.cos(th)])


def _spine(arm, foot, chest, lean):
    """The centre line (unit height) bent into a pose."""
    out = []
    for x, y in SPINE:
        p = np.array([x, y], float)
        p = _rot(p, ARM_PIVOT, arm * _smooth((x - 0.2) / 0.085))   # the tip flicks up (+) or curls in (-)
        p = _rot(p, FOOT_PIVOT, -foot * _smooth((0.12 - y) / 0.1) * (x < 0.02))
        p = p + np.array([chest * np.sin(PI * min(y, 1)) + lean * y, 0])
        out.append(np.array([p[0], p[1], 0]))
    return out


def _build(h=2.0, color=INTEGRAL_COLOR, arm=0.0, foot=0.0, chest=0.0, lean=0.0, squash=1.0,
           look=(0.0, 0.0), mouth="smile", lids=0.0, lid_tilt=0.0, pupil=0.52, eye=1.0, brows=None):
    H = TALL * h
    path = VMobject().set_points_smoothly([p * H for p in _spine(arm, foot, chest, lean)])
    t = np.linspace(0, 1, 160)
    pts = np.array([path.point_from_proportion(a) for a in t])
    tan = np.gradient(pts, axis=0)
    nrm = np.column_stack([-tan[:, 1], tan[:, 0], np.zeros(len(t))])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    w = H * (END + (THICK - END) * np.sin(PI * t) ** 0.7) / 2
    band = Polygon(*np.vstack([pts + nrm * w[:, None], (pts - nrm * w[:, None])[::-1]]))
    ends = VGroup(*[Circle(radius=w[i]).move_to(pts[i]) for i in (0, -1)])
    VGroup(band, ends).set_fill(color, 1).set_stroke(width=0)
    origin = pts[np.argmin(pts[:, 1])].copy()

    def stem_x(y):  # middle of the stem at height y (on the long rising stroke)
        i = np.argmin(np.abs(pts[20:130, 1] - y)) + 20
        return pts[i, 0]

    # Eyes on the stem under the top curl, touching, centred on the stem
    er = 0.13 * h * eye
    eye_y = origin[1] + 0.72 * H
    x0 = stem_x(eye_y) - er * 0.97
    eyes, pupils, lid_m = VGroup(), VGroup(), VGroup()
    for i, (frac, tilt) in enumerate(zip(_pair(lids), _pair(lid_tilt))):
        c = np.array([x0 + i * er * 1.94, eye_y, 0])
        eyes.add(Circle(radius=er).move_to(c).set_fill(WHITE, 1).set_stroke(width=0))
        pupils.add(Circle(radius=er * pupil).move_to(c + np.array([*look, 0]) * er * 0.42)
                   .set_fill(INK, 1).set_stroke(width=0))
        lid_m.add(_lid(c, er * 1.006, frac, tilt).set_fill(color, 1).set_stroke(width=0))
    face = VGroup(eyes, pupils, lid_m)

    my = eye_y - er - 0.065 * h - 0.09 * h * max(eye - 1, 0)
    m = mouth_shape(mouth, h).move_to([stem_x(my), my, 0])

    # Brows go behind the stem (part of the body group, drawn first), so the stem never
    # cuts across them; s[3] stays an empty slot so every creature has the same layout.
    brow_m = VGroup()
    for e, (dy, tilt, arch) in zip(eyes, brows or [(0.0, 0, 0.45)] * 2):
        b = _brow("fine", er, h, arch, color).rotate(np.radians(tilt))
        brow_m.add(b.move_to(e.get_top() + UP * (0.06 * h + dy * h)))
    body = VGroup(brow_m, band, ends)

    c = VGroup(body, m, face, VGroup(), VectorizedPoint(origin))
    if squash != 1.0:
        c.stretch(squash, 1, about_point=origin).stretch(1 / squash, 0, about_point=origin)
    return c
