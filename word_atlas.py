#!/usr/bin/env python3
"""
Word Atlas - the window
=======================

A PyQt6 desktop program that shows the atlas pages as tables, in the
same flat style as Bible Search Lite.  Phase 3 of the plan: the text
atlas.  Pictures come in phase 4.

How it is laid out
------------------
Two tabs.  "Atlas" is the pages, laid out as below and shown first.
"Workbench" (atlas_workbench.py) holds every command-line tool of the
program under menus, with a log; it is there so the tools need no
window of their own, and it stays out of the way until its tab is
clicked.  When atlas.db has not been built yet the window opens on the
Workbench, where Builds makes one.

Top bar    the page kind (Book, Chapter, Word, Kin), the book, the
           chapter, the word, and a Go button; back/forward arrows
           step through the pages already visited (the atlas idea of
           turning pages)
Middle     the page: its title, notes, and one table per section,
           each with its note above and its footer below
Bottom     the verse pane: click any table row and the verses behind
           it appear here, so a number is never more than one click
           from the text that produced it

Clicking works like an atlas:
    a word in any table          opens that word's page (double-click)
    a book row on a word page    shows the word's verses in that book
    a kin chapter                opens that chapter's page (double-click)
    a formula or echo            shows the verses that contain it

Usage:
    python3 word_atlas.py                  the window, on the Atlas tab
    python3 word_atlas.py --workbench      the window, on the Workbench tab

The pages need atlas.db beside this file (build_atlas.py, or the
Workbench's Builds menu, makes it).

Author: Andrew Hopkins (with Claude)
"""

import sys

import importlib
import os

from PyQt6.QtCore import QEvent, QTimer, QProcess, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QKeySequence, QPainter, QPen, QShortcut
from PyQt6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFrame, QHBoxLayout, QInputDialog, QLabel,
                             QLineEdit, QMainWindow, QMessageBox, QPushButton,
                             QScrollArea, QSpinBox, QSplitter, QTabWidget, QTableWidget,
                             QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
                             QHeaderView, QAbstractItemView, QPlainTextEdit, QTreeWidget, QTreeWidgetItem)

# The modules are imported by name, not their contents, so that a
# rebuild can reload them after the rules in atlas_text.py have changed
import atlas_ask
import atlas_help
import atlas_pages
import atlas_query
import atlas_map
import atlas_sections
import atlas_themes
import atlas_text
from atlas_ask import AskError

# The metadata.db backup (passages, books, Septuagint chapter map).  Kept
# optional: if the backup files are missing the window works as before.
try:
    from atlas_backup import MetadataBackup
    from atlas_backup_dialog import MetadataBackupDialog, backup_if_stale
except ImportError:
    MetadataBackup = None

# The Workbench tab: every command-line tool under menus.  Optional in
# the same way: without atlas_workbench.py the window is the pages alone.
try:
    from atlas_workbench import WorkbenchPanel
except ImportError:
    WorkbenchPanel = None

VERSION = atlas_pages.VERSION     # one version for the window and the reports

# ---------------------------------------------------------------------------
# Style: flat, 1 px frames, quiet grey headers, matching Bible Search Lite
# ---------------------------------------------------------------------------

STYLE = """
QMainWindow, QWidget { background-color: #f4f4f4; color: #000000; }
QLabel#title { font-size: 15px; font-weight: bold; padding: 4px 0 0 0; }
QLabel#note { color: #444444; padding: 0 0 2px 0; }
QLabel#section { font-weight: bold; padding: 8px 0 2px 0; }
QLabel#header { background-color: #e6e6e6; color: #333333; padding: 3px 6px;
                border: 1px solid #c8c8c8; font-weight: bold; }
QPushButton { background-color: #e0e0e0; border: 1px solid #999999; padding: 4px 10px;
              border-radius: 2px; }
QPushButton:hover { background-color: #d0d0d0; }
QPushButton:pressed { background-color: #c0c0c0; }
QPushButton:disabled { color: #999999; border-color: #cccccc; }
QComboBox, QLineEdit, QSpinBox { background-color: #ffffff; border: 1px solid #999999;
                                 padding: 3px 4px; border-radius: 2px; }
QTableWidget { background-color: #ffffff; border: 1px solid #c8c8c8; gridline-color: #e8e8e8;
               selection-background-color: #d6e4f5; selection-color: #000000; }
QHeaderView::section { background-color: #e6e6e6; color: #333333; padding: 3px 6px;
                       border: none; border-right: 1px solid #c8c8c8;
                       border-bottom: 1px solid #c8c8c8; }
QTextEdit { background-color: #ffffff; border: 1px solid #c8c8c8; }
QScrollArea { border: none; }
QFrame#line { color: #c8c8c8; }
QTabWidget::pane { border: none; border-top: 1px solid #c8c8c8; }
QTabBar::tab { background-color: #e6e6e6; color: #333333; border: 1px solid #c8c8c8; border-bottom: none;
               padding: 4px 16px; margin-right: 2px; }
QTabBar::tab:selected { background-color: #f4f4f4; color: #000000; }
QTabBar::tab:hover:!selected { background-color: #d8d8d8; }
QMenuBar { background-color: #ececec; border-bottom: 1px solid #c8c8c8; }
QMenuBar::item { background: transparent; padding: 4px 9px; }
QMenuBar::item:selected { background-color: #d6e4f5; }
QMenu { background-color: #ffffff; border: 1px solid #999999; }
QMenu::item { padding: 4px 24px; }
QMenu::item:selected { background-color: #d6e4f5; color: #000000; }
QMenu::item:disabled { color: #999999; }
QMenu::separator { height: 1px; background: #d8d8d8; margin: 3px 6px; }
QPlainTextEdit { background-color: #ffffff; border: 1px solid #c8c8c8; }
"""


def fit_buttons(widget, least=56):
    """
    Give every button under a widget a minimum width of its label (and
    padding), at least `least` pixels, so a crowded row can never squeeze
    a button until its text is cut ("ve as te" for "Save as text").
    Buttons given a fixed width (the ? and the arrows) are left alone.
    """
    for button in widget.findChildren(QPushButton):
        if button.minimumWidth() == button.maximumWidth():
            continue
        button.setMinimumWidth(max(least, button.sizeHint().width()))


