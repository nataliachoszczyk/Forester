"""End-to-end analysis pipeline for mask aggregation and processing."""

from typing import List
import json
import os
import numpy as np
import rasterio
import math
import time

from app.modules.aggregate.tile import TileMask, MergedCluster
from app.modules.aggregate.clustering import build_mask_graph, find_connected_components, merge_cluster, build_global_masks, load_metadata_csv
from app.modules.aggregate.metrics import create_masks_metrics, calculate_mask_ndvi, ndvi_to_rgb
from app.modules.aggregate.render import render_masks


class Analysis:
    """End-to-end pipeline for mask deduplication, metrics, and visualization."""
    def __init__(
        self,
        predictions_json_path: str,
        metadata_csv_path: str,
        rgb_image: np.ndarray,
        ndvi = np.ndarray,
        ndvi_rgb_image: np.ndarray = None,
        tiff_path: str = None,
        output_dir: str = None,
        tile_size: int = 1024,
        overlap: float = 0.1,
        iou_thr: float = 0.4
    ):
        self.predictions_json_path = predictions_json_path
        self.metadata_csv_path = metadata_csv_path
        self.rgb_image = rgb_image
        self.ndvi = ndvi
        self.ndvi_rgb_image = ndvi_rgb_image
        self.tiff_path = tiff_path
        self.output_dir = output_dir
        self.tile_size = tile_size
        self.overlap = overlap
        self.iou_thr = iou_thr

        self.merged_masks: List[MergedCluster] = []
        self.trees = 0
        self.area_sqkm = None
        self.area_ha = None
        self.trees_per_sqkm = None
        self.trees_per_ha = None
        self.masks_overlay_image = None
        self.masks_overlay_ndvi_image = None
        self.masks_overlay_image_no_bg = None
        self.masks_overlay_ndvi_image_no_bg = None
        self.tree_metrics = None

    def _calculate_area(self) -> float:
        """Compute pixel area and total scene area."""
        with rasterio.open(self.tiff_path) as src:
            total_pixels = src.width * src.height

            if src.crs is not None and src.crs.is_geographic:
                left, bottom, right, top = src.bounds
                width_deg = right - left
                height_deg = top - bottom
                center_lat = (top + bottom) / 2.0
                height_km = height_deg * 111.32
                lat_radians = math.radians(center_lat)
                width_km = width_deg * 111.32 * math.cos(lat_radians)
                area_sqkm = width_km * height_km
                pixel_area_m2 = (area_sqkm * 1_000_000) / total_pixels
            else:
                pixel_width_m = abs(src.transform.a)
                pixel_height_m = abs(src.transform.e)
                pixel_area_m2 = pixel_width_m * pixel_height_m
                area_sqkm = (pixel_area_m2 * total_pixels) / 1_000_000

            self.area_sqkm = area_sqkm
            self.area_ha = area_sqkm * 100
            return pixel_area_m2

    def filter_and_visualize(self, selected_tree_ids):
        """Filter and render visualizations by selected mask IDs."""
        if not selected_tree_ids:
            filtered_masks = []
        else:
            filtered_masks = [(idx, mask) for idx, mask in enumerate(self.merged_masks) if idx in selected_tree_ids]
        
        self.masks_overlay_image = render_masks(
            self.rgb_image,
            filtered_masks,
            ndvi=self.ndvi,
            alpha=0.4,
            background=True,
        )

        self.masks_overlay_image_no_bg = render_masks(
            self.rgb_image,
            filtered_masks,
            background=False,
        )

        if self.ndvi_rgb_image is not None:
            self.masks_overlay_ndvi_image = render_masks(
                self.ndvi_rgb_image,
                filtered_masks,
                ndvi=self.ndvi,
                alpha=0.3,
                background=True,
                fill_rgb=(0, 0, 0),
                outline_rgb=(0, 0, 0)
            )

            self.masks_overlay_ndvi_image_no_bg = render_masks(
                self.ndvi_rgb_image,
                filtered_masks,
                background=False,
            )

        if self.tree_metrics is not None:
            self.tree_metrics_selected = self.tree_metrics[self.tree_metrics["mask_id"].isin(selected_tree_ids)].copy()

    def run(self):
        """Run the full analysis pipeline."""
        with open(self.predictions_json_path, "r") as f:
            predictions = json.load(f)
        metadata = load_metadata_csv(self.metadata_csv_path)
        
        print(" masks_deduplication...")
        start = time.time()
        global_masks = build_global_masks(predictions, metadata)

        graph = build_mask_graph(
            global_masks,
            iou_thr=self.iou_thr,
            tile_size=self.tile_size,
            overlap=self.overlap
        )

        clusters = find_connected_components(graph)
        
        self.merged_masks = []
        for cluster in clusters:
            mm = merge_cluster(global_masks, cluster)
            if mm:
                self.merged_masks.append(mm)

        end = time.time()
        print(f" Mask deduplication time: {end - start:.2f} seconds")
        
        print(" calculating metrics...")
        start = time.time()
        self.trees = len(self.merged_masks)
        pixel_area_m2 = self._calculate_area()
        self.trees_per_sqkm = self.trees / self.area_sqkm
        self.trees_per_ha = self.trees / self.area_ha

        self.tree_metrics = create_masks_metrics(
            self.merged_masks,
            ndvi=self.ndvi,  
            pixel_area_m2=pixel_area_m2,
            tiff_path=self.tiff_path
        )
        
        end = time.time()
        print(f" Metrics calculation time: {end - start:.2f} seconds")
        
        self.masks_overlay_image = render_masks(
            self.rgb_image,
            self.merged_masks,
            ndvi=self.ndvi,
            alpha=0.4,
            background=True,
        )
        self.masks_overlay_image_all = self.masks_overlay_image.copy()
        
        self.masks_overlay_image_no_bg = render_masks(
            self.rgb_image,
            self.merged_masks,
            background=False,
        )
        self.masks_overlay_image_no_bg_all = self.masks_overlay_image_no_bg.copy()

        if self.ndvi_rgb_image is not None:
            self.masks_overlay_ndvi_image = render_masks(
                self.ndvi_rgb_image,
                self.merged_masks,
                ndvi=self.ndvi,
                alpha=0.3,
                background=True,
                fill_rgb=(0, 0, 0),
                outline_rgb=(0, 0, 0)
            )
            self.masks_overlay_ndvi_image_all = self.masks_overlay_ndvi_image.copy()
            
            self.masks_overlay_ndvi_image_no_bg = render_masks(
                self.ndvi_rgb_image,
                self.merged_masks,
                background=False,
            )
            self.masks_overlay_ndvi_image_no_bg_all = self.masks_overlay_ndvi_image_no_bg.copy()

        print(f" Analysis complete: {self.trees} trees detected.")


