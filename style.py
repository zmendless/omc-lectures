"""Shared look for every OMC lecture: palette 2f ("Two blues").

Import with `from style import *` at the top of a lecture file.
"""
from manim import *

PAPER = "#f4efe4"      # cream background
INK = "#1f1c19"        # general text and lines
BLUE_DONE = "#b9cbe6"  # light blue: things already explained
BLUE_NEW = "#1f4fd6"   # cobalt: the thing to look at right now

config.background_color = PAPER

# Widest a centered composition may be (frame is ~14.2 wide). Leaves ~1.6 units each side,
# so the touch control pad on the left edge (~1.1 units wide) never covers content.
CONTENT_WIDTH = 11.0


def fit_content(group):
    """Center `group` and shrink it if needed so it clears the control pad."""
    if group.width > CONTENT_WIDTH:
        group.scale_to_fit_width(CONTENT_WIDTH)
    return group.move_to(ORIGIN)

for cls in (Tex, MathTex, Text, MarkupText):
    cls.set_default(color=INK)
for cls in (Line, Arrow, DashedLine, Circle, Square, Rectangle, Polygon, Arc):
    cls.set_default(color=INK, stroke_width=3)
Dot.set_default(color=INK)


LOGO_PATH = __import__("os").path.join(__import__("os").path.dirname(__file__), "assets", "omc_logo.svg")


def omc_logo(height=0.4, color=INK):
    """The OMC wordmark (O, M, C), solid colour, no stroke."""
    return SVGMobject(LOGO_PATH, height=height).set_fill(color, 1).set_stroke(width=0)


# ---------------------------------------------------------------------------
# Corner logo on every slide (chosen 2026-12-14): small, bottom-right, solid muted ink.
# Pinned to the screen, so camera zooms don't move or resize it.
# Every Scene gets it automatically; set `logo = False` on a scene class to leave it off.
LOGO_COLOR = "#c9c0b2"   # lighter ink, solid (no transparency)
LOGO_HEIGHT = 0.32
LOGO_MARGIN = 0.35


def add_corner_logo(scene):
    logo = omc_logo(LOGO_HEIGHT, LOGO_COLOR).set_z_index(100)
    frame = getattr(scene.camera, "frame", None)

    def pin(m):
        if frame is None:
            m.to_corner(DR, buff=LOGO_MARGIN)
            return
        k = frame.width / config.frame_width
        m.set(height=LOGO_HEIGHT * k)
        m.move_to(frame.get_corner(DR) + UL * LOGO_MARGIN * k, aligned_edge=DR)

    pin(logo)
    logo.add_updater(pin)
    scene.add(logo)
    scene.corner_logo = logo
    return logo


_original_setup = Scene.setup


def _setup_with_logo(self):
    _original_setup(self)
    if getattr(self, "logo", True):
        add_corner_logo(self)


Scene.setup = _setup_with_logo