class SectionTable(QTableWidget):
    """
    One section of a page as a table.  Remembers the Section it shows
    so a click can find the verse references and the link of a row.
    """

    def __init__(self, section, parent=None):
        super().__init__(len(section.rows), len(section.columns), parent)
        self.section = section
        self.setHorizontalHeaderLabels(section.columns)
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setAlternatingRowColors(False)
        self.setShowGrid(True)
        self.setWordWrap(False)

        for r, row in enumerate(section.rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                if isinstance(value, (int, float)):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.setItem(r, c, item)

        # Size: fit the columns to their contents, and the table to its rows
        self.resizeColumnsToContents()
        header = self.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        # No column wider than this at first; the user can drag it wider
        for c in range(self.columnCount()):
            if self.columnWidth(c) > 360:
                self.setColumnWidth(c, 360)
        self.resizeRowsToContents()
        row_h = self.verticalHeader().defaultSectionSize()
        height = header.height() + row_h * max(len(section.rows), 1) + 4
        self.setFixedHeight(min(height, 620))
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

    def help_at(self, pos):
        """
        The help note for a point of the table (help mode): the section,
        the column under the pointer and what it means, the row it is
        on, and what a click or double-click there does.
        """
        vp = self.viewport().mapFrom(self, pos)
        col = self.horizontalHeader().logicalIndexAt(vp.x())
        row = self.rowAt(vp.y())
        lines = [self.section.title]
        if 0 <= col < self.columnCount():
            heading = self.section.columns[col]
            lines.append(f"Column '{heading}': {atlas_help.column_help(heading, self.section.title)}")
        if 0 <= row < len(self.section.rows):
            first = self.section.rows[row][0]
            lines.append(f"This row: {first}.")
            link = self.section.links[row] if row < len(self.section.links) else None
            refs = self.section.refs[row] if row < len(self.section.refs) else []
            action = []
            if refs or link:
                action.append("Click the row for the verses behind it")
            if link:
                target = "word" if "word" in link else ("chapter" if "chapter" in link else "page")
                action.append(f"double-click to open the {target}'s page")
            if action:
                lines.append("; ".join(action) + ".")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Pictures (phase 4), drawn with Qt's own painter: no extra library
# ---------------------------------------------------------------------------

def heat_colour(share):
    """
    Colour for a heatmap cell, share 0..1: white through pale blue to a
    deep blue.  One hue so the eye reads only "more" and "less".
    """
    share = max(0.0, min(1.0, share))
    # Blend white (255,255,255) toward a deep blue (23, 64, 128)
    r = int(255 - (255 - 23) * share)
    g = int(255 - (255 - 64) * share)
    b = int(255 - (255 - 128) * share)
    return QColor(r, g, b)


class HeatmapWidget(QWidget):
    """
    The echo map: rows (chapters) by columns (partner books), each cell
    shaded by its value.  Click a cell to see the verses behind it.
    """

    CELL_W, CELL_H = 64, 20
    LEFT, TOP = 70, 112         # room for row labels and slanted column labels

    def __init__(self, section, on_cell, on_cell_open=None, parent=None):
        super().__init__(parent)
        self.section = section
        self.on_cell = on_cell
        self.on_cell_open = on_cell_open
        self.hover = None
        self.columns = section.columns[1:]          # first column is the chapter
        self.values = [[float(v or 0) for v in row[1:]] for row in section.rows]
        self.row_labels = [str(row[0]) for row in section.rows]
        self.max_value = max((v for row in self.values for v in row), default=1) or 1
        # Per-column maxima, for shading each column on its own scale so
        # that two dominant partners do not wash out the rest
        self.column_max = [max((row[c] for row in self.values), default=1) or 1
                           for c in range(len(self.columns))]
        self.per_column = False
        # Room for the row labels: chapter numbers need little, book
        # names ("1 Thessalonians") more
        metrics = self.fontMetrics()
        self.LEFT = max(70, max((metrics.horizontalAdvance(l) for l in self.row_labels), default=0) + 14)
        self.setMouseTracking(True)
        self.setFixedSize(self.LEFT + self.CELL_W * len(self.columns) + 12,
                          self.TOP + self.CELL_H * len(self.values) + 12)

    def set_per_column(self, on):
        """Shade each column relative to its own largest cell."""
        self.per_column = bool(on)
        self.update()

    def share(self, r, c):
        """The 0..1 shade of a cell under the current scale, square-rooted."""
        v = self.values[r][c]
        top = self.column_max[c] if self.per_column else self.max_value
        return (v / top) ** 0.5 if top else 0.0

    def cell_at(self, pos):
        """(row, col) under a point, or None."""
        col = int((pos.x() - self.LEFT) // self.CELL_W)
        row = int((pos.y() - self.TOP) // self.CELL_H)
        if 0 <= row < len(self.values) and 0 <= col < len(self.columns):
            return row, col
        return None

    def help_at(self, pos):
        """Help note for the echo map, naming the cell under the pointer."""
        text = atlas_help.PICTURE_HELP["heatmap"]
        cell = self.cell_at(pos)
        if cell:
            r, c = cell
            text += (f"\n\nThis cell: {self.section.rows[r][0]} with {self.columns[c]}, "
                     f"{self.section.value_label} {self.values[r][c]:.0f}.")
        return text

    def mouseMoveEvent(self, event):
        cell = self.cell_at(event.position())
        if cell != self.hover:
            self.hover = cell
            if cell:
                r, c = cell
                self.setToolTip(f"{self.section.rows[r][0]} \u00d7 {self.columns[c]}: "
                                f"{self.section.value_label} {self.values[r][c]:.0f}")
            self.update()

    def leaveEvent(self, event):
        self.hover = None
        self.update()

    def mousePressEvent(self, event):
        cell = self.cell_at(event.position())
        if cell:
            self.on_cell(self.section, cell[0], cell[1] + 1)

    def mouseDoubleClickEvent(self, event):
        """Double-click a cell: turn to that chapter's page, with its synopsis."""
        cell = self.cell_at(event.position())
        if cell and self.on_cell_open:
            self.on_cell_open(self.section, cell[0])

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#ffffff"))
        font = p.font()
        font.setPointSize(9)
        p.setFont(font)

        # Column labels, slanted so long book names fit
        for c, name in enumerate(self.columns):
            x = self.LEFT + c * self.CELL_W + self.CELL_W / 2
            p.save()
            p.translate(x, self.TOP - 6)
            p.rotate(-45)
            p.setPen(QColor("#333333"))
            p.drawText(0, 0, name)
            p.restore()

        # Cells
        for r, row in enumerate(self.values):
            y = self.TOP + r * self.CELL_H
            p.setPen(QColor("#333333"))
            p.drawText(QRectF(0, y, self.LEFT - 8, self.CELL_H),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       self.row_labels[r])
            for c, v in enumerate(row):
                x = self.LEFT + c * self.CELL_W
                rect = QRectF(x, y, self.CELL_W, self.CELL_H)
                # Square-root scale: the heaviest cells would otherwise
                # leave everything else nearly white
                p.fillRect(rect, heat_colour(self.share(r, c)))
                p.setPen(QPen(QColor("#e0e0e0"), 1))
                p.drawRect(rect)
                if v > 0:
                    # Dark text on light cells, light text on dark ones
                    p.setPen(QColor("#ffffff") if self.share(r, c) > 0.6 else QColor("#333333"))
                    p.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"{v:.0f}")
        if self.hover:
            r, c = self.hover
            rect = QRectF(self.LEFT + c * self.CELL_W, self.TOP + r * self.CELL_H,
                          self.CELL_W, self.CELL_H)
            p.setPen(QPen(QColor("#d04000"), 2))
            p.drawRect(rect)
        p.end()


class ThemeStripWidget(QWidget):
    """
    A theme's strip: one cell per chapter of the canon in canonical
    order, wrapped one line per book, each cell coloured by the lift per
    chapter as the heat strips are (blue under ordinary, light grey
    ordinary, red over).  The colour is t = log2(lift) / 2, clamped to
    -1 .. 1, so a lift of 4 or more is full red and 1/4 or less full
    blue; a chapter holding none of the theme is drawn plain (MID).  A short dark tick under a line marks where a section of the
    book begins (atlas_sections.py), so the strip reads a section at a
    time.  Chapters outside the theme's home range are grey.  Click a
    cell for its verses; double-click for the chapter page.
    """

    CELL_W, CELL_H, GAP, TOP = 6, 11, 3, 6
    def __init__(self, section, on_row, on_row_open=None, parent=None):
        super().__init__(parent)
        self.section = section
        self.on_row = on_row
        self.on_row_open = on_row_open
        self.with_borderline = False
        self.hover = None
        # The cells by book, in canonical order: [(book, [cell, ...])]
        self.lines = []
        for cell in section.strip:
            if not self.lines or self.lines[-1][0] != cell["book"]:
                self.lines.append((cell["book"], []))
            self.lines[-1][1].append(cell)
        # Where each book's sections begin (not the first chapter), as stored with the theme
        self.starts = {book: {c["chapter"] for c in cells if c.get("section_start")} for book, cells in self.lines}
        metrics = self.fontMetrics()
        self.LEFT = max((metrics.horizontalAdvance(b) for b, _ in self.lines), default=60) + 12
        widest = max((len(c) for _, c in self.lines), default=1)
        self.setMouseTracking(True)
        self.setFixedSize(self.LEFT + widest * self.CELL_W + 12,
                          self.TOP + len(self.lines) * (self.CELL_H + self.GAP) + 8)

    def set_with_borderline(self, on):
        """Shade by core verses only, or by core plus borderline."""
        self.with_borderline = bool(on)
        self.update()

    def colour(self, cell):
        """
        The cell's colour.  A theme stores each cell's colour when it is
        loaded (atlas_themes.strip_colour): grey outside the home range,
        plain for a chapter with none of the theme, else the lift on the
        blue-grey-red scale.  A cell without a stored colour gets it from
        the same function.
        """
        stored = cell.get("colour_all" if self.with_borderline else "colour_core")
        if stored:
            return QColor(stored)
        value = cell["lift_all"] if self.with_borderline else cell["lift_core"]
        count = cell["all"] if self.with_borderline else cell["core"]
        return QColor(atlas_themes.strip_colour(value, count, cell["in_home"]))

    def cell_at(self, pos):
        """The cell under a point, or None."""
        line = int((pos.y() - self.TOP) // (self.CELL_H + self.GAP))
        col = int((pos.x() - self.LEFT) // self.CELL_W)
        if 0 <= line < len(self.lines) and pos.x() >= self.LEFT and 0 <= col < len(self.lines[line][1]):
            return self.lines[line][1][col]
        return None

    def tip(self, cell):
        """The figures of one chapter, as the tooltip shows them."""
        text = f"{cell['book']} {cell['chapter']}"
        if cell["section"]:
            text += f" ({cell['section']})"
        text += f": {cell['core']} core, {cell['all']} with borderline, of {cell['verses']} verses"
        if cell["in_home"] and cell["lift_core"] is not None:
            text += (f"\nexpected {cell['expected_core']:.2f} core, {cell['expected_all']:.2f} with borderline"
                     f"\nlift {cell['lift_core']:.2f} core, {cell['lift_all']:.2f} with borderline")
        else:
            text += "\noutside the home range: no lift"
        return text

    def help_at(self, pos):
        """Help note for the strip, naming the cell under the pointer."""
        text = atlas_help.PICTURE_HELP.get("theme_strip", "")
        cell = self.cell_at(pos)
        if cell:
            text += "\n\nThis cell: " + self.tip(cell).replace("\n", "; ")
        return text

    def mouseMoveEvent(self, event):
        cell = self.cell_at(event.position())
        if cell is not self.hover:
            self.hover = cell
            self.setToolTip(self.tip(cell) if cell else "")
            self.update()

    def leaveEvent(self, event):
        self.hover = None
        self.update()

    def mousePressEvent(self, event):
        """Click: the chapter's theme verses in the verse pane (a chapter without any shows nothing)."""
        cell = self.cell_at(event.position())
        if cell is not None and cell["position"] in self.section.strip_rows:
            self.on_row(self.section, self.section.strip_rows[cell["position"]])

    def mouseDoubleClickEvent(self, event):
        """Double-click: turn to the chapter's page."""
        cell = self.cell_at(event.position())
        if cell is not None and self.on_row_open and cell["position"] in self.section.strip_rows:
            self.on_row_open(self.section, self.section.strip_rows[cell["position"]])

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#ffffff"))
        font = p.font()
        font.setPointSize(8)
        p.setFont(font)
        for i, (book, cells) in enumerate(self.lines):
            y = self.TOP + i * (self.CELL_H + self.GAP)
            p.setPen(QColor("#333333"))
            p.drawText(QRectF(0, y - 2, self.LEFT - 6, self.CELL_H + 4),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, book)
            for j, cell in enumerate(cells):
                x = self.LEFT + j * self.CELL_W
                p.fillRect(QRectF(x, y, self.CELL_W - 0.5, self.CELL_H), self.colour(cell))
                if cell["chapter"] in self.starts[book]:
                    # A section begins here: a short dark tick under its first cell
                    p.fillRect(QRectF(x, y + self.CELL_H, 1.5, self.GAP), QColor("#2b2b29"))
        if self.hover is not None:
            for i, (book, cells) in enumerate(self.lines):
                if book == self.hover["book"]:
                    j = self.hover["chapter"] - cells[0]["chapter"]
                    rect = QRectF(self.LEFT + j * self.CELL_W - 1, self.TOP + i * (self.CELL_H + self.GAP) - 1,
                                  self.CELL_W + 1, self.CELL_H + 2)
                    p.setPen(QPen(QColor("#d04000"), 1.5))
                    p.drawRect(rect)
        p.end()


class BarChartWidget(QWidget):
    """
    The shadow map as bars: one bar per row (book) in canonical order,
    length from the section's value column.  Old Testament bars in one
    shade, New Testament in another.  Click a bar to see the verses.
    """

    BAR_H = 15
    LEFT, RIGHT, TOP = 120, 60, 8

    def __init__(self, section, atlas, on_row, parent=None):
        super().__init__(parent)
        self.section = section
        self.atlas = atlas
        self.on_row = on_row
        self.hover = None
        col = section.columns.index(section.value_column)
        self.values = [float(row[col] or 0) for row in section.rows]
        self.labels = [str(row[0]) for row in section.rows]
        self.max_value = max(self.values, default=1) or 1
        self.setMouseTracking(True)
        self.setMinimumHeight(self.TOP + self.BAR_H * len(self.values) + 8)
        self.setFixedHeight(self.TOP + self.BAR_H * len(self.values) + 8)

    def row_at(self, pos):
        row = int((pos.y() - self.TOP) // self.BAR_H)
        return row if 0 <= row < len(self.values) else None

    def help_at(self, pos):
        """Help note for the shadow map, naming the bar under the pointer."""
        text = atlas_help.PICTURE_HELP["bars"]
        row = self.row_at(pos)
        if row is not None:
            text += f"\n\nThis bar: {self.labels[row]}, {self.values[row]:.2f} per 1,000 words."
        return text

    def mouseMoveEvent(self, event):
        row = self.row_at(event.position())
        if row != self.hover:
            self.hover = row
            if row is not None:
                self.setToolTip(f"{self.labels[row]}: {self.values[row]:.2f} per 1,000 words")
            self.update()

    def leaveEvent(self, event):
        self.hover = None
        self.update()

    def mousePressEvent(self, event):
        row = self.row_at(event.position())
        if row is not None:
            self.on_row(self.section, row)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#ffffff"))
        font = p.font()
        font.setPointSize(9)
        p.setFont(font)
        width = self.width() - self.LEFT - self.RIGHT
        for i, (label, v) in enumerate(zip(self.labels, self.values)):
            y = self.TOP + i * self.BAR_H
            testament = self.atlas.book_info.get(label, {}).get("testament", "Old")
            colour = QColor("#2f6db5") if testament == "Old" else QColor("#c0722a")
            if self.hover == i:
                colour = colour.darker(130)
            p.setPen(QColor("#333333"))
            p.drawText(QRectF(0, y, self.LEFT - 8, self.BAR_H),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, label)
            length = width * v / self.max_value
            p.fillRect(QRectF(self.LEFT, y + 2, length, self.BAR_H - 4), colour)
            if v > 0:
                p.setPen(QColor("#555555"))
                p.drawText(QRectF(self.LEFT + length + 4, y, self.RIGHT + 40, self.BAR_H),
                           Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, f"{v:.2f}")
            # A faint line separates the testaments
            if label == "Malachi":
                p.setPen(QPen(QColor("#bbbbbb"), 1, Qt.PenStyle.DashLine))
                p.drawLine(int(self.LEFT), int(y + self.BAR_H), self.width() - 4, int(y + self.BAR_H))
        p.end()


class ScatterWidget(QWidget):
    """
    The reach-and-depth chart: one point per word, placed by two of the
    section's columns (x_column across, y_column up), labelled with the
    word.  Click a point for its verses; double-click for its page.
    """

    WIDTH, HEIGHT = 760, 440
    LEFT, RIGHT, TOP, BOTTOM = 56, 24, 16, 40
    OLD = QColor(64, 102, 168)
    NEW = QColor(214, 122, 40)

    def __init__(self, section, on_row, on_row_open=None, parent=None):
        super().__init__(parent)
        self.section = section
        self.on_row = on_row
        self.on_row_open = on_row_open
        self.hover = None
        xi = section.columns.index(section.x_column)
        yi = section.columns.index(section.y_column)
        self.points = [(float(row[xi] or 0), float(row[yi] or 0)) for row in section.rows]
        self.labels = [str(row[0]) for row in section.rows]
        self.x_max = max((p[0] for p in self.points), default=1) or 1
        self.y_max = max((p[1] for p in self.points), default=1) or 1
        self.setMouseTracking(True)
        self.setFixedSize(self.WIDTH, self.HEIGHT)

    # -- geometry ---------------------------------------------------------------------

    def place(self, x, y):
        """Pixel position of a data point.  Depth is drawn on a square-root
        scale so one very deep word does not flatten the rest."""
        w = self.WIDTH - self.LEFT - self.RIGHT
        h = self.HEIGHT - self.TOP - self.BOTTOM
        px = self.LEFT + w * x / self.x_max
        py = self.TOP + h - h * (y / self.y_max) ** 0.5
        return px, py

    def point_at(self, pos):
        """Index of the point nearest the pointer, within 9 px, or None."""
        best, best_d = None, 9.0
        for i, (x, y) in enumerate(self.points):
            px, py = self.place(x, y)
            d = ((pos.x() - px) ** 2 + (pos.y() - py) ** 2) ** 0.5
            if d < best_d:
                best, best_d = i, d
        return best

    def help_at(self, pos):
        """Help note for the chart, naming the point under the pointer."""
        text = atlas_help.PICTURE_HELP["scatter"]
        i = self.point_at(pos)
        if i is not None:
            x, y = self.points[i]
            text += f"\n\nThis point: {self.labels[i]}, reach {x:.0f}%, depth {y:.0f}."
        return text

    # -- mouse ------------------------------------------------------------------------------

    def mouseMoveEvent(self, event):
        i = self.point_at(event.position())
        if i != self.hover:
            self.hover = i
            if i is not None:
                x, y = self.points[i]
                row = self.section.rows[i]
                self.setToolTip(f"{self.labels[i]}: reach {x:.0f}%, depth {y:.0f}, "
                                f"deepest at {row[3]}, count {row[4]}")
            self.update()

    def leaveEvent(self, event):
        self.hover = None
        self.update()

    def mousePressEvent(self, event):
        i = self.point_at(event.position())
        if i is not None:
            self.on_row(self.section, i)

    def mouseDoubleClickEvent(self, event):
        i = self.point_at(event.position())
        if i is not None and self.on_row_open:
            self.on_row_open(self.section, i)

    # -- painting ---------------------------------------------------------------------

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#ffffff"))
        font = p.font()
        font.setPointSize(8)
        p.setFont(font)
        w = self.WIDTH - self.LEFT - self.RIGHT
        h = self.HEIGHT - self.TOP - self.BOTTOM

        # Axes and a light grid, with the quadrant names in grey
        p.setPen(QPen(QColor("#c8c8c8"), 1))
        for frac in (0.25, 0.5, 0.75, 1.0):
            gx = self.LEFT + w * frac
            p.drawLine(int(gx), self.TOP, int(gx), self.TOP + h)
            gy = self.TOP + h - h * frac
            p.drawLine(self.LEFT, int(gy), self.LEFT + w, int(gy))
        p.setPen(QPen(QColor("#333333"), 1))
        p.drawLine(self.LEFT, self.TOP + h, self.LEFT + w, self.TOP + h)
        p.drawLine(self.LEFT, self.TOP, self.LEFT, self.TOP + h)
        p.setPen(QColor("#333333"))
        for frac in (0, 0.25, 0.5, 0.75, 1.0):
            gx = self.LEFT + w * frac
            p.drawText(QRectF(gx - 30, self.TOP + h + 4, 60, 14), Qt.AlignmentFlag.AlignCenter,
                       f"{self.x_max * frac:.0f}%")
            gy = self.TOP + h - h * frac
            p.drawText(QRectF(0, gy - 7, self.LEFT - 6, 14),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{self.y_max * frac * frac:.0f}")
        p.drawText(QRectF(self.LEFT, self.HEIGHT - 18, w, 14), Qt.AlignmentFlag.AlignCenter,
                   f"reach: share of chapters the word occurs in  (depth up the side, square-root scale)")
        p.setPen(QColor("#9a9a9a"))
        p.drawText(QRectF(self.LEFT + 6, self.TOP + 2, 200, 14), Qt.AlignmentFlag.AlignLeft, "local piles")
        p.drawText(QRectF(self.LEFT + w - 206, self.TOP + 2, 200, 14), Qt.AlignmentFlag.AlignRight, "leading words")
        p.drawText(QRectF(self.LEFT + w - 206, self.TOP + h - 16, 200, 14), Qt.AlignmentFlag.AlignRight, "spread words")

        # Points first, then labels placed so they do not overlap: each
        # label tries right, left, above and below its point and takes
        # the first free place; a label with no free place is left off
        # (hovering still names the point).  Most key words are labelled
        # first, so a crowded corner keeps its important names.
        metrics = p.fontMetrics()
        for i, (x, y) in enumerate(self.points):
            px, py = self.place(x, y)
            colour = self.OLD if " H" in self.labels[i] else self.NEW \
                if " G" in self.labels[i] else QColor("#555555")
            r = 5 if i == self.hover else 3.5
            p.setBrush(colour)
            p.setPen(QPen(QColor("#d04000") if i == self.hover else colour, 1))
            p.drawEllipse(QRectF(px - r, py - r, 2 * r, 2 * r))
        # The axis numbers are already on the page: keep labels off them
        taken = [QRectF(0, self.TOP, self.LEFT - 4, h), QRectF(self.LEFT, self.TOP + h, w, self.BOTTOM)]
        for i, (x, y) in enumerate(self.points):
            px, py = self.place(x, y)
            label = self.labels[i]
            tw = metrics.horizontalAdvance(label) + 4
            th = 13
            candidates = [QRectF(px + 6, py - th / 2, tw, th),          # right
                          QRectF(px - 6 - tw, py - th / 2, tw, th),     # left
                          QRectF(px - tw / 2, py - 7 - th, tw, th),     # above
                          QRectF(px - tw / 2, py + 7, tw, th)]          # below
            chosen = None
            for rect in candidates:
                if rect.left() < 2 or rect.right() > self.WIDTH - 2:
                    continue
                if rect.top() < self.TOP - 2 or rect.bottom() > self.TOP + h + 2:
                    continue
                if any(rect.intersects(t) for t in taken):
                    continue
                chosen = rect
                break
            if chosen is None and i != self.hover:
                continue
            if chosen is None:
                chosen = candidates[0]
            taken.append(chosen)
            p.setPen(QColor("#202020") if i == self.hover else QColor("#444444"))
            p.drawText(chosen, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, label)
        p.end()


class PageView(QWidget):
    """The scrolling middle area: title, notes and the section tables."""

    def __init__(self, on_row_clicked, on_row_opened, on_cell_clicked, atlas, parent=None):
        super().__init__(parent)
        self.on_row_clicked = on_row_clicked
        self.on_row_opened = on_row_opened
        self.on_cell_clicked = on_cell_clicked
        self.atlas = atlas
        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.scroll)
        self.body = None
        # The notes under the title, the note above each table and the
        # footers below it.  A wide picture or table can make the page
        # wider than the pane, and a label wrapped to the page's width
        # then runs off the right edge; so these are held to the pane's
        # visible width instead (fit_notes), and re-fitted as it resizes
        self.wrap_labels = []
        self.scroll.viewport().installEventFilter(self)
        self.show_report(None)

    def note_label(self, text):
        """A note, a section's note or a footer line: wrapped, and kept within the visible pane."""
        lab = QLabel(text)
        lab.setObjectName("note")
        lab.setProperty("help", "note")
        lab.setWordWrap(True)
        self.wrap_labels.append(lab)
        return lab

    def fit_notes(self):
        """Hold every note to the width the pane shows, less the page's margins."""
        width = max(200, self.scroll.viewport().width() - 16)
        for lab in self.wrap_labels:
            lab.setMaximumWidth(width)

    def eventFilter(self, obj, event):
        if obj is self.scroll.viewport() and event.type() == QEvent.Type.Resize:
            self.fit_notes()
        return super().eventFilter(obj, event)

    def show_report(self, report):
        """Replace the page contents with a Report (None = empty page)."""
        self.wrap_labels = []
        body = QWidget()
        layout = QVBoxLayout(body)
        layout.setContentsMargins(8, 4, 8, 8)
        layout.setSpacing(2)

        if report is None:
            hint = QLabel("Choose a page above and click Go.")
            hint.setObjectName("note")
            layout.addWidget(hint)
        else:
            title = QLabel(report.title)
            title.setObjectName("title")
            title.setProperty("help", "title")
            layout.addWidget(title)
            for note in report.notes:
                layout.addWidget(self.note_label(note))
            for section in report.sections:
                head = QLabel(section.title)
                head.setObjectName("section")
                head.setProperty("help", "section")
                layout.addWidget(head)
                if section.note:
                    layout.addWidget(self.note_label(section.note))
                if section.kind == "heatmap" and section.rows:
                    # The picture, in its own scroll area since it can be
                    # wider than the window, then the numbers beneath
                    picture = HeatmapWidget(section, self.on_cell_clicked, self.on_row_opened)
                    scale_box = QCheckBox("each column on its own scale")
                    scale_box.setToolTip("Shade every partner column relative to its own heaviest cell, "
                                         "so the Old Testament partners stay legible beside Matthew and Mark")
                    scale_box.toggled.connect(picture.set_per_column)
                    scale_box.setProperty("help", "scale_box")
                    layout.addWidget(scale_box)
                    layout.addWidget(picture, 0, Qt.AlignmentFlag.AlignLeft)
                elif section.kind == "bars" and section.rows:
                    picture = BarChartWidget(section, self.atlas, self.on_row_clicked)
                    layout.addWidget(picture)
                elif section.kind == "strip" and getattr(section, "strip", None):
                    # The theme strip: one cell per chapter, a line per book,
                    # with a choice of core verses or core plus borderline
                    picture = ThemeStripWidget(section, self.on_row_clicked, self.on_row_opened)
                    which = QCheckBox("count the borderline verses too")
                    which.setToolTip("Core verses only, or core plus the borderline verses (ordinary property "
                                     "or family beside the theme)")
                    which.toggled.connect(picture.set_with_borderline)
                    which.setProperty("help", "theme_strip")
                    layout.addWidget(which)
                    layout.addWidget(picture, 0, Qt.AlignmentFlag.AlignLeft)
                elif section.kind == "scatter" and section.rows:
                    picture = ScatterWidget(section, self.on_row_clicked, self.on_row_opened)
                    layout.addWidget(picture, 0, Qt.AlignmentFlag.AlignLeft)
                if section.columns and section.rows:
                    table = SectionTable(section)
                    # Single click shows the verses; double click follows the link
                    table.cellClicked.connect(
                        lambda r, c, t=table: self.on_row_clicked(t.section, r))
                    table.cellDoubleClicked.connect(
                        lambda r, c, t=table: self.on_row_opened(t.section, r))
                    layout.addWidget(table)
                for line in section.footer:
                    layout.addWidget(self.note_label(line))
        layout.addStretch()
        self.fit_notes()
        self.scroll.setWidget(body)
        self.body = body
        self.scroll.verticalScrollBar().setValue(0)


class WordAtlasWindow(QMainWindow):
    """
    The main window.  Two tabs: Atlas (top bar, page view, verse pane)
    and Workbench (every command-line tool under menus, with a log).
    """

    PAGE_KINDS = ["Book", "Chapter", "Section", "Passage", "Word", "Kin", "Testament", "Compare", "Theme"]

    def __init__(self, atlas, workbench=False, problem=""):
        """
        atlas      the open Atlas, or None when atlas.db could not be
                   opened (the window then shows the Workbench, where
                   one can be built)
        workbench  open on the Workbench tab instead of the Atlas tab
        problem    why the atlas could not be opened, for the Atlas tab
        """
        super().__init__()
        self.atlas = atlas
        self.report = None       # the Report on screen, for Save as text
        self.build_process = None  # the running build_atlas.py, if any
        self.history = []        # (kind, book, chapter, word) of pages visited
        self.history_index = -1
        self.setWindowTitle(f"Word Atlas {VERSION}")
        self.resize(1180, 860)

        # The two tabs.  The Atlas tab is the window as it always was;
        # everything new sits behind the second tab.
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.tabBar().setProperty("help", "tabs")
        self.setCentralWidget(self.tabs)
        if atlas is not None:
            self.tabs.addTab(self.build_ui(), "Atlas")
        else:
            self.tabs.addTab(self.build_waiting(problem), "Atlas")
        self.workbench = None
        self.workbench_build = False      # a build_atlas.py started from the Workbench is running
        if WorkbenchPanel is not None:
            self.workbench = WorkbenchPanel(self)
            fit_buttons(self.workbench)
            self.workbench.command_started.connect(self.workbench_started)
            self.workbench.command_finished.connect(self.workbench_finished)
            self.tabs.addTab(self.workbench, "Workbench")
            if workbench or atlas is None:
                self.tabs.setCurrentWidget(self.workbench)

    # -- building the window --------------------------------------------------------

    def build_waiting(self, problem):
        """
        The Atlas tab when there is no atlas to show: what is wrong and
        what to do about it.  The Workbench tab beside it has the builds.
        """
        waiting = QWidget()
        box = QVBoxLayout(waiting)
        box.setContentsMargins(24, 24, 24, 24)
        title = QLabel("The atlas has not been built yet")
        title.setObjectName("title")
        box.addWidget(title)
        text = QLabel(
            (problem or "atlas.db was not found.") + "\n\n"
            "The pages are read from atlas.db, which this folder does not have (or has from an older version).  "
            "On the Workbench tab:\n\n"
            "    Builds > Build atlas.db:  makes it from the Bible text (atlas_source.db, or bibles.db), "
            "in about a minute.\n"
            "    Install > Check this install:  lists what is here and what is still to make.\n"
            "    Install > New install, step by step:  walks through all of it in order.\n\n"
            "When the build finishes, this tab opens with the pages.")
        text.setObjectName("note")
        text.setWordWrap(True)
        text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(text)
        box.addStretch()
        self.status = QLabel("")          # the pages' status line, so code that writes to it still can
        return waiting

    def build_ui(self):
        """Lay out the Atlas tab (the top bar, the page view and the verse pane) and return it."""
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(8, 6, 8, 8)
        root.setSpacing(6)

        # ---- top bar ----
        bar = QHBoxLayout()
        bar.setSpacing(6)

        # The help switch: a checkable ? button (or F1).  While it is
        # down the pointer is a question mark and resting it on any part
        # of the window shows a note about that part (atlas_help.py).
        self.help_btn = QPushButton("?")
        self.help_btn.setCheckable(True)
        self.help_btn.setFixedWidth(40)
        self.help_btn.setToolTip("Help mode (F1): point at anything to read what it is")
        self.help_btn.setProperty("help", "help")
        bar.addWidget(self.help_btn)

        self.back_btn = QPushButton("◀")
        self.fwd_btn = QPushButton("▶")
        for b in (self.back_btn, self.fwd_btn):
            b.setFixedWidth(40)
            b.setToolTip("Turn back / forward through the pages you have visited")
        self.back_btn.setProperty("help", "back")
        self.fwd_btn.setProperty("help", "forward")
        self.back_btn.clicked.connect(lambda: self.step_history(-1))
        self.fwd_btn.clicked.connect(lambda: self.step_history(+1))
        bar.addWidget(self.back_btn)
        bar.addWidget(self.fwd_btn)

        page_label = QLabel("Page:")
        page_label.setProperty("help", "page")
        bar.addWidget(page_label)
        self.kind_box = QComboBox()
        self.kind_box.setProperty("help", "page")
        self.kind_box.addItems(self.PAGE_KINDS)
        self.kind_box.currentTextChanged.connect(self.update_controls)
        bar.addWidget(self.kind_box)

        # The testament, for a Testament page (takes the Book box's place)
        self.testament_label = QLabel("Testament:")
        self.testament_label.setProperty("help", "testament")
        bar.addWidget(self.testament_label)
        self.testament_box = QComboBox()
        self.testament_box.setProperty("help", "testament")
        self.testament_box.addItems(["Old", "New"])
        bar.addWidget(self.testament_box)

        book_label = QLabel("Book:")
        book_label.setProperty("help", "book")
        self.book_label = book_label
        bar.addWidget(book_label)
        self.book_box = QComboBox()
        self.book_box.setProperty("help", "book")
        self.book_box.addItems(self.atlas.books)
        self.book_box.setMinimumWidth(150)
        self.book_box.currentTextChanged.connect(self.update_chapter_range)
        bar.addWidget(self.book_box)

        # The second book, for a Compare page
        self.book2_label = QLabel("with:")
        self.book2_label.setProperty("help", "book2")
        bar.addWidget(self.book2_label)
        self.book2_box = QComboBox()
        self.book2_box.setProperty("help", "book2")
        self.book2_box.addItems(self.atlas.books)
        self.book2_box.setMinimumWidth(150)
        bar.addWidget(self.book2_box)

        # The section, for a Section page: the parts of the chosen book
        # as atlas_sections.py lists them
        self.section_label = QLabel("Section:")
        self.section_label.setProperty("help", "section_box")
        bar.addWidget(self.section_label)
        self.section_box = QComboBox()
        self.section_box.setProperty("help", "section_box")
        self.section_box.setMinimumWidth(220)
        # As wide as 24 characters, not as wide as its longest entry, so a
        # long section name cannot push the top bar past the window
        self.section_box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.section_box.setMinimumContentsLength(24)
        bar.addWidget(self.section_box)
        self.update_section_list(self.book_box.currentText())

        # The passage, for a Passage page: the named passages of the
        # catalogue (metadata.db), any verse ranges in any books
        self.passage_label = QLabel("Passage:")
        self.passage_label.setProperty("help", "passage_box")
        bar.addWidget(self.passage_label)
        self.passage_box = QComboBox()
        self.passage_box.setProperty("help", "passage_box")
        self.passage_box.setMinimumWidth(220)
        # As wide as 24 characters, not as wide as its longest entry, so a
        # long section name cannot push the top bar past the window
        self.passage_box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.passage_box.setMinimumContentsLength(24)
        bar.addWidget(self.passage_box)
        self.update_passage_list()

        # The theme, for a Theme page: the themes this build carries
        # (themes/*.json, loaded by every build; atlas_themes.py)
        self.theme_label = QLabel("Theme:")
        self.theme_label.setProperty("help", "theme_box")
        bar.addWidget(self.theme_label)
        self.theme_box = QComboBox()
        self.theme_box.setProperty("help", "theme_box")
        self.theme_box.setMinimumWidth(180)
        self.theme_box.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.theme_box.setMinimumContentsLength(20)
        bar.addWidget(self.theme_box)
        self.update_theme_list()

        self.chapter_label = QLabel("Chapter:")
        self.chapter_label.setProperty("help", "chapter")
        bar.addWidget(self.chapter_label)
        self.chapter_spin = QSpinBox()
        self.chapter_spin.setProperty("help", "chapter")
        self.chapter_spin.setMinimum(1)
        bar.addWidget(self.chapter_spin)

        self.verses_label = QLabel("Verses:")
        self.verses_label.setProperty("help", "verses")
        bar.addWidget(self.verses_label)
        self.verses_edit = QLineEdit()
        self.verses_edit.setProperty("help", "verses")
        self.verses_edit.setPlaceholderText("all, or 1-12")
        self.verses_edit.setFixedWidth(90)
        bar.addWidget(self.verses_edit)

        self.word_label = QLabel("Word:")
        self.word_label.setProperty("help", "word")
        bar.addWidget(self.word_label)
        self.word_edit = QLineEdit()
        self.word_edit.setProperty("help", "word")
        self.word_edit.setPlaceholderText("e.g. day, LORD, vine, H3068")
        self.word_edit.setFixedWidth(150)
        self.word_edit.returnPressed.connect(self.go)
        bar.addWidget(self.word_edit)

        self.any_book_btn = QPushButton("Any book")
        self.any_book_btn.setToolTip("Word page across the whole Bible (no book chosen)")
        self.any_book_btn.setProperty("help", "any_book")
        self.any_book_btn.clicked.connect(lambda: self.open_page("Word", None, None, self.word_edit.text()))
        bar.addWidget(self.any_book_btn)

        go = QPushButton("Go")
        go.setProperty("help", "go")
        go.setDefault(True)
        go.clicked.connect(self.go)
        bar.addWidget(go)

        # Save the page on screen to reports/<name>.txt, laid out exactly
        # as the command-line script would print it
        self.save_btn = QPushButton("Save as text")
        self.save_btn.setToolTip("Write this page to the reports folder as plain text")
        self.save_btn.setProperty("help", "save")
        self.save_btn.clicked.connect(self.save_page)
        self.save_btn.setEnabled(False)
        bar.addWidget(self.save_btn)

        # Everything about the chosen book in one text file: the book
        # page, every chapter page (trimmed), and the top words' pages
        self.dossier_btn = QPushButton("Save dossier")
        self.dossier_btn.setToolTip("Write everything about the chosen book to one text file under "
                                    "reports/ (book page, every chapter, top words); takes about a minute")
        self.dossier_btn.setProperty("help", "dossier")
        self.dossier_btn.clicked.connect(self.save_dossier)
        bar.addWidget(self.dossier_btn)

        bar.addStretch()

        self.status = QLabel("")
        self.status.setObjectName("note")
        self.status.setProperty("help", "status")
        bar.addWidget(self.status)
        root.addLayout(bar)

        # ---- the ask line: one line of notation, turned into a page or verses ----
        ask_bar = QHBoxLayout()
        ask_bar.setSpacing(6)
        ask_label = QLabel("Ask:")
        ask_label.setProperty("help", "ask")
        ask_bar.addWidget(ask_label)
        self.ask_edit = QLineEdit()
        self.ask_edit.setProperty("help", "ask")
        self.ask_edit.setPlaceholderText(
            "'day' [Joel]     'H3068'     'day' + 'night' [Ezekiel]     \"the day of the LORD\"     [Joel 2]     [Exodus] x [Leviticus]     Ezekiel 47:1-12 -> ?")
        self.ask_edit.returnPressed.connect(self.ask)
        ask_bar.addWidget(self.ask_edit, 1)
        ask_btn = QPushButton("Ask")
        ask_btn.setProperty("help", "ask_btn")
        ask_btn.clicked.connect(self.ask)
        ask_bar.addWidget(ask_btn)

        # Which build is open.  "atlas.db" is the working build; the rest
        # are kept builds under builds/.  Switching reopens the pages on
        # the other database without rebuilding anything.
        ask_bar.addSpacing(12)
        build_label = QLabel("Build:")
        build_label.setProperty("help", "build")
        ask_bar.addWidget(build_label)
        self.build_box = QComboBox()
        self.build_box.setProperty("help", "build")
        self.build_box.setMinimumWidth(160)
        self.build_box.currentIndexChanged.connect(self.switch_build)
        ask_bar.addWidget(self.build_box)
        # Rebuild atlas.db from the Bible text with the rules now in
        # atlas_text.py, then reload the modules and the page on screen.
        # For the trial-and-error phase: change a rule, click, compare.
        # Beside the Build box since 0.10.106, where the top bar has room
        # for the longest page choice (Word: a book, a word, Any book)
        self.rebuild_btn = QPushButton("Rebuild atlas")
        self.rebuild_btn.setToolTip("Recompute every table from the Bible text with the current rules "
                                    "(about a minute), then reload this page")
        self.rebuild_btn.clicked.connect(self.rebuild_atlas)
        self.rebuild_btn.setProperty("help", "rebuild")
        ask_bar.addWidget(self.rebuild_btn)
        self.restore_btn = QPushButton("Restore rules")
        self.restore_btn.setToolTip("Copy the rules (atlas_text.py) that made the chosen kept build "
                                    "back over the working atlas_text.py, so a rebuild returns to that state")
        self.restore_btn.clicked.connect(self.restore_rules)
        self.restore_btn.setProperty("help", "restore")
        ask_bar.addWidget(self.restore_btn)
        self.fill_build_box()

        # Back up or restore metadata.db, the one database that cannot be
        # rebuilt.  The tooltip always says whether a backup is due; the
        # backup is also refreshed automatically when the window closes.
        if MetadataBackup is not None:
            ask_bar.addSpacing(12)
            self.backup_btn = QPushButton("Metadata backup...")
            self.backup_btn.clicked.connect(self.open_backup_dialog)
            ask_bar.addWidget(self.backup_btn)
            self.update_backup_button()
        root.addLayout(ask_bar)

        # No button narrower than its label: the bars give up space from
        # the Ask box and the stretch, never from a button's text
        fit_buttons(central)

        line = QFrame()
        line.setObjectName("line")
        line.setFrameShape(QFrame.Shape.HLine)
        root.addWidget(line)

        # ---- page and verse pane, split vertically ----
        split = QSplitter(Qt.Orientation.Vertical)
        split.setProperty("help", "splitter")
        self.page_view = PageView(self.show_verses_for_row, self.follow_link,
                                  self.show_verses_for_cell, self.atlas)
        self.page_view.setProperty("help", "page_view")
        split.addWidget(self.page_view)

        verse_box = QWidget()
        vl = QVBoxLayout(verse_box)
        vl.setContentsMargins(0, 0, 0, 0)
        vl.setSpacing(2)
        self.verse_header = QLabel("Verses  (click a row above; double-click a word or chapter to turn to its page)")
        self.verse_header.setObjectName("header")
        self.verse_header.setProperty("help", "verse_header")
        vl.addWidget(self.verse_header)
        self.verse_pane = QTextEdit()
        self.verse_pane.setProperty("help", "verse_pane")
        self.verse_pane.setReadOnly(True)
        self.verse_pane.setFont(QFont("Georgia", 11))
        vl.addWidget(self.verse_pane)
        split.addWidget(verse_box)
        split.setSizes([600, 220])

        # ---- the body: the list of pages on the left, the page on the right ----
        # The layout of the Reader (15 Dec 2026): a list to pick a page from, and
        # the page shown two ways under tabs.  "Tables" is the view the window
        # always had (click a row for its verses); "Page" is the same page as
        # text, as it is saved and as the Reader shows it.
        self.nav_filter = QLineEdit()
        self.nav_filter.setPlaceholderText("filter pages by title")
        self.nav_filter.setClearButtonEnabled(True)
        self.nav_filter.setProperty("help", "nav_filter")
        self.nav_filter.textChanged.connect(self.filter_nav)
        self.nav_tree = QTreeWidget()
        self.nav_tree.setHeaderHidden(True)
        self.nav_tree.setProperty("help", "nav_tree")
        self.nav_tree.itemExpanded.connect(self.fill_nav_item)
        self.nav_tree.itemClicked.connect(self.nav_clicked)
        nav = QWidget()
        nl = QVBoxLayout(nav)
        nl.setContentsMargins(0, 0, 0, 0)
        nl.setSpacing(4)
        nl.addWidget(self.nav_filter)
        # the level a word map page is shown at: 5 shows only the key parts, 1 everything
        self.level_box = QComboBox()
        self.level_box.setProperty("help", "level_box")
        for level, words in ((5, "key parts only"), (4, "important and up"), (3, "worth seeing and up"),
                             (2, "minor and up"), (1, "everything")):
            self.level_box.addItem(f"{level}: {words}", level)
        self.level_box.setCurrentIndex(1)
        self.level_box.currentIndexChanged.connect(self.level_changed)
        level_row = QHBoxLayout()
        level_row.addWidget(QLabel("Word map level:"))
        level_row.addWidget(self.level_box, 1)
        nl.addLayout(level_row)
        nl.addWidget(self.nav_tree)

        # the Page tab: jump to a section, wrap or not, and the text
        self.jump_box = QComboBox()
        self.jump_box.setProperty("help", "jump_box")
        self.jump_box.activated.connect(self.jump_to_section)
        self.wrap_check = QCheckBox("Wrap long lines")
        self.wrap_check.setProperty("help", "wrap_check")
        self.wrap_check.toggled.connect(self.set_text_wrap)
        self.text_view = QPlainTextEdit()
        self.text_view.setReadOnly(True)
        self.text_view.setProperty("help", "text_view")
        mono = QFont("DejaVu Sans Mono", 10)
        mono.setStyleHint(QFont.StyleHint.Monospace)       # any fixed-width face where DejaVu is missing
        self.text_view.setFont(mono)
        self.text_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.text_view.setPlainText("Choose a page from the list on the left.")
        text_tab = QWidget()
        tl = QVBoxLayout(text_tab)
        tl.setContentsMargins(0, 6, 0, 0)
        tl.setSpacing(4)
        jump_row = QHBoxLayout()
        jump_row.addWidget(QLabel("Jump to section:"))
        jump_row.addWidget(self.jump_box, 1)
        jump_row.addWidget(self.wrap_check)
        tl.addLayout(jump_row)
        tl.addWidget(self.text_view)

        self.view_tabs = QTabWidget()
        self.view_tabs.setProperty("help", "view_tabs")
        self.view_tabs.addTab(split, "Tables")
        self.view_tabs.addTab(text_tab, "Page")
        self.view_tabs.currentChanged.connect(self.view_tab_changed)

        body = QSplitter(Qt.Orientation.Horizontal)
        body.addWidget(nav)
        body.addWidget(self.view_tabs)
        body.setStretchFactor(0, 0)
        body.setStretchFactor(1, 1)
        body.setSizes([300, 900])
        root.addWidget(body, 1)          # the body takes all the height the bars do not need
        self.fill_nav()

        self.update_chapter_range(self.book_box.currentText())
        self.update_controls(self.kind_box.currentText())
        self.update_history_buttons()

        # Help mode: the ? button, F1, and the event filter that shows the notes
        self.help_mode = atlas_help.HelpMode(self, self.help_btn)
        self.help_btn.toggled.connect(self.help_mode.set_active)
        QShortcut(QKeySequence("F1"), self, activated=lambda: self.help_btn.toggle())
        return central

    # -- the list of pages on the left (the Reader's layout) ---------------------------

    # The kinds the list offers, in the Reader's order.  Word and Compare are
    # not listed: a word is typed and a comparison takes two books, so both
    # stay with the bar above.
    NAV_KINDS = ("Book", "Chapter", "Kin", "Section", "Passage", "Theme", "Testament", "Word map")

    def fill_nav(self):
        """Fill the list with the kinds of page; what lies under a kind is filled when it is opened."""
        self.nav_tree.clear()
        for kind in self.NAV_KINDS:
            top = QTreeWidgetItem([kind])
            top.setData(0, Qt.ItemDataRole.UserRole, ("kind", kind))
            # a placeholder child, so the kind shows an arrow; fill_nav_item replaces it
            top.addChild(QTreeWidgetItem(["..."]))
            self.nav_tree.addTopLevelItem(top)
        # the books stand open, as in the Reader
        self.nav_tree.topLevelItem(0).setExpanded(True)

    def nav_leaf(self, parent, label, kind, book, chapter, word):
        """Add a line that opens a page when clicked."""
        item = QTreeWidgetItem([label])
        item.setData(0, Qt.ItemDataRole.UserRole, ("page", kind, book, chapter, word))
        parent.addChild(item)
        return item

    def nav_branch(self, parent, label, kind, book):
        """Add a book under Chapter, Kin or Section: its own lines are filled when it is opened."""
        item = QTreeWidgetItem([label])
        item.setData(0, Qt.ItemDataRole.UserRole, ("book", kind, book))
        item.addChild(QTreeWidgetItem(["..."]))
        parent.addChild(item)
        return item

    def fill_nav_item(self, item):
        """Put the real lines under a kind or a book the first time it is opened."""
        tag = item.data(0, Qt.ItemDataRole.UserRole)
        if not tag or item.childCount() != 1 or item.child(0).data(0, Qt.ItemDataRole.UserRole):
            return                                   # already filled, or nothing to fill
        item.takeChild(0)
        books = self.atlas.books
        if tag[0] == "kind":
            kind = tag[1]
            if kind == "Book":
                for book in books:
                    self.nav_leaf(item, f"Book page [{book}]", "Book", book, 1, "")
            elif kind in ("Chapter", "Kin"):
                for book in books:
                    self.nav_branch(item, book, kind, book)
            elif kind == "Section":
                n_of = {b: self.atlas.book_info[b]["chapters"] for b in books}
                for book in books:
                    has = any(secs for _, secs in atlas_sections.divisions_of(book, n_of[book])) \
                        or atlas_sections.cross_sections_of_book(book, n_of)
                    if has:
                        self.nav_branch(item, book, kind, book)
            elif kind == "Passage":
                for name in self.atlas.passages():
                    self.nav_leaf(item, name, "Passage", books[0], 1, name)
            elif kind == "Theme":
                for tid, name in atlas_pages.theme_list(self.atlas).items():
                    self.nav_leaf(item, name, "Theme", books[0], 1, tid)
            elif kind == "Testament":
                for i in range(self.testament_box.count()):
                    name = self.testament_box.itemText(i)
                    self.nav_leaf(item, f"Testament page [{name}]", "Testament", name, 1, "")
            elif kind == "Word map":
                # the word map of each book of the Hebrew Old Testament (atlas_map.py);
                # the level it opens at is the one chosen in the Level box above the list
                if atlas_map.available():
                    for book in atlas_map.BOOK_NAMES:
                        if book in books:
                            self.nav_leaf(item, f"Word map [{book}]", "Word map", book, 0, "")
                else:
                    item.addChild(QTreeWidgetItem(["(not built: run word_map/map_build.py)"]))
        elif tag[0] == "book":
            _, kind, book = tag
            n_chapters = self.atlas.book_info[book]["chapters"]
            if kind in ("Chapter", "Kin"):
                for chapter in range(1, n_chapters + 1):
                    title = "Chapter page" if kind == "Chapter" else "Kin of"
                    self.nav_leaf(item, f"{title} [{book} {chapter}]", kind, book, chapter, "")
            else:
                for division, secs in atlas_sections.divisions_of(book, n_chapters):
                    for name, chapters, is_rest in secs:
                        self.nav_leaf(item, f"{name}  ({atlas_sections.span_text(chapters)})", "Section", book, 1, name)
                n_of = {b: self.atlas.book_info[b]["chapters"] for b in books}
                for group, division, name, parts in atlas_sections.cross_sections_of_book(book, n_of):
                    self.nav_leaf(item, f"{name}  ({atlas_sections.parts_text(parts)})", "Section", book, 1, name)
        if item.childCount() == 0:
            item.addChild(QTreeWidgetItem(["(none)"]))

    def nav_clicked(self, item, column=0):
        """A line of the list was clicked: open its page."""
        tag = item.data(0, Qt.ItemDataRole.UserRole)
        if not tag or tag[0] != "page":
            return
        _, kind, book, chapter, word = tag
        if kind == "Word map":
            chapter = self.level_box.currentData()     # the level rides in the chapter slot
        self.open_page(kind, book, chapter, word)

    def level_changed(self, index):
        """The Level box was changed: show the word map page on screen again at the new level."""
        if self.history and 0 <= self.history_index < len(self.history):
            kind, book, chapter, word = self.history[self.history_index]
            if kind == "Word map":
                self.open_page(kind, book, self.level_box.currentData(), word)

    def filter_nav(self, text):
        """Show only the lines whose title holds the typed text (and the kinds and books above them)."""
        wanted = text.strip().lower()

        def show(item):
            shown_child = False
            for i in range(item.childCount()):
                shown_child = show(item.child(i)) or shown_child
            mine = not wanted or wanted in item.text(0).lower()
            item.setHidden(not (mine or shown_child))
            return mine or shown_child
        for i in range(self.nav_tree.topLevelItemCount()):
            top = self.nav_tree.topLevelItem(i)
            if wanted:
                # a kind must be filled before its lines can be searched
                self.fill_nav_item(top)
            show(top)
            if wanted and not top.isHidden():
                top.setExpanded(True)

    # -- the Page tab: the page as text ------------------------------------------------

    def refresh_text_page(self):
        """Lay the page on screen out as text for the Page tab, and list its sections to jump to."""
        report = getattr(self, "report", None)
        if report is None or self.view_tabs.currentIndex() != 1:
            self.text_stale = report is not None      # laid out when the tab is next shown
            return
        self.text_stale = False
        self.text_view.setPlainText(atlas_query.render(report, self.atlas))
        self.jump_box.clear()
        for sec in report.sections:
            self.jump_box.addItem(sec.title)

    def view_tab_changed(self, index):
        """The Page tab was opened: lay the text out now if a new page came since."""
        if index == 1 and getattr(self, "text_stale", False):
            self.refresh_text_page()

    def jump_to_section(self, index):
        """Scroll the text to the section chosen in the Jump box."""
        title = self.jump_box.itemText(index)
        doc = self.text_view.document()
        block = doc.begin()
        while block.isValid():
            # a section's title stands on a line of its own, with a line of = under it
            if block.text() == title and block.next().text().startswith("="):
                cursor = self.text_view.textCursor()
                cursor.setPosition(block.position())
                self.text_view.setTextCursor(cursor)
                # bring the title to the top of the box rather than the bottom
                bar = self.text_view.verticalScrollBar()
                bar.setValue(block.blockNumber())
                return
            block = block.next()

    def set_text_wrap(self, on):
        """Wrap long lines of the text, or let them run and scroll sideways."""
        self.text_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth if on
                                       else QPlainTextEdit.LineWrapMode.NoWrap)

    # -- top bar behaviour ------------------------------------------------------------

    def update_chapter_range(self, book):
        """Limit the chapter spinner to the chapters the book has."""
        if book in self.atlas.book_info:
            self.chapter_spin.setMaximum(self.atlas.book_info[book]["chapters"])
        self.update_section_list(book)

    def update_section_list(self, book):
        """Fill the Section box with the book's sections, division by division."""
        self.section_box.clear()
        n_chapters = self.atlas.book_info.get(book, {}).get("chapters")
        for division, secs in atlas_sections.divisions_of(book, n_chapters):
            for name, chapters, is_rest in secs:
                self.section_box.addItem(f"{name}  ({atlas_sections.span_text(chapters)}, {division})", name)
        # The sections that cross this book's boundary (CROSS_SECTIONS):
        # opened by name through section_page, which finds them in any
        # book they take
        n_chapters_of = {b: self.atlas.book_info[b]["chapters"] for b in self.atlas.books}
        for group, division, name, parts in atlas_sections.cross_sections_of_book(book, n_chapters_of):
            self.section_box.addItem(f"{name}  ({atlas_sections.parts_text(parts)}, {group})", name)
        if self.section_box.count() == 0:
            self.section_box.addItem("(no sections in atlas_sections.py)", "")

    def update_passage_list(self):
        """Fill the Passage box with the catalogue's named passages."""
        self.passage_box.clear()
        for name, (desc, ranges) in self.atlas.passages().items():
            books = []
            for book, *_ in ranges:
                if book not in books:
                    books.append(book)
            self.passage_box.addItem(f"{name}  ({', '.join(books)})", name)
        if self.passage_box.count() == 0:
            self.passage_box.addItem("(no passages: see metadata.db and atlas_passages.py)", "")

    def update_theme_list(self):
        """Fill the Theme box with the themes the open build carries."""
        self.theme_box.clear()
        for tid, name in atlas_pages.theme_list(self.atlas).items():
            self.theme_box.addItem(name, tid)
        if self.theme_box.count() == 0:
            self.theme_box.addItem("(no themes: Workbench, Themes menu)", "")

    def update_controls(self, kind):
        """Show only the controls the chosen page kind needs."""
        chapter = kind in ("Chapter", "Kin")
        for w in (self.chapter_label, self.chapter_spin):
            w.setVisible(chapter)
        for w in (self.testament_label, self.testament_box):
            w.setVisible(kind == "Testament")
        for w in (self.book2_label, self.book2_box):
            w.setVisible(kind == "Compare")
        for w in (self.section_label, self.section_box):
            w.setVisible(kind == "Section")
        for w in (self.passage_label, self.passage_box):
            w.setVisible(kind == "Passage")
        for w in (self.theme_label, self.theme_box):
            w.setVisible(kind == "Theme")
        for w in (self.book_label, self.book_box):
            w.setVisible(kind not in ("Testament", "Passage", "Theme"))
        for w in (self.verses_label, self.verses_edit):
            w.setVisible(kind == "Kin")
        for w in (self.word_label, self.word_edit, self.any_book_btn):
            w.setVisible(kind == "Word")

    def go(self):
        """Open the page described by the top bar."""
        kind = self.kind_box.currentText()
        book = self.book_box.currentText()
        chapter = self.chapter_spin.value()
        if kind == "Kin" and self.verses_edit.text().strip():
            chapter = f"{chapter}:{self.verses_edit.text().strip()}"
        word = self.word_edit.text().strip()
        if kind == "Word" and not word:
            QMessageBox.information(self, "Word Atlas", "Type a word first.")
            return
        if kind == "Testament":
            book = self.testament_box.currentText()
        if kind == "Compare":
            word = self.book2_box.currentText()     # the second book rides in the word slot
        if kind == "Section":
            word = self.section_box.currentData() or ""   # the section name rides in the word slot
            if not word:
                QMessageBox.information(self, "Word Atlas", f"{book} has no sections in atlas_sections.py.")
                return
        if kind == "Passage":
            word = self.passage_box.currentData() or ""   # the passage name rides in the word slot
            if not word:
                QMessageBox.information(self, "Word Atlas", "No passages: add them with atlas_passages.py.")
                return
        if kind == "Theme":
            word = self.theme_box.currentData() or ""     # the theme id rides in the word slot
            if not word:
                QMessageBox.information(self, "Word Atlas", "This build carries no themes.  Import one on the "
                                        "Workbench tab (Themes menu), or put a theme file in themes/ and rebuild.")
                return
        self.open_page(kind, book, chapter, word)

    # -- opening pages -------------------------------------------------------------------

    def open_page(self, kind, book, chapter, word, record=True):
        """Build and show a page; record it in the history unless stepping through it."""
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            if kind == "Book":
                report = atlas_pages.book_page(self.atlas, book)
            elif kind == "Chapter":
                report = atlas_pages.chapter_page(self.atlas, book, chapter)
            elif kind == "Word":
                report = atlas_pages.word_page(self.atlas, word, book)
            elif kind == "Testament":
                report = atlas_pages.testament_page(self.atlas, book)
            elif kind == "Compare":
                report = atlas_pages.compare_page(self.atlas, book, word)
            elif kind == "Section":
                report = atlas_pages.section_page(self.atlas, book, word)
            elif kind == "Passage":
                report = atlas_pages.passage_page(self.atlas, word)
            elif kind == "Theme":
                report = atlas_pages.theme_page(self.atlas, word)
            elif kind == "Word map":
                # the level rides in the chapter slot (nav_clicked)
                report = atlas_map.book_page(book, chapter or 4)
            else:
                report = atlas_pages.kin_page(self.atlas, book, chapter)
        except ValueError as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Word Atlas", str(e))
            return
        QApplication.restoreOverrideCursor()

        self.page_view.show_report(report)
        self.report = report
        self.save_btn.setEnabled(True)
        self.refresh_text_page()         # the same page as text, for the Page tab
        self.verse_header.setText("Verses  (click a row above; double-click a word or chapter to turn to its page)")
        self.verse_pane.clear()
        n = len(report.sections)
        self.status.setText(f"{n} section" + ("" if n == 1 else "s"))

        # Reflect the page in the top bar so the controls always agree
        # with what is showing
        self.kind_box.blockSignals(True)
        self.kind_box.setCurrentText(kind)
        self.kind_box.blockSignals(False)
        self.update_controls(kind)
        if book:
            self.book_box.setCurrentText(book)
        if kind in ("Chapter", "Kin"):
            ch = str(chapter).split(":")[0]
            self.chapter_spin.setValue(int(ch))
            self.verses_edit.setText(str(chapter).split(":")[1] if ":" in str(chapter) else "")
        if kind == "Word":
            self.word_edit.setText(word)
        if kind == "Section":
            i = self.section_box.findData(word)
            if i >= 0:
                self.section_box.setCurrentIndex(i)
        if kind == "Passage":
            i = self.passage_box.findData(word)
            if i >= 0:
                self.passage_box.setCurrentIndex(i)
        if kind == "Theme":
            i = self.theme_box.findData(word)
            if i >= 0:
                self.theme_box.setCurrentIndex(i)

        if record:
            # Drop any forward history, then add this page
            self.history = self.history[:self.history_index + 1]
            self.history.append((kind, book, chapter, word))
            self.history_index = len(self.history) - 1
        self.update_history_buttons()

    def save_dossier(self):
        """Write the dossier of the book in the Book box to reports/."""
        book = self.book_box.currentText()
        brief = QMessageBox.question(
            self, "Save dossier",
            f"Write everything about {book} to one text file?\n\n"
            f"Yes: chapter pages trimmed to leading words, signature words, formulas and synopsis "
            f"(about half a megabyte).\nNo: full chapter pages (about three times larger).",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel)
        if brief == QMessageBox.StandardButton.Cancel:
            return
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        self.status.setText(f"Writing the {book} dossier ...")
        QApplication.processEvents()
        try:
            path = atlas_query.dossier(self.atlas, book, brief == QMessageBox.StandardButton.Yes)
        finally:
            QApplication.restoreOverrideCursor()
        self.status.setText(f"Dossier written: {os.path.basename(path)} ({os.path.getsize(path) // 1000} KB)")

    def save_page(self):
        """Write the page on screen to the reports folder as text."""
        if not getattr(self, "report", None):
            return
        path = atlas_query.save(self.report, atlas_query.render(self.report, self.atlas))
        self.status.setText(f"Saved to {path}")

    def ask(self):
        """Carry out the line in the ask box."""
        line = self.ask_edit.text()
        try:
            a = atlas_ask.parse(line)
        except AskError as e:
            QMessageBox.information(self, "Word Atlas", str(e))
            return
        self.status.setText(atlas_ask.describe(line))
        kind = a["action"]
        try:
            if kind == "word":
                book = self.atlas.find_book(a["book"]) if a["book"] else None
                self.open_page("Word", book, None, a["word"])
            elif kind == "book":
                self.open_page("Book", self.atlas.find_book(a["book"]), None, "")
            elif kind == "testament":
                self.open_page("Testament", a["testament"], None, "")
            elif kind == "compare":
                self.open_page("Compare", self.atlas.find_book(a["book"]), None,
                               self.atlas.find_book(a["other"]))
            elif kind == "section":
                self.open_page("Section", self.atlas.find_book(a["book"]), None, a["section"])
            elif kind == "passage":
                self.open_page("Passage", self.book_box.currentText(), None, a["passage"])
            elif kind == "chapter":
                self.open_page("Chapter", self.atlas.find_book(a["book"]), a["chapter"], "")
            elif kind == "kin":
                self.open_page("Kin", self.atlas.find_book(a["book"]), a["chapter"], "")
            elif kind == "verse":
                v = self.atlas.verse_by_reference(a["reference"])
                refs = [a["reference"]] if v else []
                self.verse_header.setText(f"Verses: {a['reference']}" if refs
                                          else f"Verses: {a['reference']} not found")
                self.verse_pane.setHtml(self.verses_html(refs))
            elif kind == "phrase":
                book = self.atlas.find_book(a["book"]) if a["book"] else None
                # Match the way the text was stored: lower case, except
                # all-capital words such as LORD
                phrase = " ".join(w if (w.isupper() and len(w) > 1) else w.lower()
                                  for w in a["phrase"].split())
                refs = self.atlas.verses_with_phrase(phrase, book)
                if a.get("chapter"):
                    refs = [r for r in refs if r.rsplit(" ", 1)[1].split(":")[0] == str(a["chapter"])]
                scope = (book or "Bible") + (f" {a['chapter']}" if a.get("chapter") else "")
                n = len(refs)
                self.verse_header.setText(f'Verses: "{a["phrase"]}" [{scope}]  ({n} verse{"s" if n != 1 else ""})')
                self.verse_pane.setHtml(self.verses_html(refs))
            elif kind == "pair":
                book = self.atlas.find_book(a["book"]) if a["book"] else None
                testament = self.atlas.book_info[book]["testament"] if book else None
                root = self.atlas.root_of(a["word"], testament)
                pair = self.atlas.root_of(a["pair"], testament)
                meetings, refs = 0, []
                for r in self.atlas.verses_with(root, book, a.get("chapter"), limit=2000):
                    n = self.meetings_in(r, root, pair)
                    if n:
                        refs.append(r)
                        meetings += n
                scope = (book or "Bible") + (f" {a['chapter']}" if a.get("chapter") else "")
                n = len(refs)
                shown = f"'{self.atlas.form(root)}' + '{self.atlas.form(pair)}'"
                self.verse_header.setText(f"Verses: {shown} [{scope}]  ({meetings} meetings, "
                                          f"{n} verse{'s' if n != 1 else ''})")
                self.verse_pane.setHtml(self.verses_html(refs))
        except SystemExit as e:
            QMessageBox.warning(self, "Word Atlas", str(e))

    # -- builds: switching, keeping, restoring -------------------------------------------

    def list_builds(self):
        """[(label, path)] of the working build and every kept build."""
        here = os.path.dirname(os.path.abspath(__file__))
        builds = [("working (atlas.db)", os.path.join(here, "atlas.db"))]
        folder = atlas_text.BUILDS_DIR
        if os.path.isdir(folder):
            for name in sorted(os.listdir(folder)):
                if name.endswith(".db"):
                    builds.append((name[:-3], os.path.join(folder, name)))
        return builds

    def fill_build_box(self):
        """Refresh the build chooser and select the build that is open."""
        self.build_box.blockSignals(True)
        self.build_box.clear()
        current = 0
        for i, (label, path) in enumerate(self.list_builds()):
            self.build_box.addItem(label, path)
            if os.path.abspath(path) == os.path.abspath(self.atlas.path):
                current = i
        self.build_box.setCurrentIndex(current)
        self.build_box.blockSignals(False)
        self.restore_btn.setEnabled(current > 0)

    def switch_build(self, index):
        """Open the chosen build and redraw the page on it."""
        path = self.build_box.itemData(index)
        if not path or os.path.abspath(path) == os.path.abspath(self.atlas.path):
            return
        try:
            atlas = atlas_pages.Atlas(path)
        except SystemExit as e:
            QMessageBox.warning(self, "Word Atlas", str(e))
            self.fill_build_box()
            return
        self.atlas.db.close()
        self.atlas = atlas
        self.page_view.atlas = atlas
        self.update_theme_list()            # a kept build carries its own themes
        self.restore_btn.setEnabled(index > 0)
        label = self.atlas.settings.get("label") or "working"
        self.status.setText(f"Build '{label}', made {self.atlas.settings.get('built', '')}")
        if 0 <= self.history_index < len(self.history):
            kind, book, chapter, word = self.history[self.history_index]
            self.open_page(kind, book, chapter, word, record=False)

    def restore_rules(self):
        """
        Copy the kept build's atlas_text.py back over the working one.
        The current working rules are kept first as builds/<time>.rules.py
        so nothing is lost.  A rebuild afterwards returns the working
        atlas to the kept state.
        """
        index = self.build_box.currentIndex()
        if index <= 0:
            return
        label = self.build_box.itemText(index)
        rules = os.path.join(atlas_text.BUILDS_DIR, label + ".rules.py")
        if not os.path.exists(rules):
            QMessageBox.warning(self, "Word Atlas", f"No rules file kept for build '{label}'.")
            return
        here = os.path.dirname(os.path.abspath(__file__))
        working = os.path.join(here, "atlas_text.py")
        # A build kept since 0.10.109 kept its themes too (builds/<label>.themes/)
        kept_themes = os.path.isdir(os.path.join(atlas_text.BUILDS_DIR, label + ".themes"))
        answer = QMessageBox.question(
            self, "Word Atlas",
            f"Replace the working atlas_text.py with the rules kept for build '{label}'?\n"
            + ("Its themes are put back in themes/ as well.\n" if kept_themes else "")
            + "The current rules" + (" and themes are" if kept_themes else " are")
            + " saved first under builds/ with a time stamp.")
        if answer != QMessageBox.StandardButton.Yes:
            return
        import shutil
        import time
        backup = os.path.join(atlas_text.BUILDS_DIR, time.strftime("rules_before_restore_%Y%m%d_%H%M%S.rules.py"))
        shutil.copyfile(working, backup)
        shutil.copyfile(rules, working)
        if kept_themes:
            atlas_themes.restore_themes(os.path.join(atlas_text.BUILDS_DIR, label))
        self.status.setText(f"Rules{' and themes' if kept_themes else ''} of '{label}' restored; "
                            f"click Rebuild atlas to apply")

    # -- metadata backup ----------------------------------------------------------------

    def update_backup_button(self):
        """Show the backup's state in the button's tooltip, and mark it when a backup is due."""
        try:
            status = MetadataBackup().status()
        except Exception as err:          # never let the backup stop the window
            self.backup_btn.setToolTip(f"Backup status unknown: {err}")
            return
        self.backup_btn.setToolTip(status.describe() + "\n(The backup is also refreshed "
                                   "automatically when Word Atlas closes.)")
        # A small mark on the button when a backup is due.
        due = status.db_exists and not status.up_to_date
        self.backup_btn.setText("Metadata backup... *" if due else "Metadata backup...")

    def open_backup_dialog(self):
        """Open the backup dialog, then refresh the button's state."""
        dialog = MetadataBackupDialog(self)
        dialog.backup_written.connect(
            lambda path: self.status.setText(f"Metadata backed up to {os.path.basename(path)}"))
        dialog.metadata_restored.connect(
            lambda: self.status.setText("metadata.db restored from the backup"))
        dialog.exec()
        self.update_backup_button()

    def closeEvent(self, event):
        """On closing, refresh the metadata backup if metadata.db has changed."""
        # A Workbench command still running: ask before stopping it
        if self.workbench is not None and not self.workbench.can_close():
            event.ignore()
            return
        if MetadataBackup is not None:
            backup_if_stale()             # quiet, and never blocks closing
        super().closeEvent(event)

    # -- rebuilding ---------------------------------------------------------------------

    def rebuild_atlas(self):
        """
        Run build_atlas.py as a separate process, showing its progress
        lines in the verse pane, and reload everything when it finishes.

        A separate process is used on purpose: it starts from a fresh
        Python, so it picks up whatever is now in atlas_text.py, and the
        window stays responsive while it runs.
        """
        if getattr(self, "build_process", None) is not None:
            return                                # one at a time
        label, ok = QInputDialog.getText(
            self, "Rebuild atlas",
            "Recompute every table from the Bible text with the rules now in atlas_text.py.\n"
            "This takes about a minute and replaces the working atlas.db.\n\n"
            "Label to keep a copy under builds/ (leave blank to keep none):")
        if not ok:
            return
        here = os.path.dirname(os.path.abspath(__file__))
        args = [os.path.join(here, "build_atlas.py")]
        if label.strip():
            args += ["--label", label.strip()]
        self.rebuild_btn.setEnabled(False)
        self.status.setText("Rebuilding atlas.db ...")
        self.verse_header.setText("Rebuild progress")
        self.verse_pane.setPlainText("")
        self.atlas.db.close()                     # let the build replace the file

        self.build_process = QProcess(self)
        self.build_process.setWorkingDirectory(here)
        self.build_process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.build_process.readyReadStandardOutput.connect(self.rebuild_output)
        self.build_process.finished.connect(self.rebuild_finished)
        self.build_process.start(sys.executable, args)

    def rebuild_output(self):
        """Append the build's progress lines to the verse pane."""
        text = bytes(self.build_process.readAllStandardOutput()).decode("utf-8", "replace")
        self.verse_pane.moveCursor(self.verse_pane.textCursor().MoveOperation.End)
        self.verse_pane.insertPlainText(text)
        self.verse_pane.moveCursor(self.verse_pane.textCursor().MoveOperation.End)

    def rebuild_finished(self, exit_code, exit_status):
        """Reload the rule modules and the atlas, then redraw the page."""
        self.build_process = None
        self.rebuild_btn.setEnabled(True)
        # The build log is in the verse pane; redrawing the page clears
        # the pane, so the log is kept and put back to be read
        log = self.verse_pane.toPlainText()
        if self.reload_atlas(exit_code, "see the messages below"):
            self.verse_header.setText("Rebuild finished; the page above shows the new numbers")
            self.verse_pane.setPlainText(log)

    def reload_atlas(self, exit_code, where="see the Workbench's log"):
        """
        After a build (the Rebuild button's, or one run from the
        Workbench): reload the rule modules, open the new atlas.db and
        redraw the page that was showing.  True when the new atlas is
        open and the build went well.
        """
        # Reload in dependency order so every module sees the new rules
        importlib.reload(atlas_text)
        importlib.reload(atlas_ask)
        importlib.reload(atlas_pages)
        importlib.reload(atlas_query)
        try:
            atlas = atlas_pages.Atlas()
        except SystemExit as e:
            QMessageBox.critical(self, "Word Atlas", str(e))
            return False
        if self.atlas is None:
            # The window opened with no atlas: the Atlas tab was only a
            # notice until now, and becomes the pages
            self.atlas = atlas
            notice = self.tabs.widget(0)
            self.tabs.removeTab(0)
            notice.deleteLater()
            self.tabs.insertTab(0, self.build_ui(), "Atlas")
            return exit_code == 0
        self.atlas = atlas
        self.page_view.atlas = self.atlas
        self.fill_build_box()
        self.update_theme_list()
        if exit_code != 0:
            self.status.setText(f"Rebuild failed (exit code {exit_code}); {where}")
            return False
        # Redraw whatever page was showing, with the new numbers
        if 0 <= self.history_index < len(self.history):
            kind, book, chapter, word = self.history[self.history_index]
            self.open_page(kind, book, chapter, word, record=False)
        self.status.setText(f"Rebuilt atlas.db {self.atlas.settings.get('built', '')}")
        return True

    # -- the Workbench tab ---------------------------------------------------------------

    def workbench_started(self, command):
        """
        A Workbench command is about to run.  A build of the atlas
        replaces atlas.db, so the pages let go of the file first (as
        the Rebuild button does) and the Atlas tab is closed until the
        build is over: a page opened meanwhile would read a file that
        is being rewritten.
        """
        names = [os.path.basename(str(part)) for part in command]
        # Loading themes (atlas_themes.py load, or import --load) writes
        # atlas.db too: the pages let go and reopen afterwards, as for a build
        themes = "atlas_themes.py" in names and ("load" in names or "--load" in names)
        if "build_atlas.py" not in names and not themes:
            return
        self.workbench_build = True
        if self.atlas is not None:
            self.atlas.db.close()
            self.status.setText("Loading themes into atlas.db ..." if themes else
                                "Rebuilding atlas.db from the Workbench ...")
        self.tabs.setTabEnabled(0, False)

    def workbench_finished(self, command, exit_code):
        """A Workbench command has ended: after a build the pages reopen on the new atlas."""
        if self.workbench_build:
            self.workbench_build = False
            self.tabs.setTabEnabled(0, True)
            had_atlas = self.atlas is not None
            ok = self.reload_atlas(exit_code)
            if ok and not had_atlas:
                self.workbench.log_line("atlas.db is built: the Atlas tab now shows the pages.")
        elif self.atlas is None and exit_code == 0 and os.path.exists(atlas_text.ATLAS_PATH):
            # An atlas arrived some other way (a bundle unpacked, a kept build copied in)
            self.reload_atlas(0)
        # A command may have changed metadata.db: the backup button says whether a backup is due
        if self.atlas is not None and MetadataBackup is not None and hasattr(self, "backup_btn"):
            self.update_backup_button()

    def step_history(self, direction):
        """Turn back or forward through the pages visited."""
        target = self.history_index + direction
        if 0 <= target < len(self.history):
            self.history_index = target
            kind, book, chapter, word = self.history[target]
            self.open_page(kind, book, chapter, word, record=False)

    def update_history_buttons(self):
        self.back_btn.setEnabled(self.history_index > 0)
        self.fwd_btn.setEnabled(self.history_index < len(self.history) - 1)

    # -- clicking rows ----------------------------------------------------------------------

    def show_verses_for_cell(self, section, row, col):
        """Click on a heatmap cell: the verses behind it (echoes, or a word in a book)."""
        link = section.cell_links.get((row, col))
        if link and "word" in link:
            refs = self.atlas.verses_with(link["word"], link.get("book"))
            n = len(refs)
            self.verse_header.setText(f"Verses: '{self.atlas.form(link['word'])}' [{link.get('book')}]  "
                                      f"({n} verse{'s' if n != 1 else ''})")
            self.verse_pane.setHtml(self.verses_html(refs))
            return
        refs = section.cell_refs.get((row, col), [])
        book = section.title.split("[")[1].split("]")[0] if "[" in section.title else ""
        label = f"[{book} {section.rows[row][0]}] -> [{section.columns[col]}]"
        n = len(refs)
        self.verse_header.setText(f"Verses: echoes {label}  ({n} verse{'s' if n != 1 else ''})"
                                  if refs else f"Verses: no echoes {label}")
        self.verse_pane.setHtml(self.verses_html(refs))

    def show_verses_for_row(self, section, row):
        """Single click: show the verses behind a row in the verse pane."""
        refs = section.refs[row] if row < len(section.refs) else []
        link = section.links[row] if row < len(section.links) else None
        label = str(section.rows[row][0])

        # Rows without stored references: look them up from the link
        if not refs and link:
            if "phrase" in link:
                # A formula row carries its unit key when the build has
                # one, so every spelling of the formula is found
                if link.get("key"):
                    refs = self.atlas.verses_with_phrase(link["key"], key=True)
                else:
                    refs = self.atlas.verses_with_phrase(link["phrase"])
                label = f'"{link["phrase"]}" [Bible]'
            elif "word" in link:
                root = link["word"]
                if "pair" in link:
                    # A neighbors row: verses where the two words MEET, that
                    # is fall within the window of each other, the same
                    # rule the count in the table was made with.  A verse
                    # holding both words far apart does not count.
                    meetings = 0
                    refs = []
                    for r in self.atlas.verses_with(root, link.get("book")):
                        n = self.meetings_in(r, root, link["pair"])
                        if n:
                            refs.append(r)
                            meetings += n
                    label = (f"'{root}' + '{link['pair']}' [{link.get('book')}]  "
                             f"({meetings} meetings)")
                else:
                    refs = self.atlas.verses_with(root, link.get("book"), link.get("chapter"))
                    scope = link.get("book") or "Bible"
                    if link.get("chapter"):
                        scope += f" {link['chapter']}"
                    label = f"'{root}' [{scope}]"
        n = len(refs)
        self.verse_header.setText(f"Verses: {label}  ({n} verse{'s' if n != 1 else ''})" if refs
                                  else f"Verses: {label}")
        self.verse_pane.setHtml(self.verses_html(refs))

    def meetings_in(self, reference, root, focus):
        """
        How many times root falls within the window of focus in a verse.
        This is exactly how the neighbors count is made in the build, so
        the verses shown add up to the number in the table.
        """
        v = self.atlas.verse_by_reference(reference)
        if v is None:
            return 0
        positions = {}
        for pos, r in self.atlas.db.execute(
                "SELECT position, root FROM tokens WHERE verse_id = ? AND root IN (?, ?)",
                (v["verse_id"], root, focus)):
            positions.setdefault(r, []).append(pos)
        window = self.atlas.window
        return sum(1 for f in positions.get(focus, [])
                   for c in positions.get(root, []) if abs(f - c) <= window)

    def verses_html(self, refs):
        """Verse references and text as simple HTML for the verse pane."""
        parts = []
        for ref in refs[:200]:
            v = self.atlas.verse_by_reference(ref)
            if v is None:
                continue
            parts.append(f"<p><b>{ref}</b> &nbsp;{v['text']}</p>")
        if len(refs) > 200:
            parts.append(f"<p><i>{len(refs) - 200} more verses not shown</i></p>")
        return "".join(parts) or "<p><i>No verses to show for this row.</i></p>"

    def follow_link(self, section, row):
        """
        Double click: open the page a row leads to.  The opening is put
        off until the click has been fully handled: opening a page
        replaces the page view's widgets, the table that sent the
        double-click among them, and replacing a widget from inside its
        own signal brought the program down without a message (a double
        click anywhere on a table closed the window, 0.10.71)
        """
        link = section.links[row] if row < len(section.links) else None
        if not link:
            return
        QTimer.singleShot(0, lambda: self._follow(link))

    def _follow(self, link):
        """The page a link leads to, opened once the click is over."""
        if "word" in link and "pair" not in link:
            # A word: open its word page, in the book the row came from
            self.open_page("Word", link.get("book"), None, self.atlas.form(link["word"]))
        elif "word" in link:
            self.open_page("Word", link.get("book"), None, self.atlas.form(link["word"]))
        elif "chapter" in link and "book" in link:
            self.open_page("Chapter", link["book"], link["chapter"], "")
        elif "book" in link:
            self.open_page("Book", link["book"], None, "")


def main(argv=None):
    """Open the window.  --workbench opens it on the Workbench tab."""
    argv = sys.argv if argv is None else argv
    app = QApplication(argv)
    app.setStyleSheet(STYLE)
    problem = ""
    try:
        atlas = atlas_pages.Atlas()
    except SystemExit as e:
        # No atlas.db yet (a new install), or one from an older version.
        # The Workbench can build one, so the window opens on it rather
        # than stopping here; without the Workbench there is nothing to show.
        atlas, problem = None, str(e)
        if WorkbenchPanel is None:
            QMessageBox.critical(None, "Word Atlas", problem)
            return 1
    window = WordAtlasWindow(atlas, workbench="--workbench" in argv, problem=problem)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
