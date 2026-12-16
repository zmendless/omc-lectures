"""Cairo fades for a whole drawing, including its overlapping paths."""
from itertools import groupby
from manim import Camera, FadeIn, FadeOut
from manim_slides import Slide


class LayerCamera(Camera):
    def display_multiple_non_background_colored_vmobjects(self, vmobjects, pixel_array):
        ctx = self.get_cairo_context(pixel_array)
        # Adjacent items fading together share a surface, even if the scene
        # removed them with separate animations. Respect the original z order.
        for alpha, paths in groupby(vmobjects, lambda m: getattr(m, "_layer_alpha", 1)):
            if alpha <= 0:
                continue
            if alpha < 1:
                ctx.save()
                ctx.push_group()
            for path in paths:
                self.display_vectorized(path, ctx)
            if alpha < 1:
                ctx.pop_group_to_source()
                ctx.paint_with_alpha(alpha)
                ctx.restore()


class LayerSlide(Slide):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, camera_class=LayerCamera, **kwargs)


class _LayerFade:
    def _create_faded_mobject(self, fadeIn):
        # Keep the geometry of Manim's shifted/scaled fade, without changing
        # individual fill or stroke alpha (including translucent artwork).
        direction = -1 if fadeIn and not self.point_target else 1
        return self.mobject.copy().shift(direction * self.shift_vector).scale(self.scale_factor)

    def interpolate_submobject(self, submobject, starting_submobject, target_copy, alpha):
        super().interpolate_submobject(submobject, starting_submobject, target_copy, alpha)
        submobject._layer_alpha = alpha if self.is_introducer() else 1 - alpha
        return self

    def clean_up_from_scene(self, scene):
        super().clean_up_from_scene(scene)
        for part in self.mobject.family_members_with_points():
            part.__dict__.pop("_layer_alpha", None)


class LayerFadeIn(_LayerFade, FadeIn):
    pass


class LayerFadeOut(_LayerFade, FadeOut):
    pass
