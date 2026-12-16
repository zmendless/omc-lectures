from style import *


class StylePreview(Scene):
    """Still frame showing the palette on the 1/2 + 1/4 + ... = 1 square."""

    def construct(self):
        side = 5
        sq = Square(side).to_edge(LEFT, buff=1.2)
        x0, y0 = sq.get_corner(UL)[:2]

        # Successive halves: alternate cutting vertically and horizontally.
        pieces = []
        x, y, w, h = x0, y0, side, side
        for i in range(8):
            if i % 2 == 0:
                w /= 2
                r = Rectangle(width=w, height=h).move_to([x + w / 2, y - h / 2, 0])
                x += w
            else:
                h /= 2
                r = Rectangle(width=w, height=h).move_to([x + w / 2, y - h / 2, 0])
                y -= h
            pieces.append(r)

        for i, r in enumerate(pieces):
            r.set_fill(BLUE_NEW if i == 2 else BLUE_DONE, opacity=1 if i <= 2 else 0)
        labels = VGroup(
            MathTex(r"\tfrac12").move_to(pieces[0]),
            MathTex(r"\tfrac14").move_to(pieces[1]),
            MathTex(r"\tfrac18", color=PAPER).move_to(pieces[2]),
        ).scale(1.2)

        series = MathTex(r"\tfrac12", "+", r"\tfrac14", "+", r"\tfrac18", "+", r"\cdots").scale(1.4)
        series[4].set_color(BLUE_NEW)
        equals = MathTex("=1").scale(2.2)
        right = VGroup(series, equals).arrange(DOWN, buff=0.5).next_to(sq, RIGHT, buff=1.2)

        self.add(*pieces, sq, labels, right)
