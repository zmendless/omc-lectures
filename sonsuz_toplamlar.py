"""Lecture: Sonsuz toplamlar. Act 1 example: 1/2 + 1/4 + 1/8 + ... = 1.

No words on screen: the presenter talks over the visuals.

Slides (one click each):
  1. Question appears, the "?" breathes on a loop while the audience argues.
  2. Each term flies into the square and becomes its piece of area.
  3. Camera dives into the corner: pieces keep coming, forever.
  4. Pull back out, "?" becomes 1.
"""
from manim_slides import Slide

from style import *

SIDE = 5.0
N_PIECES = 22
ZOOM = 30


def halving_pieces(square, n):
    """Rectangles of area 1/2, 1/4, ... tiling `square`, alternating vertical/horizontal cuts."""
    x, y = square.get_corner(UL)[:2]
    w = h = square.width
    pieces = []
    for i in range(n):
        if i % 2 == 0:
            w /= 2
            pieces.append(Rectangle(width=w, height=h, stroke_width=2).move_to([x + w / 2, y - h / 2, 0]))
            x += w
        else:
            h /= 2
            pieces.append(Rectangle(width=w, height=h, stroke_width=2).move_to([x + w / 2, y - h / 2, 0]))
            y -= h
    for p in pieces:
        p.set_fill(BLUE_NEW, opacity=0)
    return pieces


class GeometricSeries(Slide, MovingCameraScene):
    def construct(self):
        frame = self.camera.frame
        frame.save_state()

        # 1. The question
        series = MathTex(r"\tfrac12", "+", r"\tfrac14", "+", r"\tfrac18", "+", r"\tfrac1{16}", "+", r"\cdots")
        result = MathTex("=", "?")
        result[1].set_color(BLUE_NEW)
        eq = VGroup(series, result).arrange(RIGHT, buff=0.3).scale(1.6)

        self.play(Write(series), run_time=2.5)
        self.play(Write(result[0]), run_time=0.6)
        self.play(GrowFromCenter(result[1]), run_time=0.8)

        self.next_slide(loop=True)
        self.play(result[1].animate.scale(1.2), rate_func=there_and_back, run_time=1.6)

        # 2. Terms become area
        self.next_slide()
        # Square and equation sit side by side, centered as one composition.
        eq.generate_target()
        eq.target.arrange(DOWN, buff=0.7).scale(0.85)
        sq = Square(SIDE).set_z_index(1)
        fit_content(VGroup(sq, eq.target).arrange(RIGHT, buff=1.4))
        pieces = halving_pieces(sq, N_PIECES)

        # Keep line widths constant on screen while the camera zooms.
        base_width = {m: m.get_stroke_width() for m in (sq, *pieces)}

        def keep_thin(_):
            ratio = frame.width / config.frame_width
            for m, w in base_width.items():
                m.set_stroke(width=w * ratio)

        stroke_keeper = Mobject().add_updater(keep_thin)
        self.add(stroke_keeper)

        self.play(MoveToTarget(eq), run_time=1.2)
        self.play(Create(sq), run_time=1.2)

        # One focus at a time: settle the previous piece, point at the term,
        # then the term becomes its piece of area.
        term_idx = [0, 2, 4, 6]
        labels = []
        for k, i in enumerate(term_idx):
            p = pieces[k]
            if k:
                self.play(
                    pieces[k - 1].animate.set_fill(BLUE_DONE, 1),
                    labels[-1].animate.set_color(INK),
                    series[term_idx[k - 1]].animate.set_color(INK),
                    run_time=0.5,
                )
            self.play(series[i].animate.set_color(BLUE_NEW), run_time=0.5)
            lab = series[i].copy().set(height=min(min(p.width, p.height) * 0.5, 0.9)).move_to(p).set_color(PAPER).set_z_index(2)
            self.add(p)
            self.play(TransformFromCopy(series[i], lab), p.animate.set_fill(BLUE_NEW, 1), run_time=1.3)
            self.wait(0.4)
            labels.append(lab)

        self.play(
            pieces[3].animate.set_fill(BLUE_DONE, 1),
            labels[-1].animate.set_color(INK),
            series[6].animate.set_color(INK),
            run_time=0.5,
        )
        self.play(series[8].animate.set_color(BLUE_NEW), run_time=0.5)

        # The rest arrive faster and faster, with no labels.
        for k in range(4, 10):
            p = pieces[k]
            self.add(p)
            anims = [p.animate.set_fill(BLUE_NEW, 1)]
            if k > 4:
                anims.append(pieces[k - 1].animate.set_fill(BLUE_DONE, 1))
            self.play(*anims, run_time=0.7 * 0.8 ** (k - 4))

        # 3. Dive into the corner: it never ends
        self.next_slide()
        self.add(*pieces[10:])
        corner = sq.get_corner(DR)
        fills = [
            AnimationGroup(pieces[k].animate.set_fill(BLUE_NEW, 1), pieces[k - 1].animate.set_fill(BLUE_DONE, 1))
            for k in range(10, N_PIECES)
        ]
        self.play(frame.animate.scale(1 / ZOOM).move_to(corner), Succession(*fills), run_time=7)
        self.wait(0.5)

        # 4. Pull back: the answer
        self.next_slide()
        self.play(Restore(frame), pieces[-1].animate.set_fill(BLUE_DONE, 1), run_time=2.5)
        self.wait(0.3)
        # All the pieces together are exactly the whole square...
        self.play(
            series[8].animate.set_color(INK),
            *[p.animate.set_fill(BLUE_NEW, 1) for p in pieces],
            run_time=1,
        )
        self.play(*[p.animate.set_fill(BLUE_DONE, 1) for p in pieces], run_time=0.8)
        # ...so the sum is 1.
        one = MathTex("1", color=BLUE_NEW).set(height=result[1].height * 0.9).move_to(result[1])
        self.play(ReplacementTransform(result[1], one), run_time=1)
        self.wait()
