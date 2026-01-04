"""Metrics calculation and NDVI visualization for mask analysis."""

from typing import List, Tuple
import numpy as np
import pandas as pd
import rasterio
from app.modules.aggregate.tile import MergedCluster

def ndvi_to_rgb(ndvi_value: float, ndvi_min: float = None, ndvi_max: float = None) -> Tuple[int, int, int]:
    """Map NDVI value to RGB color."""
    if ndvi_value < 0.55:
        # Red
        r, g, b = 255, 0, 0
    elif ndvi_value < 0.6:
        # Orange
        r = 255
        g = 255
        b = 0
    else:
        # Green
        r, g, b = 0, 255, 0
    
    return (r, g, b)

def calculate_mask_ndvi(mask : MergedCluster, ndvi: np.ndarray) -> float:
    """Compute mean NDVI within a merged mask."""
    m = np.asarray(mask.mask).astype(bool)
    ys, xs = np.where(m)

    global_xs = xs + mask.x
    global_ys = ys + mask.y

    ndvi_values = ndvi[global_ys, global_xs]

    finite_mask = np.isfinite(ndvi_values)
    if not np.any(finite_mask):
        return float('nan')

    mean_ndvi = float(np.mean(ndvi_values[finite_mask]))
    return mean_ndvi

def calculate_mask_area_px(mask: MergedCluster) -> int:
    """Return mask area in pixels."""
    num_pixels = np.sum(mask.mask)
    return num_pixels

def create_masks_metrics(
    merged_clusters: List[MergedCluster],
    ndvi: np.ndarray,
    pixel_area_m2: float,
    tiff_path: str = None
) -> pd.DataFrame:
    """Calculate per mask metrics."""
    data = []
    
    transform = None
    if tiff_path:
        with rasterio.open(tiff_path) as src:
            transform = src.transform
    
    for idx, mc in enumerate(merged_clusters):
        area_px = calculate_mask_area_px(mc)
        area_m2 = area_px * pixel_area_m2
        mean_ndvi = calculate_mask_ndvi(mc, ndvi)

        if transform is not None:
            lon, lat = transform * (mc.x, mc.y)
        else:
            lon, lat = None, None

        data.append({
            "mask_id": idx,
            "lon": lon,
            "lat": lat,
            "x" : mc.x,
            "y" : mc.y,
            "area_m2": area_m2,
            "mean_ndvi": mean_ndvi
        })
    return pd.DataFrame(data)