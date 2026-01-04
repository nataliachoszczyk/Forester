"""Aggregate package for mask deduplication, metrics calculation, and visualization."""

from app.modules.aggregate.aggregate import Analysis
from app.modules.aggregate.tile import TileMask, MergedCluster
from app.modules.aggregate.clustering import build_mask_graph, find_connected_components, merge_cluster, build_global_masks, load_metadata_csv
from app.modules.aggregate.metrics import ndvi_to_rgb, calculate_mask_ndvi, calculate_mask_area_px, create_masks_metrics
from app.modules.aggregate.render import render_masks

__all__ = [
    'Analysis',
    'TileMask',
    'MergedCluster',
    'build_mask_graph',
    'find_connected_components',
    'merge_cluster',
    'build_global_masks',
    'load_metadata_csv',
    'ndvi_to_rgb',
    'calculate_mask_ndvi',
    'calculate_mask_area_px',
    'create_masks_metrics',
    'render_masks',
]
