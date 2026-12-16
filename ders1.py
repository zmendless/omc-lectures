"""Ders 1 — Sonsuz Toplamlar. Plan: plans/ders1_sonsuz_toplamlar.md

Build:  .venv/bin/python build.py ders1.py Acilis Zenon Devam

Scenes:
  Acilis  — the OMC logo, Sigma waves, wonders "Sonsuz toplam...?", and decides any infinite sum is ∞.
  Zenon   — Zeno's dichotomy on the real number line: Achilles always runs half the remaining
            distance to the tortoise sitting at 1 (three steps: 1/2, 1/4, 1/8). Sigma watches from the side.
            Achilles and the tortoise are Twemoji (🏃 facing right, 🐢 mirrored).
            Continues through Felsefe and Kare (acts 2–3).
  Devam   — Grandi, Yaklaşmak, Ondalık, Harmonik, Basel and Kapanış (acts 4–8 and close).
"""

from style import *
from sigma import *
from sigma import _lids_on
from integral import integral, INTEGRAL_COLOR
from drawing import slide_ink
from fade_layers import LayerSlide, LayerFadeIn, LayerFadeOut
from sonsuz_toplamlar import halving_pieces


def from_edge(actor, edge, duration=0.9):
    """Slide in at full size, with the feet at the same height throughout."""
    travel = edge * (config.frame_width / 2 + actor.width / 2 + 0.15) - actor.get_x() * RIGHT
    actor.shift(travel)
    return actor.animate(run_time=duration, rate_func=smooth).shift(-travel)


def to_edge(actor, edge):
    x = edge[0] * (config.frame_width / 2 + actor.width / 2 + 0.15)
    return actor.animate(run_time=0.85, rate_func=smooth).set_x(x)


def blink_once(s):
    """Close quickly and reopen to the current expression."""
    fracs, tilts = s.lid_params

    def close(lids, t):
        amount = there_and_back(t)
        lids.become(_lids_on(s[2][0], [f + (1 - f) * amount for f in fracs],
                             tilts, s.body_color))

    return UpdateFromAlphaFunc(s[2][2], close, rate_func=linear, run_time=0.22)


def face_room(s):
    goal = s.copy()
    for pupil, eye in zip(goal[2][1], goal[2][0]):
        pupil.move_to(eye)
    goal[3][1].shift(UP * 0.035 * s.h)
    return Transform(s, goal, run_time=0.32)


# ---------------------------------------------------------------------------------------------
# Shared layout

LINE_Y = 1.5                  # the number line
LINE_X = (-5.5, 5.5)          # it runs across the whole content area (an "infinite" line)
U = 8.0                       # one unit of the real line, at normal zoom
RUNNER_H = 1.75               # Achilles height on screen

SIGMA_AT = np.array([4.0, -3.45, 0])   # Sigma on the side, bottom-right, left of the corner logo
SIGMA_H = 1.7

OPEN_AT = LEFT * 2.65 + DOWN * 3.3      # Sigma in the opening, with its bubble, centred
OPEN_H = 2.6


# ---------------------------------------------------------------------------------------------
# Runners: Twemoji (CC BY 4.0, assets/twemoji/LICENSE-GRAPHICS; credit them at the end of the
# lecture): 🏃 facing right (Achilles) and 🐢 (mirrored so it faces right too). Their own colours.

TWEMOJI = __import__("pathlib").Path(__file__).parent / "assets" / "twemoji"
TORTOISE_H = 1.0


def runner(name, h):
    """'running' (Achilles) or 'turtle', facing right, `h` tall. Each knows its `foot`: the point
    that stands on the number line."""
    file = {"running": "runner_right.svg", "turtle": "turtle.svg"}[name]
    art = SVGMobject(str(TWEMOJI / file), height=h).set_stroke(width=0)
    if name == "turtle":
        art.flip(UP)
    pts = np.vstack([m.get_points() for m in art.family_members_with_points()])
    low = pts[np.argmin(pts[:, 1])]                     # Achilles: the foot on the ground
    art.foot_offset = (low if name == "running" else art.get_corner(DL)) - art.get_center()
    return art


def foot(m):
    return m.get_center() + m.foot_offset


# ---------------------------------------------------------------------------------------------
# Act 0: Açılış

def thought_question():
    return Tex(r"Sonsuz toplam\ldots\hspace{-0.16em}?").scale(1.6)   # \ldots ends in a kern; close it up


def thought_belief():
    return MathTex(r"\square + \square + \square + \cdots = \infty").scale(1.5)


def opening_end_state():
    """Where Acilis leaves off and Zenon begins: confident Sigma, thinking every infinite sum is ∞."""
    b = bubble(sigma("emin", h=OPEN_H, at=OPEN_AT), thought_belief().set_color(SIGMA_COLOR), "thinks", RIGHT, max_width=5.4)
    s = sigma("emin", h=OPEN_H, at=OPEN_AT, look_at=b[1].get_center())   # eyes on its own thought
    return s, b


class Acilis(LayerSlide):
    logo = False   # the big logo flies into the corner itself

    def construct(self):
        # 1. The club's logo, then Sigma says hello
        big = omc_logo(1.7, INK).set_stroke(INK, 2).move_to(UP * 0.3)
        self.add(big.set_stroke(width=0))
        self.wait(0.35)
        self.next_slide()
        corner = omc_logo(LOGO_HEIGHT, LOGO_COLOR)
        corner.move_to(np.array([config.frame_width / 2, -config.frame_height / 2, 0]) + UL * LOGO_MARGIN,
                       aligned_edge=DR)
        self.play(Transform(big, corner, path_arc=-PI / 5), run_time=1.4)
        big.set_z_index(100)

        s = sigma("sakin", h=OPEN_H, at=OPEN_AT * UP)         # greets the room from the centre
        self.play(from_edge(s, RIGHT, 1.15))
        self.play(change_pose(s, "merhaba"), run_time=0.6)
        self.play(wave(s, times=2))
        self.play(change_pose(s, "sakin"), run_time=0.65)
        self.play(blink_once(s))
        self.wait(0.2)

        # 2. Sigma wonders: an infinite sum...?
        self.next_slide()
        self.play(s.animate.shift(OPEN_AT * RIGHT), run_time=0.9)  # make room for the thought
        self.play(change_pose(s, "dusunuyor"), run_time=0.8)
        a, b = thinks(s, thought_question().set_color(SIGMA_COLOR), side=RIGHT, max_width=5.0)
        self.play(a)
        self.wait(0.35)

        # 3. ...and decides: add infinitely many things and you get infinity
        self.next_slide()
        _, goal = opening_end_state()
        self.play(LayerFadeOut(b[1], shift=UP * 0.2), run_time=0.4)
        self.play(Transform(b[0], goal[0]), run_time=0.6)
        formula = goal[1][0]
        self.play(Write(formula[:-1]), run_time=1.1)
        self.play(look(s, formula[-1], run_time=0.28))
        self.play(Write(formula[-1].set_color(BLUE_NEW)), run_time=0.55)
        self.wait(0.35)
        goal[1].set_stroke(width=0)      # Write leaves an outline; Zenon starts from the plain glyphs
        self.play(change_pose(s, "emin", look_at=goal[1].get_center()), run_time=0.9)
        self.play(face_room(s))
        self.wait(0.65)
        self.play(Transform(s, opening_end_state()[0]), run_time=0.35)
        self.wait(0.2)


