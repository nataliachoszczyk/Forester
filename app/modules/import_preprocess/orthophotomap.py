"""Orthophoto map data loading and preprocessing utilities."""

from collections import defaultdict
import rasterio
import numpy as np
import math
import os
import csv
import shutil
from PySide6.QtGui import QImage, QPixmap
from matplotlib import cm, path
import time
import pickle
from sklearn.decomposition import PCA

class Orthophotomap:
    """Class for processing orthophotomaps into tiles and generating RGB and NDVI images."""

    def __init__(self, path: str, output_path: str, bands : tuple = (3, 2, 1, 4, 5, 6, 7), pca_model_path: str = None):
        """bands: Tuple of band indices to process, where Red=1, Green=2, Blue=3, Red Edge=4, NIR=5, LWIR=6, DEM=7"""
        self.path = path
        self.output_path = os.path.join(os.path.abspath(output_path), ".orthophoto_output")
        self.tmp_path = os.path.join(self.output_path, ".tmp")
        self.bands = bands
        self.rgb_data = None
        self.ndvi_data = None
        self.pca_model_path = pca_model_path

    
    def _normalize_channel(self, channel : np.ndarray, pl = 3, pr = 97):
        """Normalize channel using percentiles."""

        not_minmax_values = (channel != channel.min()) & (channel != channel.max())
        valid_pixels = channel[not_minmax_values]
        if valid_pixels.size == 0:
            return np.zeros_like(channel, dtype=np.float32)
        pl = np.percentile(valid_pixels, pl)
        pr = np.percentile(valid_pixels, pr)

        normalized_channel = np.zeros_like(channel, dtype=np.float32)
        normalized_channel[not_minmax_values] = np.clip((valid_pixels - pl) / (pr - pl), 0, 1)


        return normalized_channel
    

    def _tile_channel(self, channel : np.ndarray, band_num : int, tile_size: int = 1024, overlap: float = .1):
        """Tile a single channel and save tiles to temporary directory."""
        height, width = channel.shape
        overlap_px = int(tile_size * overlap)
        step = tile_size - overlap_px

        x_tiles_num = math.ceil((width - overlap_px) / step)
        y_tiles_num = math.ceil((height - overlap_px) / step)

        metadata = []

        for y in range(y_tiles_num):
            for x in range(x_tiles_num):
                x_start = x * step
                y_start = y * step
                x_stop = min(x_start + tile_size, width)
                y_stop = min(y_start + tile_size, height)

                tile = channel[y_start:y_stop, x_start:x_stop]
                tile_padded = np.zeros((tile_size, tile_size), dtype=channel.dtype)
                tile_padded[:tile.shape[0], :tile.shape[1]] = tile

                filename = f"tile_band{band_num}_x{x:03d}_y{y:03d}.tif"
                filepath = os.path.join(self.tmp_path, filename)


                with rasterio.open(
                    filepath,
                    'w',
                    driver='GTiff',
                    height=tile_size,
                    width=tile_size,
                    count=1,
                    dtype=channel.dtype,
                    compress='lzw'
                ) as dst:
                    dst.write(tile_padded, 1)
            
                metadata.append({
                    "filename": f'tile_x{x:03d}_y{y:03d}.tif',
                    "x_start": int(x_start),
                    "y_start": int(y_start),
                    "x_stop": int(min(x_stop, width)),
                    "y_stop": int(min(y_stop, height)),
                    "width": tile_size,
                    "height": tile_size,
                    "padded": (x_start > width or y_start > height)
                })
        return metadata

    def _perform_pca(self, img: np.ndarray) -> np.ndarray:
        """Perform PCA on the image using pre-trained model."""

        with open(self.pca_model_path, "rb") as f:
            state = pickle.load(f)
        
        pca_model = state["pca_model"]
        pca_stats = state["pca_stats"]
        mins = pca_stats["min"]
        maxs = pca_stats["max"]

        flat_data = img.reshape(-1, img.shape[2])
        pca_data = pca_model.transform(flat_data)

        pca_data = (pca_data - mins) / (maxs - mins + 1e-6)
        pca_data = pca_data * 255.0
        pca_data = np.clip(pca_data, 0, 255)
        pca_data = pca_data.reshape(img.shape[0], img.shape[1], 3)
        return pca_data.astype(np.uint8)

    def _stack_tiles_with_pca(self):
        """Stack tiles from temporary directory into multi-band TIFFs with PCA applied."""
        tile_groups = defaultdict(list)
        for root, _, files in os.walk(self.tmp_path):
            for file in files:
                if file.endswith('.tif'):
                    parts = file.split('_')
                    band_part = parts[1]
                    band_num = int(band_part.replace('band', ''))
                    x_part = parts[2].replace('x', '')
                    y_part = parts[3].replace('y', '').replace('.tif', '')
                    
                    tile_groups[(x_part, y_part)].append((band_num, os.path.join(root, file)))
        for (x_part, y_part), band_files in tile_groups.items():
            band_files.sort(key=lambda x: x[0])
            filename = f"tile_x{x_part}_y{y_part}.tif"
            filepath = os.path.join(self.output_path, filename)

            bands = []
            for band_num, band_file in band_files:
                with rasterio.open(band_file) as src:
                    bands.append(src.read(1))
            stacked_array = np.stack(bands, axis=0)

            # PCA 

            img = np.transpose(stacked_array, (1, 2, 0))
            img_255 = img * 255.0
            img_255 = np.clip(img_255, 0, 255).astype(np.uint8)
            pca_img = self._perform_pca(img_255)
            del stacked_array
            del img
            stacked_array_pca = np.transpose(pca_img, (2, 0, 1))


            with rasterio.open(
                filepath,
                'w',
                driver='GTiff',
                height=stacked_array_pca.shape[1],
                width=stacked_array_pca.shape[2],
                count=stacked_array_pca.shape[0],
                dtype=stacked_array_pca.dtype,
                compress='lzw'
            ) as dst:
                for i in range(stacked_array_pca.shape[0]):
                    dst.write(stacked_array_pca[i], i + 1)
        return
            
    def process(self):
        """Run the orthophotomap processing pipeline."""
        print("starting orthophotomap processing...")
        print("creating directories...")
        os.makedirs(self.output_path, exist_ok=True)
        os.makedirs(self.tmp_path, exist_ok=True)

        #get bands for visualization and ndvi
        print("processing orthophotomap...")
        r_idx = self.bands[0]
        g_idx = self.bands[1]
        b_idx = self.bands[2]
        nir_idx = self.bands[3]

        start = time.time()
        with rasterio.open(self.path) as src:
            if src.count != 7: 
                raise ValueError(f"Expected 7 bands but found {src.count} bands.")
            self.rgb_data = np.zeros((src.height, src.width, 3), dtype=np.float32)
            for band_num in range(1, src.count + 1):
                print(f"Processing band {band_num}...")
                channel = src.read(band_num)
                if band_num == r_idx:
                    self.rgb_data[..., 0] = channel.astype(np.float32)
                elif band_num == g_idx:
                    self.rgb_data[..., 1] = channel.astype(np.float32)
                elif band_num == b_idx:
                    self.rgb_data[..., 2] = channel.astype(np.float32)
                elif band_num == nir_idx:
                    nir_channel = channel.astype(np.float32)
                    ndvi_numerator = nir_channel - self.rgb_data[..., 0]
                    ndvi_denominator = nir_channel + self.rgb_data[..., 0]
                    ndvi_denominator[ndvi_denominator == 0] = 1e-5  
                    self.ndvi_data = ndvi_numerator / ndvi_denominator

                print(" normalizing channel...")
                normalized_channel = self._normalize_channel(channel)
                del channel

                print(" tiling channel...")
                metadata = self._tile_channel(normalized_channel, band_num, tile_size=1024, overlap=0.1)
                del normalized_channel  

        metadata_path = os.path.join(self.output_path, "tiles_metadata.csv")
        with open(metadata_path, "w", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=metadata[0].keys())
            writer.writeheader()
            writer.writerows(metadata)
        end = time.time()
        print(f" Orthophotomap processing time: {end - start:.2f} seconds")

        print(" stacking tiles...")
        start = time.time()
        self._stack_tiles_with_pca()
        end = time.time()
        print(f" Tile stacking time: {end - start:.2f} seconds")
        print("cleaning up temporary files...")
        shutil.rmtree(self.tmp_path)
        print("Orthophotomap processing completed.")

    def get_rgb_numpy(self):
        if self.rgb_data is None:
            raise ValueError("No image data loaded")

        rgb = self.rgb_data
        flat = rgb.ravel()

        uniq = np.unique(flat)
        if uniq.size >= 2:
            global_max = float(uniq[-2])
        else:
            global_max = float(uniq[-1])

        if global_max == 0:
            scale = 1.0
        else:
            scale = 255.0 / global_max

        rgb_uint8 = np.clip(rgb * scale, 0, 255).astype(np.uint8)

        return rgb_uint8

    def get_qpixmap(self) -> QPixmap:
        rgb_uint8 = self.get_rgb_numpy()
        h, w, _ = rgb_uint8.shape
        qimg = QImage(rgb_uint8.data, w, h, 3 * w, QImage.Format_RGB888)

        return QPixmap.fromImage(qimg)

    def get_ndvi_numpy(self) -> np.ndarray:
        ndvi_uint8 = self.ndvi_data
        return ndvi_uint8

    def get_ndvi_rgb_numpy(self) -> np.ndarray:
        ndvi= self.get_ndvi_numpy()
        ndvi_normalized = (ndvi + 1) / 2
        ndvi_normalized = np.clip(ndvi_normalized , 0, 1).astype(np.float32)
        colormap = cm.get_cmap('RdYlGn')
        ndvi_colored = colormap(ndvi_normalized)
        ndvi_rgb = (ndvi_colored[:, :, :3] * 255).astype(np.uint8)
        return ndvi_rgb

    def get_ndvi_qpixmap(self) -> QPixmap:

        ndvi_rgb = self.get_ndvi_rgb_numpy()
        h, w, _ = ndvi_rgb.shape
        qimg = QImage(ndvi_rgb.data, w, h, 3 * w, QImage.Format_RGB888)
        
        return QPixmap.fromImage(qimg)
    

