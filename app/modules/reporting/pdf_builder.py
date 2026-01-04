import os
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.lib import colors
import pandas as pd

from app.modules.reporting.report_translations import get_text


class PDFBuilder:
    """Builds PDF documents with styled content."""
    
    def __init__(self, language: str = "PL"):
        self.language = language
        self.styles = getSampleStyleSheet()
    
    def build_pdf(self, output_path: str, elements: list):
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        doc.title = get_text("doc_title", self.language)
        doc.author = get_text("doc_author", self.language)
        doc.creator = get_text("doc_creator", self.language)

        def add_page_number(canvas, doc):
            page_num = canvas.getPageNumber()
            text = f"{page_num}"
            canvas.saveState()
            canvas.setFont("Arial", 9)
            canvas.drawRightString(A4[0] - 30, 15, text)
            canvas.restoreState()

        doc.build(elements, onFirstPage=add_page_number, onLaterPages=add_page_number)
    
    def create_title_style(self) -> ParagraphStyle:
        return ParagraphStyle(
            "TitleStyle",
            parent=self.styles["Title"],
            fontName="Arial-Bold",
            fontSize=20,
            leading=24,
            alignment=TA_CENTER,
            spaceAfter=6,
            spaceBefore=6
        )
    
    def create_subtitle_style(self) -> ParagraphStyle:
        return ParagraphStyle(
            "SubtitleStyle",
            parent=self.styles["Normal"],
            fontName="Arial",
            fontSize=12,
            alignment=TA_CENTER,
            spaceAfter=12,
            spaceBefore=6
        )
    
    def create_h1_style(self) -> ParagraphStyle:
        return ParagraphStyle(
            "H1",
            parent=self.styles["Heading1"],
            fontName="Arial-Bold",
            fontSize=16,
            leading=20,
            spaceAfter=8,
            spaceBefore=12
        )
    
    def create_h2_style(self) -> ParagraphStyle:
        return ParagraphStyle(
            "H2",
            parent=self.styles["Heading2"],
            fontName="Arial-Bold",
            fontSize=13,
            leading=16,
            spaceAfter=6,
            spaceBefore=8
        )
    
    def create_bold_text_style(self) -> ParagraphStyle:
        return ParagraphStyle(
            "BoldText",
            parent=self.styles["Normal"],
            fontName="Arial-Bold",
            fontSize=11,
            leading=16,
            alignment=TA_LEFT,
            spaceAfter=3,
            spaceBefore=3
        )
    
    def build_metrics_table(self, tree_metrics: pd.DataFrame) -> Table:
        """Build metrics table from tree data."""
        columns = ["mask_id", "lon", "lat", "area_m2", "mean_ndvi"]
        column_labels = {
            "mask_id": get_text("table_id", self.language),
            "lon": get_text("table_lon", self.language),
            "lat": get_text("table_lat", self.language),
            "area_m2": get_text("table_area", self.language),
            "mean_ndvi": get_text("table_ndvi", self.language)
        }
        
        table_data = [[column_labels.get(col, col) for col in columns]]
        
        for _, row in tree_metrics.iterrows():
            row_data = []
            for col in columns:
                value = row[col]
                
                if col == "area_m2":
                    cell_value = f"{float(value):.2f}"
                elif col in ["lon", "lat", "mask_id"]:
                    cell_value = f"{float(value):.4f}"
                elif col == "mask_id":
                    cell_value = str(int(value))
                else:
                    cell_value = str(value)
                
                row_data.append(cell_value)
            table_data.append(row_data)
        
        table = Table(table_data, colWidths=[40, 60, 60, 100, 100])
        
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ffffff')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#000000')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Arial-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffffff')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#000000')),
            ('FONTNAME', (0, 1), (-1, -1), 'Arial'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#ffffff'), colors.HexColor('#f0f0f0')]),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#000000')),
            ('TOPPADDING', (0, 1), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 5),
        ])
        table.setStyle(style)
        
        return table

    @staticmethod
    def scale_to_fit(img: Image, max_width: float, max_height: float) -> tuple:
        """Scale image to fit within max dimensions while preserving aspect ratio."""
        width, height = img.imageWidth, img.imageHeight
        ratio = min(max_width/width, max_height/height, 1.0)
        return width*ratio, height*ratio
