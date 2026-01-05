import os
from datetime import datetime
from reportlab.platypus import Paragraph, Image, Spacer, PageBreak, Table
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import numpy as np
import pandas as pd

from app.modules.reporting.chart_generators import ChartGenerator
from app.modules.reporting.pdf_builder import PDFBuilder
from app.modules.reporting.report_translations import get_text
from app.core.resource_path_config import resource_path


class ReportGenerator:
    """Main report generation class."""
    
    def __init__(self, output_folder: str, language: str = "PL"):
        self.language = language
        self.output_folder = os.path.join(output_folder, "report")
        self.pdf_builder = PDFBuilder(language)
        self.chart_generator = ChartGenerator(self.output_folder, language)
        self._ensure_folder()
        self._register_fonts()

    def _ensure_folder(self):
        os.makedirs(self.output_folder, exist_ok=True)

    def _register_fonts(self):
        pdfmetrics.registerFont(
            TTFont("Arial", str(resource_path("app/resources/ARIAL.TTF")))
        )
        pdfmetrics.registerFont(
            TTFont("Arial-Bold", str(resource_path("app/resources/ARIALBD.TTF")))
        )
        pdfmetrics.registerFont(
            TTFont("Arial-Italic", str(resource_path("app/resources/ARIALI.TTF")))
        )
        pdfmetrics.registerFont(
            TTFont("Arial-BoldItalic", str(resource_path("app/resources/ARIALBI.TTF")))
        )

    def create_full_report(self, trees_count: int, area: float, tree_density: float,
                           image_paths_all: dict[str, str], image_paths_selected: dict[str, str],
                           tree_metrics_all=None, tree_metrics_selected=None,
                           rgb_image: np.ndarray = None, ndvi: np.ndarray = None,
                           metadata: list = None, tile_size: int = 1024, overlap: float = 0.1) -> str:
        """Create a complete report and return path to PDF."""
        pdf_path = os.path.join(self.output_folder, "Forester_App_report.pdf")
        self._build_pdf(pdf_path, trees_count, area, tree_density,
                        image_paths_all, image_paths_selected,
                        tree_metrics_all, tree_metrics_selected,
                        rgb_image, ndvi, metadata, tile_size, overlap)
        return pdf_path

    def _build_pdf(self, output_pdf: str, trees_count: int, area: float, tree_density: float,
                   image_paths_all: dict, image_paths_selected: dict,
                   tree_metrics_all=None, tree_metrics_selected=None,
                   rgb_image: np.ndarray = None, ndvi: np.ndarray = None,
                   metadata: list = None, tile_size: int = 1024, overlap: float = 0.1):
        """Build PDF content."""
        elements = []
        
        title_style = self.pdf_builder.create_title_style()
        subtitle_style = self.pdf_builder.create_subtitle_style()
        h1_style = self.pdf_builder.create_h1_style()
        h2_style = self.pdf_builder.create_h2_style()
        bold_text_style = self.pdf_builder.create_bold_text_style()

        def add_heading_level0(text):
            para = Paragraph(f'<b>{text}</b>', h1_style)
            elements.append(para)
            elements.append(Spacer(1, 8))

        def add_heading_level1(text):
            para = Paragraph(text, h2_style)
            elements.append(para)
            elements.append(Spacer(1, 4))

        elements.append(Spacer(1, 12))
        elements.append(Paragraph(get_text("report_title", self.language), title_style))
        elements.append(Paragraph(datetime.now().strftime("%Y-%m-%d"), subtitle_style))
        elements.append(Spacer(1, 20))

        add_heading_level0(get_text("key_information", self.language))
        
        trees_text = get_text("trees_count", self.language, trees_count)
        area_text = get_text("area_ha", self.language, f"{area:.2f}")
        density_text = get_text("tree_density", self.language, f"{tree_density:.2f}") if tree_density is not None else get_text("tree_density_na", self.language)
        
        elements.append(Paragraph(trees_text, bold_text_style))
        elements.append(Paragraph(area_text, bold_text_style))
        elements.append(Paragraph(density_text, bold_text_style))
        elements.append(Spacer(1, 20))

        charts_paths = self._generate_charts(tree_metrics_all, rgb_image, metadata, tile_size, overlap)
        self._add_charts_to_elements(elements, charts_paths)

        elements.append(PageBreak())

        self._add_input_images_section(elements, image_paths_all, add_heading_level0, add_heading_level1)
        self._add_analysis_all_trees_section(elements, image_paths_all, add_heading_level0, add_heading_level1)
        
        has_selected = image_paths_selected and any([
            "labeled_image" in image_paths_selected,
            "rgb_no_bg" in image_paths_selected,
            "ndvi_labeled" in image_paths_selected,
            "ndvi_no_bg" in image_paths_selected
        ])
        
        if has_selected and tree_metrics_selected is not None and len(tree_metrics_selected) < trees_count:
            self._add_selected_trees_section(elements, image_paths_selected, add_heading_level0, add_heading_level1)

        self.pdf_builder.build_pdf(output_pdf, elements)

    def _generate_charts(self, tree_metrics_all, rgb_image, metadata, tile_size, overlap) -> dict:
        """Generate all charts."""
        charts_paths = {}
        if tree_metrics_all is not None and not tree_metrics_all.empty:
            chart_path = self.chart_generator.generate_crown_size_histogram(tree_metrics_all)
            if chart_path:
                charts_paths['crown_histogram'] = chart_path
            
            chart_path = self.chart_generator.generate_ndvi_histogram(tree_metrics_all)
            if chart_path:
                charts_paths['ndvi_histogram'] = chart_path
            
            if rgb_image is not None and metadata is not None:
                chart_path = self.chart_generator.generate_density_heatmap(
                    tree_metrics_all, rgb_image, metadata, tile_size, overlap
                )
                if chart_path:
                    charts_paths['density_heatmap'] = chart_path
        
        return charts_paths

    def _add_charts_to_elements(self, elements: list, charts_paths: dict):
        """Add generated charts to PDF elements."""
        if 'crown_histogram' in charts_paths and 'ndvi_histogram' in charts_paths:
            img1 = Image(charts_paths['crown_histogram'])
            img2 = Image(charts_paths['ndvi_histogram'])
            max_width = (A4[0] - 2*36) / 2
            max_height = A4[1] - 2*72 - 100
            img1.drawWidth, img1.drawHeight = PDFBuilder.scale_to_fit(img1, max_width, max_height)
            img2.drawWidth, img2.drawHeight = PDFBuilder.scale_to_fit(img2, max_width, max_height)
            table = Table([[img1, img2]], colWidths=[max_width, max_width])
            elements.append(table)
            elements.append(Spacer(1, 12))
        else:
            for chart_name in ['crown_histogram', 'ndvi_histogram']:
                if chart_name in charts_paths:
                    img = Image(charts_paths[chart_name])
                    max_width = (A4[0] - 2*36) / 2
                    max_height = A4[1] - 2*72 - 100
                    img.drawWidth, img.drawHeight = PDFBuilder.scale_to_fit(img, max_width, max_height)
                    elements.append(img)
                    elements.append(Spacer(1, 12))

        if 'density_heatmap' in charts_paths:
            img = Image(charts_paths['density_heatmap'])
            max_width = (A4[0] - 2*36)
            max_height = A4[1] - 2*72 - 100
            img.drawWidth, img.drawHeight = PDFBuilder.scale_to_fit(img, max_width, max_height)
            elements.append(img)
            elements.append(Spacer(1, 12))

    def _add_input_images_section(self, elements: list, image_paths: dict, add_h0_func, add_h1_func):
        """Add input images section to PDF."""
        add_h0_func(get_text("input_images", self.language))
        
        if "input_image" in image_paths:
            add_h1_func(get_text("rgb", self.language))
            self._add_image_to_elements(elements, image_paths["input_image"])
            elements.append(PageBreak())
        
        if "ndvi_image" in image_paths:
            add_h1_func(get_text("ndvi", self.language))
            self._add_image_to_elements(elements, image_paths["ndvi_image"])
            elements.append(PageBreak())

    def _add_analysis_all_trees_section(self, elements: list, image_paths: dict, add_h0_func, add_h1_func):
        """Add analysis for all trees section to PDF."""
        add_h0_func(get_text("analysis_all_trees", self.language))
        
        image_keys = ["labeled_image", "ndvi_labeled", "rgb_no_bg", "ndvi_no_bg"]
        labels = [
            (get_text("rgb_with_labels", self.language), "labeled_image"),
            (get_text("ndvi_with_labels", self.language), "ndvi_labeled"),
            (get_text("rgb_without_bg", self.language), "rgb_no_bg"),
            (get_text("ndvi_without_bg", self.language), "ndvi_no_bg")
        ]
        
        for label, key in labels:
            if key in image_paths:
                add_h1_func(label)
                self._add_image_to_elements(elements, image_paths[key])
                elements.append(PageBreak())

    def _add_selected_trees_section(self, elements: list, image_paths: dict, add_h0_func, add_h1_func):
        """Add analysis for selected trees section to PDF."""
        add_h0_func(get_text("analysis_selected_trees", self.language))
        
        labels = [
            (get_text("rgb_with_labels", self.language), "labeled_image"),
            (get_text("ndvi_with_labels", self.language), "ndvi_labeled"),
            (get_text("rgb_without_bg", self.language), "rgb_no_bg"),
            (get_text("ndvi_without_bg", self.language), "ndvi_no_bg")
        ]
        
        for label, key in labels:
            if key in image_paths:
                add_h0_func(label)
                self._add_image_to_elements(elements, image_paths[key])
                elements.append(PageBreak())

    def _add_image_to_elements(self, elements: list, image_path: str):
        """Add an image to PDF elements with proper scaling."""
        img = Image(image_path)
        max_width = A4[0] - 2*72
        max_height = A4[1] - 2*72 - 100
        img.drawWidth, img.drawHeight = PDFBuilder.scale_to_fit(img, max_width, max_height)
        elements.append(img)
