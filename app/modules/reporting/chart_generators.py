import os
import sys
import platform
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import warnings
warnings.filterwarnings('ignore')

from app.modules.reporting.report_translations import get_text

matplotlib.rcParams['font.family'] = 'DejaVu Sans'


class ChartGenerator:
    """Generates various charts for the report."""
    
    def __init__(self, output_folder: str, language: str = "PL"):
        self.output_folder = output_folder
        self.language = language
        self.is_windows = platform.system() == 'Windows'
    
    def generate_crown_size_histogram(self, tree_metrics: pd.DataFrame) -> str:
        """Generate crown size histogram and save as PNG."""
        if not self.is_windows:
            return None
            
        try:
            matplotlib.use('Agg')
            fig, ax = plt.subplots(figsize=(6, 4))
            
            ax.hist(tree_metrics['area_m2'], bins=20, color='#2E7D32', edgecolor='black', alpha=0.7)
            ax.set_xlabel('Wielkość korony (m²)' if self.language == "PL" else 'Crown Size (m²)', fontsize=10)
            ax.set_ylabel('Liczba drzew' if self.language == "PL" else 'Number of Trees', fontsize=10)
            ax.set_title('Histogram wielkości koron drzew' if self.language == "PL" else 'Tree Crown Size Distribution', fontsize=12, fontweight='bold')
            ax.set_facecolor('white')
            fig.patch.set_facecolor('white')
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            
            chart_path = os.path.join(self.output_folder, 'crown_histogram.png')
            fig.savefig(chart_path, dpi=100, bbox_inches='tight', facecolor='white')
            plt.close(fig)
            
            return chart_path
        except Exception as e:
            print(f"Error generating crown histogram: {e}")
            return None

    def generate_ndvi_histogram(self, tree_metrics: pd.DataFrame) -> str:
        """Generate NDVI histogram and save as PNG."""
        if not self.is_windows:
            return None
            
        try:
            matplotlib.use('Agg')
            fig, ax = plt.subplots(figsize=(6, 4))
            
            ax.hist(tree_metrics['mean_ndvi'], bins=20, color='#2E7D32', edgecolor='black', alpha=0.7)
            ax.set_xlabel('Indeks NDVI' if self.language == "PL" else 'NDVI Index', fontsize=10)
            ax.set_ylabel('Liczba drzew' if self.language == "PL" else 'Number of Trees', fontsize=10)
            ax.set_title('Histogram indeksu NDVI' if self.language == "PL" else 'NDVI Index Distribution', fontsize=12, fontweight='bold')
            ax.set_facecolor('white')
            fig.patch.set_facecolor('white')
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            
            chart_path = os.path.join(self.output_folder, 'ndvi_histogram.png')
            fig.savefig(chart_path, dpi=100, bbox_inches='tight', facecolor='white')
            plt.close(fig)
            
            return chart_path
        except Exception as e:
            print(f"Error generating NDVI histogram: {e}")
            return None

    def generate_density_heatmap(self, tree_metrics: pd.DataFrame, rgb_image: np.ndarray,
                                  metadata: list, tile_size: int, overlap: float) -> str:
        """Generate density heatmap and save as PNG."""
        if not self.is_windows:
            return None
            
        try:
            matplotlib.use('Agg')
            img_h, img_w = rgb_image.shape[:2]

            bins_x = max(2, img_w // 200)
            bins_y = max(2, img_h // 200)

            density_grid = np.zeros((bins_y, bins_x), dtype=int)

            px_per_bin_x = img_w / bins_x
            px_per_bin_y = img_h / bins_y

            for _, row in tree_metrics.iterrows():
                x = float(row['x'])
                y = float(row['y'])

                bin_x = min(int(x / px_per_bin_x), bins_x - 1)
                bin_y = min(int(y / px_per_bin_y), bins_y - 1)

                if 0 <= bin_x < bins_x and 0 <= bin_y < bins_y:
                    density_grid[bin_y, bin_x] += 1

            has_geographic = 'lon' in tree_metrics.columns and 'lat' in tree_metrics.columns

            if has_geographic:
                lons = tree_metrics['lon'].dropna()
                lats = tree_metrics['lat'].dropna()

                if len(lons) > 0 and len(lats) > 0:
                    lon_min, lon_max = lons.min(), lons.max()
                    lat_min, lat_max = lats.min(), lats.max()
                    extent = [lon_min, lon_max, lat_min, lat_max]
                else:
                    has_geographic = False

            a4_width_inches = 8.27
            a4_height_inches = 11.69
            dpi = 100

            title_margin_ratio = 0.12
            available_height_inches = a4_height_inches * (1 - title_margin_ratio)

            aspect_ratio = bins_x / bins_y

            max_width = a4_width_inches * 0.95
            max_height = available_height_inches * 0.95

            if aspect_ratio > max_width / max_height:
                fig_width_inches = max_width
                fig_height_inches = max_width / aspect_ratio
            else:
                fig_height_inches = max_height
                fig_width_inches = max_height * aspect_ratio

            fig = plt.figure(figsize=(fig_width_inches, fig_height_inches), dpi=dpi)
            ax = fig.add_axes([0.12, 0.12, 0.8, 0.8])

            if has_geographic:
                im = ax.imshow(
                    density_grid,
                    cmap='YlGn',
                    origin='upper',
                    aspect='auto',
                    extent=extent,
                    interpolation='nearest'
                )

                ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.5f}'))
                ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:.5f}'))

                ax.yaxis.set_major_locator(plt.MaxNLocator(nbins=max(1, bins_y // 2 + 1)))
                ax.xaxis.set_major_locator(plt.MaxNLocator(nbins=max(1, bins_x // 3 + 1)))

                ax.set_xlabel(
                    get_text("longitude", self.language),
                    fontsize=11,
                    fontweight='bold'
                )
                ax.set_ylabel(
                    get_text("latitude", self.language),
                    fontsize=11,
                    fontweight='bold'
                )
            else:
                im = ax.imshow(
                    density_grid,
                    cmap='YlGn',
                    origin='upper',
                    aspect='auto',
                    interpolation='nearest'
                )
                ax.set_xlabel(
                    get_text("x_bins", self.language),
                    fontsize=11,
                    fontweight='bold'
                )
                ax.set_ylabel(
                    get_text("y_bins", self.language),
                    fontsize=11,
                    fontweight='bold'
                )

            ax.set_title(
                get_text("heatmap_title", self.language),
                fontsize=14,
                fontweight='bold',
                pad=15
            )

            max_value = int(density_grid.max())
            
            cbar = fig.colorbar(
                im,
                ax=ax,
                fraction=0.046,
                pad=0.04,
                aspect=20
            )

            if max_value > 0:
                ticks = np.arange(0, max_value + 1)
                cbar.set_ticks(ticks)
                cbar.set_ticklabels([str(int(t)) for t in ticks])

            cbar.set_label(
                get_text("heatmap_colorbar", self.language),
                fontsize=10,
                fontweight='bold'
            )
            cbar.ax.tick_params(labelsize=9)

            ax.grid(True, alpha=0.2, linestyle='--', linewidth=0.5, color='gray')
            ax.set_axisbelow(True)

            ax.tick_params(axis='both', labelsize=9)
            for spine in ax.spines.values():
                spine.set_visible(True)
                spine.set_linewidth(1)

            fig.patch.set_facecolor('white')
            ax.set_facecolor('white')

            chart_path = os.path.join(self.output_folder, 'density_heatmap.png')
            fig.savefig(
                chart_path,
                dpi=dpi,
                bbox_inches='tight',
                facecolor='white',
                edgecolor='none',
                pad_inches=0.1
            )
            plt.close(fig)

            print(f"Heatmap generated: {bins_x}×{bins_y} square bins, max trees/bin: {max_value}, image size: {img_w}×{img_h} px")
            return chart_path

        except Exception as e:
            print(f"Error generating density heatmap: {e}")
            import traceback
            traceback.print_exc()
            return None