# ---------------------------------------------------------------------------------------------
# Act 1: Zenon — always half the remaining distance

def frac_label(n):
    return MathTex(rf"\frac{{1}}{{{2 ** n}}}").scale(1.1)


class Zenon(LayerSlide):
    """Sigma behaves like 3b1b's pi creatures: calm (sakin) and watching by default, a short
    reaction right after a beat lands, then back to calm. Eyes move with a short look before
    they start following something, so nothing snaps."""

    skip_reversing = True

    def construct(self):
        side_h = 1.5           # Sigma watches small, so its bubble clears the number line labels

        # Pick up exactly where Acilis stopped. Sigma calms down, then steps aside to watch.
        s, b = opening_end_state()
        self.add(s, b)
        # Carry the equals sign into the number line.
        equals = b[1][0][-2]
        self.remove(b)
        self.add(b[0], *b[1][0])
        self.play(LayerFadeOut(b[0]), LayerFadeOut(b[1][0][:-2]), LayerFadeOut(b[1][0][-1]), run_time=0.5)
        self.play(equals.animate.set_color(INK).move_to(UP * LINE_Y), run_time=0.5)
        self.play(change_pose(s, "sakin", look_at=RIGHT * 2 + UP * LINE_Y), run_time=0.8)
        side = sigma("sakin", h=side_h, at=SIGMA_AT, look_at=RIGHT * 0 + UP * LINE_Y)
        self.play(Transform(s, side), run_time=1.2)
        s.h, s.target = side_h, UP * LINE_Y

        # The real line: real number p is drawn at screen x  4 + (p - 1) * U.
        def sx(p):
            return 4 + (p - 1) * U

        def at(p, dy=0.0, clip=False):
            x = np.clip(sx(p), *LINE_X) if clip else sx(p)
            return np.array([x, LINE_Y + dy, 0])

        def follow_line(m, p0, p1):
            """Line m always spans real numbers p0..p1 (clipped to the screen); an end may be a
            ValueTracker, and then the line stretches with it."""
            val = lambda q: q.get_value() if isinstance(q, ValueTracker) else q

            def upd(mob):
                a, b = at(val(p0), clip=True), at(val(p1), clip=True)
                if b[0] - a[0] < 1e-3:
                    b = a + RIGHT * 1e-3
                mob.put_start_and_end_on(a, b)
            m.add_updater(upd)
            return m

        def tick(p):
            t = Line(UP * 0.16, DOWN * 0.16, stroke_width=3)
            t.add_updater(lambda m: m.move_to(at(p)))
            return t

        def num(tex, p, buff=0.35):
            m = MathTex(tex).scale(1.1)
            m.add_updater(lambda mob: mob.next_to(at(p), DOWN, buff=buff))
            return m.set_z_index(2)

        # 1. The real number line, 0 and 1, Achilles at 0, the tortoise resting at 1
        line = Line([LINE_X[0], LINE_Y, 0], [LINE_X[1], LINE_Y, 0], stroke_width=3)
        t0, t1 = tick(0), tick(1)
        l0, l1 = num("0", 0), num("1", 1)
        self.play(ReplacementTransform(equals, line), run_time=0.95)
        self.play(Create(t0), Create(t1), Write(l0), Write(l1), run_time=0.8)

        a_pos = ValueTracker(0.0)
        achilles = runner("running", RUNNER_H)
        # Achilles stands with his grounded foot on his place on the line
        def stride(m):
            p = a_pos.get_value()
            # Four, two, then one stride. Every midpoint is a grounded landing.
            lift = 0.115 * np.sin(8 * PI * p) ** 2
            m.shift(at(p, lift) - foot(m))

        achilles.add_updater(stride)
        tortoise = runner("turtle", TORTOISE_H)
        tortoise.add_updater(lambda m: m.shift(at(1) - foot(m)))
        self.play(LayerFadeIn(achilles, scale=0.6), run_time=0.7)     # emojis pop in (Create would trace outlines)
        self.play(look(s, achilles, run_time=0.4))
        self.play(LayerFadeIn(tortoise, scale=0.6), run_time=0.7)
        self.play(look(s, tortoise, run_time=0.4))
        self.play(blink_once(s))
        self.wait(0.2)

        labs = []
        markings = VGroup(t0, t1, l0, l1)

        # What's left is one cobalt bar from Achilles to 1. It never pops: Achilles eats into it
        # as he runs, and the covered part grows behind him in light blue.
        left = Line(at(0), at(1), stroke_width=9, color=BLUE_NEW)

        def step(n):
            """Achilles is at 1 - 1/2^n; mark the middle of what's left, then run there."""
            p, g = 1 - 0.5 ** n, 0.5 ** n
            mid = tick(p + g / 2).set_color(BLUE_NEW)
            self.play(GrowFromCenter(mid), run_time=0.7)                        # cut it in half
            self.play(look(s, mid, run_time=0.23))
            self.wait(0.16)
            self.play(look(s, achilles, run_time=0.2))
            follow(s, achilles)
            done = follow_line(Line(stroke_width=9, color=BLUE_DONE), p, a_pos)
            self.add(done, left, achilles)
            self.play(a_pos.animate.set_value(p + g / 2), run_time=(1.85, 1.22, 0.86)[n],
                      rate_func=rate_functions.ease_in_out_sine)
            stop_following(s)
            done.clear_updaters()
            self.play(mid.animate.set_color(INK), left.animate.set_color(BLUE_DONE), run_time=0.32)

            span = Line(at(p) + RIGHT * 0.06, at(p + g / 2) + LEFT * 0.06)
            brace = Brace(span, DOWN, buff=0.21, color=BLUE_NEW)
            brace.stretch_to_fit_height(0.2).set_y(LINE_Y - 0.33)
            lab = frac_label(n + 1).set_color(BLUE_NEW).set_z_index(2)
            lab.next_to(brace, DOWN, buff=0.12)
            self.play(GrowFromCenter(brace), run_time=0.4)
            self.play(Write(lab),
                      brace.animate.set_color(BLUE_DONE), run_time=0.58)
            lab.set_stroke(width=0)
            markings.add(mid, done, brace, lab)
            return lab

        # 2. Half the remaining distance, again and again
        self.next_slide()
        self.play(look(s, achilles, run_time=0.4))
        self.play(Create(left), run_time=1.0)                                   # what's left: all of it
        follow_line(left, a_pos, 1)                 # (attached after Create, which it would undo)
        self.wait(0.3)
        for n in range(3):
            if labs:
                self.next_slide()
                self.play(labs[-1].animate.set_color(INK), run_time=0.3)
                self.play(left.animate.set_color(BLUE_NEW), run_time=0.32)
            labs.append(step(n))
            self.wait(0.3)
        self.play(labs[-1].animate.set_color(INK), run_time=0.3)

        # 3. And so on, forever. What do all the steps add up to?
        self.next_slide()
        self.play(left.animate.set_stroke(INK, 3), run_time=0.6)   # melts back into the line: attention moves to the sum

        series = MathTex(r"\frac12", "+", r"\frac14", "+", r"\frac18", "+", r"\cdots", "=", "{?}")   # braces: a bare ? is closing punctuation and hugs the =
        series[-1].set_color(BLUE_NEW)
        series.scale(1.42).move_to([-1.35, -1.65, 0])
        self.play(look(s, series, run_time=0.4))
        terms = []
        for k, lab in enumerate(labs):
            term = series[2 * k].set_z_index(2)
            if k:
                self.play(Write(series[2 * k - 1]), run_time=0.24)
            self.play(lab.animate.set_color(BLUE_NEW), run_time=0.22)
            moving = lab.copy()
            terms.append(moving)
            self.add(moving)
            self.play(moving.animate(path_arc=PI / 6).scale_to_fit_height(term.height)
                      .move_to(term).set_color(INK),
                      lab.animate.set_color(INK), run_time=0.72)
        self.play(Write(series[5:-1]), run_time=0.85)
        self.play(Write(series[-1]), run_time=0.45)
        self.wait(0.3)

        # Sigma wonders: infinitely many pieces... so infinity? Not sure. The room argues.
        self.next_slide()
        self.play(series[-1].animate.set_color(INK), run_time=0.3)
        self.play(change_pose(s, "dusunuyor", look_at=series), run_time=0.9)
        a, bub = thinks(s, MathTex(r"\infty\,{?}", color=SIGMA_COLOR).scale(1.2), side=RIGHT)   # left would cover the 1/8 label
        self.play(a)
        self.play(blink_once(s))
        self.play(face_room(s))
        self.wait(0.35)

        # Keep the track and the actual glyphs from the race.
        self.next_slide()
        self.play(LayerFadeOut(bub), series[-1].animate.set_color(INK), run_time=0.5)
        self.play(change_pose(s, "sakin", look_at=line), run_time=0.55)
        markings.add(left, achilles, tortoise).clear_updaters()
        self.play(LayerFadeOut(markings), run_time=0.7)
        equation = VGroup(*terms, series[1], series[3], *series[5:])
        self.felsefe(s, line, equation)
        self.kare(s, line, equation, terms, series)

    def felsefe(self, s, line, equation):
        # Follow the same path twice: the steps have no last member, the road has an end.
        self.play(line.animate.set_y(0.35).set_width(8.6),
                  equation.animate.scale(0.78).move_to(DOWN * 2.35), run_time=0.85)
        def place(x):
            return line.point_from_proportion(x)

        title = Tex(r"Son bir ad\i m var m\i?").scale(1.28).move_to(UP * 2.64)
        self.play(Write(title), run_time=1.12)
        hops = VGroup()
        start = Dot(place(0), radius=0.083)
        self.play(GrowFromCenter(start), run_time=0.32)
        for k in range(5):
            a, b = place(1 - 2**(-k)), place(1 - 2**(-k-1))
            arc = ArcBetweenPoints(a, b, angle=-2*PI/3, color=BLUE_NEW, stroke_width=4)
            stop = Dot(b, radius=0.066, color=INK)
            hops.add(arc, stop)
            self.play(Create(arc), run_time=0.94 * 0.83**k)
            self.play(arc.animate.set_color(BLUE_DONE), GrowFromCenter(stop), run_time=0.32)
        more = MathTex(r"\ldots", color=BLUE_NEW).scale(1.06).next_to(place(1), UP, buff=0.22)
        self.play(Write(more), run_time=0.5)
        self.play(look(s, more))
        self.wait(0.4)
        self.next_slide()

        question = Tex(r"Peki, yolun sonu var m\i?").scale(1.28).move_to(title)
        self.play(LayerFadeOut(title, shift=UP*0.12), more.animate.set_color(INK), run_time=0.4)
        self.play(Write(question), run_time=1.18)
        length = Line(place(0), place(1), color=BLUE_NEW, stroke_width=7)
        self.play(Create(length), run_time=1.25)
        end = Dot(place(1), radius=0.105, color=BLUE_NEW)
        self.play(GrowFromCenter(end), length.animate.set_color(BLUE_DONE), run_time=0.42)
        numbers = VGroup(*[MathTex(str(i)).scale(1.23).next_to(place(i), DOWN, buff=0.28)
                           for i in (0, 1)])
        self.play(Write(numbers), run_time=0.66)
        self.play(change_pose(s, "supheci", look_at=end), run_time=0.6)
        self.wait(0.4)
        self.next_slide()
        self.play(LayerFadeOut(VGroup(hops, start, more, question, length, end, numbers)), run_time=0.68)
        self.play(change_pose(s, "sakin", look_at=line), run_time=0.55)

    def kare(self, s, line, equation, terms, series):
        # Act 3. Bend the track into a square, then keep halving the remainder.
        square = Square(side_length=4.3, color=INK, stroke_width=3)
        layout = fit_content(VGroup(square, equation.copy().scale(0.84 / 0.78)).arrange(DOWN, buff=0.56))
        self.play(equation.animate.scale(0.84 / 0.78).move_to(layout[1]), run_time=0.68)
        self.play(look(s, square, run_time=0.28))

        start = line.get_center()
        length = line.width

        def fold(track, t):
            # Four equal links turn together. Limit their span until the ends meet.
            angles = t * PI / 2 * np.array([-1, 0, 1, 2])
            steps = np.column_stack((np.cos(angles), np.sin(angles), np.zeros(4)))
            points = np.vstack((ORIGIN, np.cumsum(steps, axis=0)))
            points -= (points.max(axis=0) + points.min(axis=0)) / 2
            side = interpolate(length / 4, square.width, t ** 5) - 0.64 * np.sin(PI * t) ** 2
            points *= min(side, length / np.ptp(points[:, 0]))
            track.set_points_as_corners(points + interpolate(start, square.get_center(), t))

        self.play(UpdateFromAlphaFunc(line, fold, rate_func=smooth), run_time=2.1)
        self.wait(0.3)

        # One cut per tap. Leave the last eighth open for the room to reason about.
        labels = VGroup()
        pieces = halving_pieces(square, 20)
        for k, (term, piece) in enumerate(zip(terms, pieces)):
            self.next_slide()
            self.play(look(s, term, run_time=0.24))
            self.play(term.animate.set_color(BLUE_NEW), run_time=0.3)
            label = term.copy().set_z_index(3)
            labels.add(label)
            self.add(label)
            follow(s, label)
            self.play(label.animate(path_arc=-PI / 7).move_to(piece),
                      term.animate.set_color(INK), run_time=0.86)
            stop_following(s)
            piece.set_fill(BLUE_NEW, 1).set_stroke(INK, 2)
            self.play(GrowFromCenter(piece), label.animate.set_color(WHITE), run_time=0.6)
            self.wait(0.32)
            self.play(piece.animate.set_fill(BLUE_DONE, 1), label.animate.set_color(INK),
                      run_time=0.42)
        self.play(look(s, series[6], run_time=0.28))
        self.play(series[6].animate.set_color(BLUE_NEW), run_time=0.36)
        self.wait(0.3)

        self.next_slide()
        self.play(LayerFadeOut(labels), series[6].animate.set_color(INK), run_time=0.6)
        for i in range(3, 9):
            pieces[i].set_stroke(INK, 2).set_fill(BLUE_NEW, 1)
            self.play(GrowFromCenter(pieces[i]), run_time=0.42 * 0.82 ** (i - 3))
            self.play(pieces[i].animate.set_fill(BLUE_DONE), run_time=0.16)

        arrow = slide_ink("kose-ok")
        self.play(look(s, square.get_corner(DR), run_time=0.28))
        self.play(LayerFadeIn(arrow), run_time=0.52)
        self.wait(0.35)
        self.next_slide()
        self.play(LayerFadeOut(arrow), run_time=0.42)
        # A local zoom inside the frame, anchored to the unfinished corner.
        corner = square.get_corner(DR)
        tiles = VGroup(*pieces)
        bounds = [(p.get_corner(UL) - corner, p.get_corner(DR) - corner) for p in tiles]
        self.add(tiles)
        def magnify(group, t):
            factor = 2 ** (5 * t)
            for i, (tile, (a, b)) in enumerate(zip(group, bounds)):
                lo, hi = (np.clip(v * factor, [-square.width, 0, 0], [0, square.height, 0])
                          for v in (a, b))
                if min(hi[0] - lo[0], lo[1] - hi[1]) < 0.0001 or i > 8 + 11 * t:
                    tile.set_opacity(0)
                    continue
                tile.set_points_as_corners([corner + v for v in
                    (lo, [hi[0], lo[1], 0], hi, [lo[0], hi[1], 0], lo)])
                tile.set_stroke(INK, 2, opacity=1).set_fill(BLUE_DONE, 1)
                if i >= 9:
                    tile.set_fill(interpolate_color(ManimColor(BLUE_NEW), ManimColor(BLUE_DONE),
                                                    min(1, 8 + 11 * t - i)), 1)

        self.play(UpdateFromAlphaFunc(tiles, magnify), run_time=4.6)
        self.wait(0.35)
        self.next_slide()
        self.play(UpdateFromAlphaFunc(tiles, lambda m, t: magnify(m, 1 - t)), run_time=1.85)
        whole = square.copy().set_fill(BLUE_DONE, 1)
        self.play(LayerFadeIn(whole), run_time=0.75)
        self.remove(tiles, line)
        one = MathTex("1", color=BLUE_NEW).scale(1.25).move_to(series[-1])
        self.play(ReplacementTransform(series[-1], one), run_time=0.68)
        self.play(change_pose(s, "saskin", look_at=one), run_time=0.52)
        self.wait(0.8)
        self.play(change_pose(s, "emin", look_at=one), run_time=0.5)

        # Back on the track, cover the same unit in one continuous run.
        self.next_slide()
        self.play(change_pose(s, "sakin", look_at=whole), run_time=0.5)
        track = Line(LEFT * 4, RIGHT * 4).shift(DOWN * 0.4)
        self.play(LayerFadeOut(equation[:-1]), one.animate.next_to(track.get_end(), DOWN, buff=0.28),
                  run_time=0.65)
        self.play(ReplacementTransform(whole, track), run_time=0.95)
        zero = MathTex("0").scale(1.25).next_to(track.get_start(), DOWN, buff=0.28)
        hero, turtle = runner("running", RUNNER_H), runner("turtle", TORTOISE_H)
        hero.shift(track.get_start() - foot(hero))
        turtle.shift(track.get_end() - foot(turtle))
        self.play(Write(zero), LayerFadeIn(hero, scale=0.6), LayerFadeIn(turtle, scale=0.6), run_time=0.65)
        self.wait(0.3)
        self.next_slide()
        self.play(look(s, hero))
        follow(s, hero)
        def run(m, t):
            m.shift(track.point_from_proportion(t) + UP * 0.11 * np.sin(8 * PI * t) ** 2 - foot(m))
        self.play(UpdateFromAlphaFunc(hero, run, rate_func=rate_functions.ease_in_out_sine), run_time=2.65)
        stop_following(s)
        self.play(change_pose(s, "sevincli", look_at=hero), run_time=0.48)
        self.wait(0.85)
        # Leave the finish visible while the class discusses the run.


