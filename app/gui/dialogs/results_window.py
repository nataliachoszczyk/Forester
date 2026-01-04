"""Results window displaying detected trees."""

from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QLabel, QPushButton, QCheckBox, QAbstractItemView)
from PySide6.QtCore import Qt

class NumericTableWidgetItem(QTableWidgetItem):
    """Table item with numeric sorting."""
    
    def __lt__(self, other):
        try:
            return float(self.text()) < float(other.text())
        except ValueError:
            return self.text() < other.text()
    
    def __le__(self, other):
        try:
            return float(self.text()) <= float(other.text())
        except ValueError:
            return self.text() <= other.text()
    
    def __gt__(self, other):
        try:
            return float(self.text()) > float(other.text())
        except ValueError:
            return self.text() > other.text()
    
    def __ge__(self, other):
        try:
            return float(self.text()) >= float(other.text())
        except ValueError:
            return self.text() >= other.text()

class ResultsWindow(QDialog):
    """Dialog displaying detected trees with selection."""

    def __init__(self, parent, trees, area, density, tree_metrics=None, language="PL"):
        super().__init__(parent)
        self.trees = trees
        self.area = area
        self.density = density
        self.tree_metrics = tree_metrics
        self.language = language
        self.selected_tree_ids = set()
        
        self.setWindowTitle("Wyniki analizy" if language == "PL" else "Analysis Results")
        self.setup_ui()
        self.apply_styles()
        
        if parent:
            parent_size = parent.size()
            new_width = int(parent_size.width() * 0.52)
            new_height = parent_size.height()
            self.resize(new_width, new_height)
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        if self.density is None:
            density_str = "N/A"
        else:
            try:
                density_str = f"{self.density:.2f} / ha"
            except Exception:
                density_str = str(self.density)
        
        if self.area is None:
            area_str = "N/A"
        else:
            try:
                area_str = f"{self.area:.2f}"
            except Exception:
                area_str = str(self.area)
        
        if self.language == "EN":
            summary_text = f"Number of trees: {self.trees}\nArea: {area_str} ha\nTree density: {density_str}"
            select_all_text = "Select all"
        else:
            summary_text = f"Liczba drzew: {self.trees}\nPowierzchnia: {area_str} ha\nZagęszczenie drzew: {density_str}"
            select_all_text = "Zaznacz wszystkie"
        
        summary_label = QLabel(summary_text)
        summary_label.setObjectName("summaryLabel")
        layout.addWidget(summary_label)
        
        if self.tree_metrics is not None and not self.tree_metrics.empty:
            select_all_layout = QHBoxLayout()
            self.select_all_checkbox = QCheckBox(select_all_text)
            self.select_all_checkbox.setObjectName("selectAllCheckbox")
            self.select_all_checkbox.setChecked(True)
            self.select_all_checkbox.stateChanged.connect(self.on_select_all_changed)
            select_all_layout.addWidget(self.select_all_checkbox)
            select_all_layout.addStretch()
            layout.addLayout(select_all_layout)
            
            self.table_widget = self.create_table()
            layout.addWidget(self.table_widget)
            
            for row in range(self.table_widget.rowCount()):
                tree_id = int(self.table_widget.item(row, 1).text())
                self.selected_tree_ids.add(tree_id)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        ok_button = QPushButton("OK")
        ok_button.setObjectName("okButton")
        ok_button.setMaximumWidth(60)
        ok_button.setMaximumHeight(28)
        ok_button.clicked.connect(self.accept)
        button_layout.addWidget(ok_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def on_select_all_changed(self, state):
        if self.select_all_checkbox.isChecked():
            for row in range(self.table_widget.rowCount()):
                checkbox = self.table_widget.cellWidget(row, 0)
                if checkbox:
                    checkbox.blockSignals(True)
                    checkbox.setChecked(True)
                    checkbox.blockSignals(False)
            self.update_selected_trees()
        else:
            for row in range(self.table_widget.rowCount()):
                checkbox = self.table_widget.cellWidget(row, 0)
                if checkbox:
                    checkbox.blockSignals(True)
                    checkbox.setChecked(False)
                    checkbox.blockSignals(False)
            self.selected_tree_ids.clear()
    
    def on_checkbox_changed(self):
        self.update_selected_trees()
    
    def update_selected_trees(self):
        """
        Synchronizes selected_tree_ids set with checkbox states in table.
        Updates "select all" checkbox state (checked/unchecked/partial) based on selection count.
        """
        self.selected_tree_ids.clear()
        for row in range(self.table_widget.rowCount()):
            checkbox = self.table_widget.cellWidget(row, 0)
            if checkbox and checkbox.isChecked():
                tree_id = int(self.table_widget.item(row, 1).text())
                self.selected_tree_ids.add(tree_id)
        
        self.select_all_checkbox.blockSignals(True)
        if len(self.selected_tree_ids) == self.table_widget.rowCount():
            self.select_all_checkbox.setChecked(True)
        elif len(self.selected_tree_ids) == 0:
            self.select_all_checkbox.setChecked(False)
        else:
            self.select_all_checkbox.setCheckState(Qt.PartiallyChecked)
        self.select_all_checkbox.blockSignals(False)
    
    def create_table(self):
        table = QTableWidget()
        table.setObjectName("metricsTable")
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        
        columns = ["checkbox", "mask_id", "lon", "lat", "area_m2", "mean_ndvi"]
        if self.language == "PL":
            column_labels = {
                "checkbox": "",
                "mask_id": "ID",
                "lon": "Długość\ngeograficzna",
                "lat": "Szerokość\ngeograficzna",
                "area_m2": "Powierzchnia (m²)",
                "mean_ndvi": "NDVI"
            }
        else:
            column_labels = {
                "checkbox": "",
                "mask_id": "ID",
                "lon": "Longitude",
                "lat": "Latitude",
                "area_m2": "Area (m²)",
                "mean_ndvi": "NDVI"
            }
        
        table.setColumnCount(len(columns))
        table.setHorizontalHeaderLabels([column_labels.get(col, col) for col in columns])
        header = table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignCenter)
        try:
            header.setFixedHeight(48)
        except Exception:
            pass
        
        table.setRowCount(len(self.tree_metrics))
        
        for row_idx, (_, row_data) in enumerate(self.tree_metrics.iterrows()):
            checkbox = QCheckBox()
            checkbox.setChecked(True)
            checkbox.stateChanged.connect(self.on_checkbox_changed)
            table.setCellWidget(row_idx, 0, checkbox)
            
            for col_idx, col_name in enumerate(columns[1:], start=1):
                value = row_data[col_name]
                
                if col_name == "area_m2":
                    cell_text = f"{float(value):.2f}"
                elif col_name in ["lon", "lat", "mean_ndvi"]:
                    cell_text = f"{float(value):.4f}"
                else:
                    cell_text = str(int(value))
                
                item = NumericTableWidgetItem(cell_text)
                item.setTextAlignment(Qt.AlignCenter)
                table.setItem(row_idx, col_idx, item)
        
        table.resizeColumnsToContents()
        table.setColumnWidth(0, 40)
        table.setColumnWidth(1, 50)
        table.setColumnWidth(2, 80)
        table.setColumnWidth(3, 80)
        table.setColumnWidth(4, 120)
        table.setColumnWidth(5, 120)
        
        table.setSortingEnabled(True)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setSelectionMode(QTableWidget.SingleSelection)
        
        return table
    
    def apply_styles(self):
        style = """
        QDialog {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #181818, stop:0.3 #1a1e1a, stop:0.7 #181d18, stop:1 #151515);
            color: #d8f0d8;
            border: 2px solid #3a4a3a;
            border-radius: 10px;
        }
        
        QLabel#summaryLabel {
            color: #d8f0d8;
            font-weight: 600;
            font-size: 12pt;
            padding: 10px;
            background: rgba(58, 74, 58, 0.3);
            border-radius: 5px;
        }
        
        QCheckBox#selectAllCheckbox {
            color: #d8f0d8;
            font-weight: 600;
            font-size: 11pt;
            spacing: 6px;
        }
        
        QCheckBox#selectAllCheckbox::indicator {
            width: 16px;
            height: 16px;
        }
        
        QCheckBox#selectAllCheckbox::indicator:unchecked {
            background-color: #0d0d0d;
            border: 2px solid #3a4a3a;
            border-radius: 3px;
        }
        
        QCheckBox#selectAllCheckbox::indicator:checked {
            background-color: #2a4a2a;
            border: 2px solid #6a9950;
            border-radius: 3px;
        }
        QCheckBox#selectAllCheckbox::indicator:indeterminate {
            background-color: #2a4a2a;
            border: 2px solid #6a9950;
            border-radius: 3px;
        }
        
        QCheckBox {
            color: #d8f0d8;
            spacing: 6px;
        }
        
        QCheckBox::indicator {
            width: 16px;
            height: 16px;
        }
        
        QCheckBox::indicator:unchecked {
            background-color: #0d0d0d;
            border: 2px solid #3a4a3a;
            border-radius: 3px;
        }
        
        QCheckBox::indicator:checked {
            background-color: #2a4a2a;
            border: 2px solid #6a9950;
            border-radius: 3px;
        }
        QCheckBox::indicator:indeterminate {
            background-color: #2a4a2a;
            border: 2px solid #6a9950;
            border-radius: 3px;
        }
        
        QTableWidget#metricsTable {
            background-color: #0d0d0d;
            alternate-background-color: #151515;
            gridline-color: #2a2a2a;
            border: 1px solid #3a4a3a;
            border-radius: 5px;
        }
        
        QTableWidget#metricsTable::item {
            padding: 5px;
            color: #d8f0d8;
            background-color: #0d0d0d;
        }
        
        QTableWidget#metricsTable::item:selected {
            background-color: #2a4a2a;
            color: #ffffff;
        }
        
        QHeaderView::section {
            background-color: #1d2d1d;
            color: #d8f0d8;
            padding: 5px;
            border: 1px solid #3a4a3a;
            font-weight: 600;
        }
        
        QScrollBar:vertical {
            background-color: #0d0d0d;
            width: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #3a4a3a;
            border-radius: 6px;
            min-height: 20px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #6a9950;
        }
        
        QScrollBar:horizontal {
            background-color: #0d0d0d;
            height: 12px;
            border-radius: 6px;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #3a4a3a;
            border-radius: 6px;
            min-width: 20px;
        }
        
        QScrollBar::handle:horizontal:hover {
            background-color: #6a9950;
        }
        
        QPushButton#okButton {
            padding: 4px 12px;
            border-radius: 6px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1d2d1d, stop:0.5 #1a2a1a, stop:1 #172717);
            border: 2px solid #3a4a3a;
            color: #d8f0d8;
            font-weight: 600;
            font-size: 9pt;
        }
        
        QPushButton#okButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #2a4a2a, stop:0.5 #274b27, stop:1 #2a4a2a);
            border: 2px solid #6a9950;
            color: #ffffff;
        }
        
        QPushButton#okButton:pressed {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1f3f1f, stop:0.5 #1a3a1a, stop:1 #153015);
            border: 2px solid #8BAC4F;
        }
        """
        self.setStyleSheet(style)

def show_results_window(parent, trees, area, density, tree_metrics=None, language="PL"):
    dialog = ResultsWindow(parent, trees, area, density, tree_metrics, language)
    if dialog.exec() == QDialog.Accepted:
        return dialog.selected_tree_ids
    return None

