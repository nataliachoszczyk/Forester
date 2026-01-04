"""Tile and cluster data structures for mask representation."""

import numpy as np
from typing import Tuple, Optional

class TileMask:
    """A predicted mask tile with global coordinates."""
    def __init__(self, file_path: str, x_0: int, y_0: int, crop_h: int, crop_w: int, bbox: Tuple[int, int, int, int]):
        self.file_path = file_path
        self.x0 = x_0
        self.y0 = y_0
        self.crop_h = crop_h
        self.crop_w = crop_w
        self.bbox = bbox

    @property 
    def mask(self) -> np.ndarray:
        """Load and return the boolean mask."""
        arr = np.load(self.file_path)
        return arr[:self.crop_h, :self.crop_w].astype(bool) 

    def intersect(self, other: "TileMask") -> Optional[Tuple[Tuple[slice, slice], Tuple[slice, slice]]]:
        """Compute overlapping slices between two tile masks."""
        b1 = self.bbox
        b2 = other.bbox
        x1_min, y1_min, x1_max, y1_max = b1
        x2_min, y2_min, x2_max, y2_max = b2

        if x1_max < x2_min or x2_max < x1_min or y1_max < y2_min or y2_max < y1_min:
            return None

        x_overlap_min = max(x1_min, x2_min)
        y_overlap_min = max(y1_min, y2_min)
        x_overlap_max = min(x1_max, x2_max)
        y_overlap_max = min(y1_max, y2_max)

        x1_start = x_overlap_min - self.x0
        y1_start = y_overlap_min - self.y0
        x2_start = x_overlap_min - other.x0
        y2_start = y_overlap_min - other.y0

        w = x_overlap_max - x_overlap_min + 1
        h = y_overlap_max - y_overlap_min + 1

        valid_h = min(h, self.crop_h - y1_start, other.crop_h - y2_start)
        valid_w = min(w, self.crop_w - x1_start, other.crop_w - x2_start)
        
        if valid_h <= 0 or valid_w <= 0:
            return None

        s1 = (slice(y1_start, y1_start + valid_h),
              slice(x1_start, x1_start + valid_w))
        s2 = (slice(y2_start, y2_start + valid_h),
              slice(x2_start, x2_start + valid_w))
              
        return s1, s2
    
    def iou(self, other: "TileMask", slices) -> float:
        """Compute IoU between two masks."""
        s1, s2 = slices
        m1, m2 = self.mask[s1], other.mask[s2]

        inter = np.logical_and(m1, m2).sum()
        if inter == 0:
            return 0.0
        union = np.logical_or(m1, m2).sum()
        return float(inter) / float(union)

class MergedCluster:
    """Merged mask cluster in global coordinates."""
    def __init__(self, mask: np.ndarray, x: int, y: int):
        self.mask = mask
        self.x = x
        self.y = y