def handoff():
    track = Line(LEFT * 4, RIGHT * 4).shift(DOWN * 0.4)
    zero = MathTex("0").scale(1.25).next_to(track.get_start(), DOWN, buff=0.28)
    mark = MathTex("1", color=BLUE_NEW).scale(1.25).next_to(track.get_end(), DOWN, buff=0.28)
    hero, turtle = runner("running", RUNNER_H), runner("turtle", TORTOISE_H)
    for character in (hero, turtle):
        character.shift(track.get_end() - foot(character))
    watcher = sigma("sevincli", h=1.5, at=SIGMA_AT, look_at=hero)
    return mark, watcher, VGroup(track, zero, turtle, hero)


def formula(*parts, y=0, size=1.25, width=10.6):
    m = MathTex(*parts).scale(size)
    if m.width > width:
        m.scale_to_fit_width(width)
    return m.move_to(UP * y)


class Devam(LayerSlide):
    """Acts 4–8 and the closing question. Each act inherits the previous stage."""
    skip_reversing = True

    def construct(self):
        mark, self.s, track = handoff()
        self.add(track, mark, self.s)
        self.play(LayerFadeOut(track), mark.animate.set_color(INK), run_time=0.64)
        self.pose("sakin", mark)
        self.grandi(mark)
        self.yaklasmak()
        self.ondalik()
        self.harmonik()
        self.basel()
        self.kapanis()

    def pose(self, name, target, duration=0.56):
        self.play(change_pose(self.s, name, look_at=target.get_center()), run_time=duration)

    def write(self, m, duration=1):
        self.play(Write(m), run_time=duration)
        m.set_stroke(width=0)
        return m

    def pause(self):
        self.wait(0.3)
        self.next_slide()

    def clear_stage(self, *keep):
        # Reassemble any groups split by a glyph animation before clearing the stage.
        keep = (self.s, self.corner_logo, *keep)
        self.add(*keep)
        rest = [m for m in self.mobjects if m not in keep]
        if rest:
            self.play(*[LayerFadeOut(m) for m in rest], run_time=0.55)

    def grandi(self, mark):
        q = formula("1", "-1+1-1+1-1+", r"\cdots", "=", "{?}", y=2.42, size=1.45)
        q[-1].set_color(BLUE_NEW)
        self.play(ReplacementTransform(mark, q[0]), run_time=0.72)
        self.write(q[1:], 1.5)
        self.pose("emin", q)
        self.pause()
        self.play(q[-1].animate.set_color(INK), run_time=0.28)
        # Two readings of the very same signs. Both are conjectures.
        zero = formula(r"(1-1)+(1-1)+(1-1)+\cdots", r"\overset{?}{=}", "0", y=1.01, size=1.14)
        zero.set_color(SIGMA_COLOR)
        self.write(zero[:-1], 1.85)
        self.write(zero[-1], 0.56)
        self.pose("sevincli", zero[-1])
        self.wait(0.8)
        self.pause()
        rival = integral("supheci", h=1.32, at=[-4.49, -3.35, 0], look_at=zero)
        self.play(from_edge(rival, LEFT))
        self.play(look(self.s, rival))
        one = formula(r"1+(-1+1)+(-1+1)+\cdots", r"\overset{?}{=}", "1", y=-0.32, size=1.14)
        self.play(change_pose(rival, "emin", look_at=one), run_time=0.52)
        one.set_color(INTEGRAL_COLOR)
        self.write(one[:-1], 1.85)
        self.write(one[-1], 0.56)
        self.pose("donmus", one[-1])
        self.play(look(rival, self.s))
        self.pause()

        # Is halfway between the two answers an answer? Let the room decide.
        self.play(LayerFadeOut(zero[:-1]), LayerFadeOut(one[:-1]), run_time=0.52)
        span = Line(LEFT * 2.6, RIGHT * 2.6)
        self.play(zero[-1].animate.next_to(span.get_start(), DOWN, buff=0.24),
                  one[-1].animate.next_to(span.get_end(), DOWN, buff=0.24), run_time=0.84)
        self.play(Create(span), run_time=0.56)
        midpoint = Dot(color=INK, radius=0.105)
        self.play(look(rival, midpoint), look(self.s, midpoint))
        self.play(GrowFromCenter(midpoint), run_time=0.4)
        half = formula(r"\frac12\,{?}", size=1.32, y=-1.18)
        self.write(half, 0.78)
        self.play(change_pose(rival, "karisik", look_at=half), run_time=0.5)
        self.pose("dusunuyor", half)
        self.pause()
        self.play(to_edge(rival, LEFT))
        self.remove(rival)
        self.clear_stage(one[-1])
        self.play(one[-1].animate.set_color(INK), run_time=0.33)
        self.pose("sakin", one[-1])
        self.unit = one[-1]

    def yaklasmak(self):
        seq = formula(r"\frac12+\frac14+\frac18+\cdots", y=2.36)
        axis = Line([-5.25, 0, 0], [5.25, 0, 0])
        target = RIGHT * 1.65
        tick = Line(target + UP * 0.19, target + DOWN * 0.19)
        self.play(self.unit.animate.scale(1.1).next_to(tick, DOWN, buff=0.2), run_time=0.66)
        self.play(Create(axis), Create(tick), run_time=0.76)
        self.write(seq)
        dots = VGroup(*[Dot(target - RIGHT * 12 / 2 ** n, radius=0.086, color=BLUE_DONE)
                        for n in range(1, 19)])
        labs = VGroup()
        for i, tex in enumerate((r"\frac12", r"\frac34", r"\frac78")):
            lab = MathTex(tex).scale(1.1).next_to(dots[i], UP, buff=0.18)
            labs.add(lab)
            self.play(GrowFromCenter(dots[i]), Write(lab), run_time=0.57)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots[3:]], lag_ratio=0.23), run_time=1.35)
        self.pause()

        band = Rectangle(width=2.4, height=1.62, stroke_width=2, color=BLUE_NEW,
                         fill_color=BLUE_NEW, fill_opacity=0.13).move_to(target).set_z_index(-1)
        self.play(LayerFadeOut(labs), run_time=0.42)
        self.play(GrowFromCenter(band), run_time=0.78)
        self.play(dots[3:].animate.set_color(BLUE_NEW), run_time=0.42)
        threshold = formula(r"1\pm 0{,}1", y=-1.78)
        self.write(threshold, 0.6)
        self.pause()
        for power, first in [(1, 7), (2, 10)]:
            if power == 2:
                self.pause()
            self.play(band.animate.stretch(0.1, 0), dots[:first-1].animate.set_color(BLUE_DONE),
                      LayerFadeOut(threshold), run_time=0.82)

            def zoom(group, t):
                for i, d in enumerate(group):
                    x = target[0] - 12 * 10 ** (power - 1 + t) / 2 ** (i + 1)
                    d.set_x(max(-5.35, x)).set_opacity(np.clip((x + 5.35) / 0.32, 0, 1))

            self.play(UpdateFromAlphaFunc(dots, zoom),
                      UpdateFromAlphaFunc(band, lambda b, t: b.stretch_to_fit_width(0.24 * 10 ** t)),
                      run_time=1.55)
            threshold = formula(r"1\pm 0{,}" + "0" * power + "1", y=-1.78)
            self.write(threshold, 0.52)
            self.wait(0.45)
        self.pause()
        self.clear_stage(axis, band, dots, tick, self.unit)
        self.play(LayerFadeOut(band), dots.animate.set_color(BLUE_DONE), run_time=0.54)
        conclusion = formula(r"\frac12+\frac14+\frac18+\cdots", "=", "1", y=2.15)
        self.write(conclusion[:-1], 1.1)
        self.play(TransformFromCopy(self.unit, conclusion[-1].set_color(BLUE_NEW),
                                    path_arc=-PI / 5), run_time=0.78)
        self.pause()

        self.clear_stage(axis)
        alt = formula(r"1-1+1-1+\cdots", y=2.52)
        self.write(alt)
        endpoints = VGroup(*[MathTex(str(i)).scale(1.24).move_to([x, -0.64, 0])
                             for i, x in enumerate((-3, 3))])
        self.write(endpoints, 0.65)
        zone = Rectangle(width=2.05, height=1.6, color=BLUE_NEW, fill_opacity=0.11).shift(3 * RIGHT)
        self.play(GrowFromCenter(zone), run_time=0.5)
        hop = Dot(RIGHT * 3, radius=0.12)
        self.play(GrowFromCenter(hop), run_time=0.32)
        values = formula("1", ",0", ",1", ",0", r",\ldots", y=1.42)
        self.write(values[0], 0.23)
        for i in range(1, 5):
            self.play(hop.animate(path_arc=0.22 * (-1) ** i).set_x(3 * (-1) ** i),
                      Write(values[i]), run_time=0.57)
        self.pause()
        self.play(zone.animate.move_to(ORIGIN), run_time=0.92)
        self.play(hop.animate(path_arc=-0.22).set_x(-3), run_time=0.58)
        self.play(hop.animate(path_arc=0.22).set_x(3), run_time=0.58)
        verdict = formula(r"\text{Toplam yok}", y=-1.86)
        self.write(verdict)
        self.pose("uzgun", verdict)
        self.pause()
        self.clear_stage(axis, endpoints[1])
        self.axis, self.one = axis, endpoints[1]

    def ondalik(self):
        q = formula(r"0{,}999\ldots", r"\overset{?}{=}", "1", y=1.55, size=1.86)
        q[1].set_color(BLUE_NEW)
        self.play(ReplacementTransform(self.one, q[-1]), LayerFadeOut(self.axis), run_time=0.72)
        self.write(q[:-1], 1.1)
        self.pose("supheci", q)
        a, b = thinks(self.s, MathTex("<1", color=SIGMA_COLOR).scale(1.25), side=LEFT)
        self.play(q[1].animate.set_color(INK), run_time=0.28)
        self.play(a)
        self.pause()
        self.play(LayerFadeOut(b), run_time=0.45)
        self.pose("sakin", q)
        expansion = formula(r"0{,}9+0{,}09+0{,}009+\cdots", y=2.3)
        self.play(q.animate.shift(DOWN * 3.72).scale(0.71), run_time=0.73)
        self.write(expansion, 1.26)
        axis = Line(LEFT * 5.1, RIGHT * 5.1)
        ref = RIGHT * 2.45
        self.play(Create(axis), run_time=0.65)
        self.write(MathTex("1").scale(1.25).next_to(ref, DOWN, buff=0.34), 0.32)
        window = Rectangle(width=1.9, height=1.6, color=BLUE_NEW, fill_opacity=0.13).move_to(ref)
        self.play(GrowFromCenter(window), run_time=0.45)
        point = Dot(ref - RIGHT * 6.5, radius=0.105)
        gap = Line(point.get_center(), ref, color=BLUE_NEW, stroke_width=7)
        gap.add_updater(lambda m: m.put_start_and_end_on(point.get_center(), ref))
        self.play(Create(gap), run_time=0.58)
        for n in range(1, 4):
            text = MathTex("0{,}" + "9" * n).scale(1.12)
            text.move_to([(-4.05, 0.65, 1.9)[n-1], 1.09, 0])
            if n == 1:
                self.play(GrowFromCenter(point), Write(text), run_time=0.55)
            else:
                self.play(point.animate.set_x(ref[0] - 65 / 10 ** n).set_color(BLUE_NEW),
                          ReplacementTransform(prev, text), run_time=0.78)
            prev = text
            distance = formula(r"\text{Fark}\quad 0{,}" + "0" * (n-1) + "1", y=-1.2, size=1.07)
            if n == 1:
                self.write(distance, 0.41)
            else:
                self.play(ReplacementTransform(old_distance, distance), run_time=0.39)
            old_distance = distance
            if n < 3:
                self.pause()
        gap.clear_updaters()

        self.pause()
        self.clear_stage(q)
        self.play(q.animate.move_to(UP * 0.75).scale(1.35), run_time=0.72)
        eq = MathTex("=", color=BLUE_NEW).scale(1.8).move_to(q[1]).set_y(q[0].get_y())
        self.play(ReplacementTransform(q[1], eq), run_time=0.57)
        self.pose("sikilmis", eq)
        self.wait(0.8)
        self.pose("emin", eq)
        self.pause()
        self.clear_stage(q[-1])
        self.one = q[-1]

    def harmonik(self):
        q = formula("1", r"+\frac12+\frac13+\frac14+\cdots", "=", "{?}", y=2.78)
        q[-1].set_color(BLUE_NEW)
        self.play(ReplacementTransform(self.one, q[0]), run_time=0.65)
        self.write(q[1:], 1.2)
        self.pose("sakin", q)
        bars = VGroup(*[Rectangle(width=0.77, height=1.80 / n, color=INK,
                                  stroke_width=2, fill_color=BLUE_DONE, fill_opacity=1)
                        for n in range(1, 9)])
        bars.arrange(RIGHT, buff=0.34, aligned_edge=DOWN).move_to(UP * 1.12)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.17), run_time=1.52)
        self.play(q[-1].animate.set_color(INK), run_time=0.28)
        self.pose("emin", q)
        belief = bubble(self.s, MathTex(r"<\infty", color=SIGMA_COLOR), "thinks", LEFT)
        # Shorten the thought trail so the smallest bars stay fully visible.
        shape, text = belief
        for item, fraction in zip((*shape, text), (1, 0.25, 0.62, 1)):
            item.shift(DOWN * 0.42 * fraction)
        self.play(DrawBorderThenFill(shape), run_time=0.72)
        self.write(text, 0.58)
        self.pause()
        self.play(LayerFadeOut(belief), run_time=0.46)
        self.pose("sakin", bars)
        baseline = -0.99
        groups = [(0, 1), (1, 2), (2, 4), (4, 8)]
        dest = [-3.6, -1.2, 1.2, 3.6]
        for j, (first, last) in enumerate(groups):
            chunk = bars[first:last]
            self.play(chunk.animate.set_fill(BLUE_NEW), run_time=0.23)
            stack = chunk.copy().arrange(UP, buff=0)
            stack.move_to([dest[j], baseline, 0], aligned_edge=DOWN)
            self.play(Transform(chunk, stack), run_time=0.65)
            self.play(chunk.animate.set_fill(BLUE_DONE), run_time=0.23)
            if j == 2:
                self.pause()
        ref = DashedLine([-2.32, baseline + 0.90, 0], [4.68, baseline + 0.90, 0],
                         color=BLUE_NEW, dash_length=0.12)
        self.play(Create(ref), run_time=0.67)
        self.pause()
        lower = formula(r"1+\frac12+\frac12+\frac12+\cdots", r"\to\infty",
                        y=-2.13, size=1.14, width=6.8).shift(LEFT * 0.65)
        self.write(lower, 1.36)
        self.pause()
        self.clear_stage(q)
        self.play(ReplacementTransform(q[-1], MathTex(r"\infty", color=BLUE_NEW)
                                       .scale(1.3).next_to(q[-2], RIGHT, buff=0.18)), run_time=0.62)
        caption = formula(r"\text{Terim say\i s\i}", r"\qquad\qquad", r"\text{Toplam}", y=0.97, size=1.04)
        # Keep the two columns aligned as the term count grows.
        caption[0].set_x(-2.25)
        caption[2].set_x(2.25)
        self.write(VGroup(caption[0], caption[2]), 0.6)
        rule = Line([-4.1, 0.43, 0], [4.1, 0.43, 0], stroke_width=2)
        self.play(Create(rule), run_time=0.4)
        totals = np.cumsum(1 / np.arange(1, 12368))
        previous = None
        for bound in [2, 3, 4, 5, 10]:
            n = int(np.searchsorted(totals, bound)) + 1
            value = ">" + str(bound)
            count = VGroup(MathTex(str(n) if n < 1000 else rf"{n//1000}\,{n%1000:03d}").move_to(LEFT * 2.25),
                           MathTex(value).move_to(RIGHT * 2.25)).shift(DOWN * 0.38)
            count.scale(1.26, about_point=count.get_center())
            count[0].set_x(-2.25)
            count[1].set_x(2.25)
            if bound == 10:
                guess = MathTex("{?}", color=BLUE_NEW).scale(1.45).move_to(count[0])
                self.play(LayerFadeOut(previous), run_time=0.35)
                self.write(count[1], 0.36)
                self.write(guess, 0.39)
                self.pose("supheci", guess)
                self.pause()
                self.play(LayerFadeOut(guess), run_time=0.25)
                self.write(count[0], 0.82)
            elif previous is None:
                self.write(count, 0.55)
            else:
                self.play(LayerFadeOut(previous, shift=UP * 0.14), run_time=0.2)
                self.play(LayerFadeIn(count, shift=UP * 0.14), run_time=0.2)
            previous = count
            self.wait(0.35 if bound <= 5 else 0.16)
        self.wait(0.65)
        self.pose("donmus", previous)
        self.pause()
        self.clear_stage(rule)
        self.rule = rule

    def basel(self):
        # Use one scale for both axes. Consecutive bases are 1/n long.
        scale = 2.86
        x0, floor = -4.65, -0.57
        axis = Line([-5.25, floor, 0], [5.25, floor, 0])
        self.pose("sakin", self.rule)
        self.play(ReplacementTransform(self.rule, axis), run_time=0.8)
        lengths, squares, ticks = VGroup(), VGroup(), VGroup()
        x = x0
        for n in range(1, 13):
            w = scale / n
            sq = Square(side_length=w, stroke_width=2, color=INK,
                        fill_color=BLUE_DONE, fill_opacity=1).move_to([x + w/2, floor + w/2, 0])
            squares.add(sq)
            ticks.add(Line([x, floor-0.09, 0], [x, floor+0.09, 0], stroke_width=2))
            if n <= 4:
                txt = "1" if n == 1 else rf"\frac1{{{n}}}"
                lengths.add(MathTex(txt).scale(1.06).move_to([x+w/2, floor-0.73, 0]))
            x += w
        dots = MathTex(r"\ldots").move_to([4.78, floor+0.19, 0])
        self.play(LaggedStart(*[Create(t) for t in ticks], lag_ratio=0.12), run_time=0.85)
        self.write(lengths, 1.25)
        self.pause()
        self.play(LaggedStart(*[GrowFromEdge(sq, DOWN) for sq in squares],
                              lag_ratio=0.27), run_time=2.08)
        self.write(dots, 0.34)
        question = Tex("Toplam alan").scale(1.22)
        ask = MathTex("{?}", color=BLUE_NEW).scale(1.52)
        prompt = VGroup(question, ask).arrange(RIGHT, buff=0.14).move_to(DOWN * 2.62)
        self.write(prompt, 0.83)
        self.pose("supheci", prompt)
        self.pause()

        # Show explicitly how the lengths become areas, before packing them.
        self.play(LayerFadeOut(prompt), run_time=0.42)
        area = formula("1", "+", r"\frac14", "+", r"\frac19", "+", r"\frac1{16}",
                       "+", r"\cdots", "=", "{?}", size=1.21, y=-2.45, width=7.1).shift(LEFT * 0.62)
        self.pose("sakin", squares[0])
        for k, sq in enumerate(squares[:4]):
            if k:
                self.write(area[2*k-1], 0.21)
            self.play(sq.animate.set_fill(BLUE_NEW), run_time=0.28)
            self.write(area[2*k], 0.48)
            self.play(sq.animate.set_fill(BLUE_DONE), run_time=0.24)
            if k == 1:
                self.pause()
        self.write(area[7:-1], 0.58)
        self.write(area[-1].set_color(BLUE_NEW), 0.36)
        self.pause()

        # Each square stretches without gaining any area: width x height = side².
        self.play(LayerFadeOut(VGroup(axis, ticks, lengths, dots)),
                  area[-1].animate.set_color(INK), run_time=0.55)
        origin = np.array([-scale * PI**2 / 12, -0.56, 0])
        # The first square stays put until there is room to centre the packed block.
        cursor = squares[0].get_corner(DR)
        for n, tile in enumerate(squares[1:], 2):
            side = scale / n
            anchor = tile.get_corner(DL).copy()
            dest = cursor.copy()
            def stretch(m, t):
                height = side * n ** t
                width = side * side / height
                bottom = interpolate(anchor, dest, t)
                m.set_points_as_corners([bottom + v for v in
                    (ORIGIN, UP * height, UP * height + RIGHT * width, RIGHT * width, ORIGIN)])
                m.set_fill(interpolate_color(ManimColor(BLUE_DONE), ManimColor(BLUE_NEW),
                                             there_and_back(t)), 1)
            self.play(UpdateFromAlphaFunc(tile, stretch), run_time=max(0.24, 2.7/n))
            cursor += RIGHT * scale / (n*n)
            if n == 2:
                self.pause()
        shift = origin - squares[0].get_corner(DL)
        self.play(squares.animate.shift(shift), run_time=0.83)
        cursor += shift
        tail = MathTex(r"\ldots").next_to(squares[-1], RIGHT, buff=0.15)
        self.write(tail, 0.35)
        unit_brace = Brace(squares[0], DOWN, color=INK, buff=0.12)
        unit_label = MathTex("1").scale(1.13).next_to(unit_brace, DOWN, buff=0.08)
        self.play(GrowFromCenter(unit_brace), run_time=0.46)
        self.write(unit_label, 0.32)
        self.play(area[-1].animate.set_color(BLUE_NEW), run_time=0.34)
        self.pose("dusunuyor", area)
        self.pause()

        # The remaining infinitely many strips fill the small gap. This is a reveal,
        # not a derivation of the Basel sum.
        remainder = scale * (PI**2 / 6 - sum(1 / n**2 for n in range(1, 13)))
        strip = Rectangle(width=remainder, height=scale, stroke_width=1.4, color=INK,
                          fill_color=BLUE_DONE, fill_opacity=1).move_to(cursor, aligned_edge=DL)
        self.play(LayerFadeOut(VGroup(tail, unit_brace, unit_label)), GrowFromEdge(strip, LEFT), run_time=0.65)
        result = formula(r"\frac{\pi^2}{6}", size=1.36).set_color(BLUE_NEW)
        lhs = area[:-1]
        answer = VGroup(lhs.copy(), result).arrange(RIGHT, buff=0.19).move_to(LEFT * 0.65 + DOWN * 2.05)
        self.play(LayerFadeOut(area[-1]), lhs.animate.move_to(answer[0]), run_time=0.56)
        self.write(result, 1.06)
        self.pose("saskin", result, 0.57)
        self.wait(0.8)
        self.result = result
        self.pause()

    def kapanis(self):
        pi = self.result[0][0]
        self.clear_stage(pi)
        final = formula(r"\pi", r"\;{?}", y=0.66, size=3.45)
        self.play(ReplacementTransform(pi, final[0]), run_time=1.05)
        self.write(final[-1], 0.6)
        self.pose("dusunuyor", final)
        a, b = thinks(self.s, MathTex(r"\pi", color=SIGMA_COLOR).scale(1.25), side=LEFT)
        self.play(a)
        self.pause()
        self.play(LayerFadeOut(b), run_time=0.44)
        # A first glimpse of a circle, only after the unexplained pi appears.
        ring = Circle(radius=1.94, color=BLUE_NEW, stroke_width=4).move_to(final)
        self.play(Create(ring), run_time=1.45)
        self.play(ring.animate.set_color(BLUE_DONE), run_time=0.47)
        credit = Tex("Emoji: Twemoji, CC BY 4.0").scale(0.66).move_to(DOWN * 2.9)
        self.write(credit, 0.82)
        rival = integral("sakin", h=1.32, at=[-4.48, -3.35, 0], look_at=self.s)
        self.play(from_edge(rival, LEFT))
        self.play(look(self.s, rival))
        self.pose("merhaba", final)
        self.play(wave(self.s, times=1, run_time=1.05))
        self.pose("sakin", final)
        self.play(wave(rival, times=1, run_time=1.05))
        self.play(to_edge(rival, LEFT), to_edge(self.s, RIGHT))
        self.remove(rival, self.s)
        self.wait(0.45)
