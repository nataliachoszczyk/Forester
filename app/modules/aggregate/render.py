"""Visualization and rendering of mask results and annotations."""

from typing import List, Union, Tuple
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from app.modules.aggregate.tile import MergedCluster
from app.modules.aggregate.metrics import calculate_mask_ndvi, ndvi_to_rgb
from app.core.resource_path_config import resource_path

def render_masks(
    rgb_image: np.ndarray,
    merged_clusters: List[Union[MergedCluster, Tuple[int, MergedCluster]]],
    ndvi: np.ndarray = None,
    alpha: float = 0.35,
    background: bool = True,
    fill_rgb: tuple = (255, 0, 0),
    outline_rgb: tuple = (255, 0, 0),
) -> np.ndarray:
    """Render merged masks on an image."""
    H, W, _ = rgb_image.shape


    if merged_clusters and isinstance(merged_clusters[0], tuple):
        clusters_with_idx = merged_clusters
    else:
        clusters_with_idx = list(enumerate(merged_clusters))

    font_path = str(resource_path("app/resources/ARIAL.TTF"))
    font_size = 20
    font = ImageFont.truetype(str(font_path), font_size)

    if not background:
        result = np.zeros((H, W, 3), dtype=np.uint8)
        result_img = Image.fromarray(result).convert("RGBA")
        line_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        text_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        line_draw = ImageDraw.Draw(line_overlay)
        text_draw = ImageDraw.Draw(text_overlay)

        outline_color = (255, 255, 255, 255)
        text_color = (255, 255, 255, 255)

        for original_idx, mc in clusters_with_idx:
            ys, xs = np.where(mc.mask)
            if ys.size == 0:
                continue

            x1 = mc.x + int(xs.min())
            y1 = mc.y + int(ys.min())
            x2 = mc.x + int(xs.max())
            y2 = mc.y + int(ys.max())

            global_ys = ys + mc.y
            global_xs = xs + mc.x
            result[global_ys, global_xs] = rgb_image[global_ys, global_xs]

            line_draw.rectangle([x1, y1, x2, y2], outline=outline_color, width=2)

            tx, ty = x1 + 2, y1 + 2
            text_draw.text((tx, ty), str(original_idx), font=font, fill=text_color)

        result_img = Image.fromarray(result).convert("RGBA")
        result_img = Image.alpha_composite(result_img, line_overlay)
        result_img = Image.alpha_composite(result_img, text_overlay)

        return np.array(result_img.convert("RGB"))

    if background:
        base_img = Image.fromarray(rgb_image).convert("RGBA")
    else:
        base_img = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    poly_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    line_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    text_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    line_draw = ImageDraw.Draw(line_overlay)
    text_draw = ImageDraw.Draw(text_overlay)

    text_color = (255, 255, 255, 255)

    for original_idx, mc in clusters_with_idx:
        h, w = mc.mask.shape

        if ndvi is not None:
            mean_ndvi = calculate_mask_ndvi(mc, ndvi)
            r, g, b = ndvi_to_rgb(mean_ndvi)
            current_fill_rgb = (r, g, b)
        else:
            current_fill_rgb = fill_rgb

        fill_color = (current_fill_rgb[0], current_fill_rgb[1], current_fill_rgb[2], int(alpha * 255))
        outline_color = (outline_rgb[0], outline_rgb[1], outline_rgb[2], int(alpha * 255 if alpha < 1 else 255))

        color_patch = Image.new("RGBA", (w, h), fill_color)
        mask_patch = Image.fromarray((mc.mask * 255).astype(np.uint8), mode='L')

        poly_overlay.paste(color_patch, (mc.x, mc.y), mask=mask_patch)

        ys, xs = np.where(mc.mask)
        if ys.size > 0:
            x1 = mc.x + int(xs.min())
            y1 = mc.y + int(ys.min())
            x2 = mc.x + int(xs.max())
            y2 = mc.y + int(ys.max())
            line_draw.rectangle([x1, y1, x2, y2], outline=outline_color, width=2)

            tx, ty = x1 + 2, y1 + 2
            text_draw.text((tx, ty), str(original_idx), font=font, fill=text_color)

    comp = Image.alpha_composite(base_img, poly_overlay)
    comp = Image.alpha_composite(comp, line_overlay)
    comp = Image.alpha_composite(comp, text_overlay)

    return np.array(comp.convert("RGB"))