"""Whiskey theme for LeMarcs Bar Management System.

Colors (edit these in one place):
  charcoal  #17120F   page background
  cask      #0E0B09   sidebar
  oak       #211A15   cards and panels
  amber     #C8872F   main accent (buttons, focus)
  gold      #D9A24E   headings and numbers
  cream     #F3E9D8   main text
  parchment #CDBFA8   secondary text
"""

STYLE = """
QWidget {
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 10pt;
    color: #E9DFCF;
    background: #17120F;
}
QLabel { background: transparent; }

/* ---------- Sidebar ---------- */
QFrame#Sidebar {
    background: #0E0B09;
    border-right: 1px solid #2E241B;
}
QFrame#Rule { background: #3A2D22; border: none; }
QLabel#Brand {
    color: #D9A24E;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 24pt;
    font-weight: 600;
}
QLabel#Tagline {
    color: #9C8A72;
    font-size: 8pt;
}
QPushButton#Nav {
    background: transparent;
    color: #CDBFA8;
    text-align: left;
    padding: 12px 14px;
    border: none;
    border-left: 3px solid transparent;
    border-radius: 0px;
    font-weight: normal;
}
QPushButton#Nav:hover {
    background: #1D1611;
    color: #F3E9D8;
}
QPushButton#Nav:checked {
    background: #251B12;
    color: #E3B15F;
    border-left: 3px solid #C8872F;
    font-weight: 600;
}

/* ---------- Headings ---------- */
QLabel#Title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 24pt;
    color: #F3E9D8;
}
QLabel#Subtitle { color: #A89880; }
QLabel#SectionTitle {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 14pt;
    color: #F3E9D8;
}
QLabel#DialogTitle {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 16pt;
    color: #F3E9D8;
}

/* ---------- Cards (dashboard) ---------- */
QFrame#Card {
    background: #211A15;
    border: 1px solid #3A2D22;
    border-radius: 8px;
}
QFrame#Card QLabel { background: transparent; }
QLabel#Number {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 26pt;
    color: #D9A24E;
}

/* ---------- Buttons ---------- */
QPushButton {
    background: #C8872F;
    color: #1A1008;
    padding: 9px 18px;
    border: 1px solid #C8872F;
    border-radius: 4px;
    font-weight: 600;
}
QPushButton:hover { background: #DBA04A; border-color: #DBA04A; }
QPushButton:pressed { background: #A8701F; border-color: #A8701F; }
QPushButton#Secondary {
    background: transparent;
    color: #E3B15F;
    border: 1px solid #6B5233;
}
QPushButton#Secondary:hover { background: #2A1F15; }
QPushButton#Delete {
    background: transparent;
    color: #EE9A92;
    border: 1px solid #7A3B36;
}
QPushButton#Delete:hover { background: #3A1B19; }

/* ---------- Inputs ---------- */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: #241C16;
    color: #F3E9D8;
    border: 1px solid #4A3A2B;
    border-radius: 4px;
    padding: 7px 10px;
    selection-background-color: #C8872F;
    selection-color: #1A1008;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #C8872F;
}
QComboBox::drop-down { border: none; width: 26px; }
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    width: 20px;
    border: none;
    background: #3A2D22;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover,
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {
    background: #4A3A2B;
}
QComboBox QAbstractItemView {
    background: #241C16;
    color: #F3E9D8;
    border: 1px solid #4A3A2B;
    selection-background-color: #3A2A18;
    selection-color: #F6E7CC;
    outline: 0;
}

/* ---------- Tables ---------- */
QTableWidget {
    background: #1B1511;
    alternate-background-color: #211A14;
    color: #E9DFCF;
    border: 1px solid #3A2D22;
    gridline-color: #2E241B;
    selection-background-color: #3A2A18;
    selection-color: #F6E7CC;
    outline: 0;
}
QTableWidget::item { padding: 6px; }
QHeaderView::section {
    background: #2A2018;
    color: #D9A24E;
    padding: 10px;
    border: none;
    border-bottom: 1px solid #4A3A2B;
    font-weight: 600;
}
QTableCornerButton::section { background: #2A2018; border: none; }

/* ---------- Scrollbars ---------- */
QScrollBar:vertical { background: #17120F; width: 12px; margin: 0; }
QScrollBar::handle:vertical {
    background: #4A3A2B;
    border-radius: 6px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #6B5233; }
QScrollBar:horizontal { background: #17120F; height: 12px; margin: 0; }
QScrollBar::handle:horizontal {
    background: #4A3A2B;
    border-radius: 6px;
    min-width: 30px;
}
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }

/* ---------- Tooltips and message boxes ---------- */
QToolTip {
    background: #241C16;
    color: #F3E9D8;
    border: 1px solid #C8872F;
    padding: 4px;
}
QMessageBox { background: #17120F; }
"""
