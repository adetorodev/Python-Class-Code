#!/usr/bin/env python3
"""File Merger GUI — merge multiple PDF or Word (.docx) files.

A colorful, dark-themed PyQt6 desktop app. Add as many files as you want,
reorder them, then merge into one document.
"""
import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QIcon, QPainter, QLinearGradient, QBrush
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from merger import MergeError, detect_format, merge

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
BG_TOP = "#1e1b4b"      # deep indigo
BG_BOTTOM = "#0f172a"   # near-black navy
CARD = "#1e293b"
CARD_HOVER = "#273449"
ACCENT = "#8b5cf6"      # violet
ACCENT_2 = "#ec4899"    # pink
GREEN = "#22c55e"
RED = "#ef4444"
GOLD = "#f59e0b"
TEXT = "#f1f5f9"
MUTED = "#94a3b8"
BORDER = "#334155"


def merge_icon(color):
    """Build a small rounded document icon with the given color."""
    icon = QIcon()
    pix = pixmap_rounded(QColor(color))
    icon.addPixmap(pix)
    return icon


def pixmap_rounded(color):
    from PyQt6.QtGui import QPixmap

    pm = QPixmap(16, 16)
    pm.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QBrush(color))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(0, 0, 16, 16, 4, 4)
    painter.end()
    return pm


class DropFrame(QFrame):
    """A card that accepts drag-and-drop of files."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [u.toLocalFile() for u in event.mimeData().urls()]
        self.parent().add_files([p for p in paths if os.path.isfile(p)])


class FileMergerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("File Merger — PDF & Word")
        self.resize(860, 620)
        self.files = []  # ordered list of paths

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(14)

        root.addWidget(self._header())

        # ---- drop zone + file list ----
        self.drop = DropFrame(self)
        self.drop.setObjectName("card")
        self.drop.setMinimumHeight(300)
        card_layout = QVBoxLayout(self.drop)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(10)

        hint = QLabel("🗂  Drag & drop files here, or use the buttons below")
        hint.setObjectName("muted")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(hint)

        self.list_widget = QListWidget()
        self.list_widget.setObjectName("filelist")
        self.list_widget.setMinimumHeight(220)
        self.list_widget.currentRowChanged.connect(self._refresh_count)
        card_layout.addWidget(self.list_widget)
        root.addWidget(self.drop)

        # ---- action row ----
        actions = QHBoxLayout()
        actions.setSpacing(10)

        btn_add = QPushButton("＋  Add Files")
        btn_add.setObjectName("accent")
        btn_add.clicked.connect(self._add_clicked)

        btn_up = QPushButton("⬆  Up")
        btn_up.clicked.connect(lambda: self._move(-1))

        btn_down = QPushButton("⬇  Down")
        btn_down.clicked.connect(lambda: self._move(1))

        btn_remove = QPushButton("🗑  Remove")
        btn_remove.setObjectName("danger")
        btn_remove.clicked.connect(self._remove_selected)

        btn_clear = QPushButton("✖  Clear All")
        btn_clear.setObjectName("ghost")
        btn_clear.clicked.connect(self._clear_all)

        actions.addWidget(btn_add)
        actions.addWidget(btn_up)
        actions.addWidget(btn_down)
        actions.addWidget(btn_remove)
        actions.addStretch()
        actions.addWidget(btn_clear)
        root.addLayout(actions)

        # ---- format + output row ----
        info_row = QHBoxLayout()
        self.format_label = QLabel("Format: —")
        self.format_label.setObjectName("badge")
        info_row.addWidget(self.format_label)

        info_row.addStretch()
        self.count_label = QLabel("0 files")
        self.count_label.setObjectName("muted")
        info_row.addWidget(self.count_label)
        root.addLayout(info_row)

        out_row = QHBoxLayout()
        self.out_path = QLabel("Output not chosen yet")
        self.out_path.setObjectName("muted")
        out_row.addWidget(self.out_path, 1)

        btn_output = QPushButton("📁  Choose Output…")
        btn_output.setObjectName("secondary")
        btn_output.clicked.connect(self._choose_output)
        out_row.addWidget(btn_output)
        root.addLayout(out_row)

        # ---- merge ----
        self.btn_merge = QPushButton("⚡  MERGE FILES")
        self.btn_merge.setObjectName("big")
        self.btn_merge.setMinimumHeight(52)
        self.btn_merge.clicked.connect(self._merge_clicked)
        root.addWidget(self.btn_merge)

        status = self.statusBar()
        status.setStyleSheet("color: #94a3b8;")

        self._apply_style()

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------
    def _header(self):
        frame = QFrame()
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(4, 0, 4, 0)

        title_box = QVBoxLayout()
        title = QLabel("File Merger")
        title.setObjectName("title")
        subtitle = QLabel("Combine PDFs or Word documents into a single file")
        subtitle.setObjectName("muted")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        layout.addLayout(title_box)
        layout.addStretch()

        pill = QLabel("PDF  •  DOCX")
        pill.setObjectName("pill")
        layout.addWidget(pill)
        return frame

    # ------------------------------------------------------------------
    # File management
    # ------------------------------------------------------------------
    def add_files(self, paths):
        added = 0
        for path in paths:
            if path in self.files:
                continue
            ext = os.path.splitext(path)[1].lower()
            if ext not in (".pdf", ".docx"):
                continue
            self.files.append(path)
            added += 1
        self._refresh_list()

        if added:
            msg = f"Added {added} file{'s' if added != 1 else ''}."
            self.statusBar().showMessage(msg, 3000)

    def _add_clicked(self):
        current = detect_format(self.files)
        if current == "pdf":
            filt = "PDF files (*.pdf)"
        elif current == "word":
            filt = "Word documents (*.docx)"
        else:
            filt = "PDF files (*.pdf);;Word documents (*.docx)"
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Select files to merge", "", filt
        )
        self.add_files(paths)

    def _move(self, delta):
        row = self.list_widget.currentRow()
        if row < 0:
            return
        new_row = row + delta
        if new_row < 0 or new_row >= len(self.files):
            return
        self.files[row], self.files[new_row] = self.files[new_row], self.files[row]
        self._refresh_list()
        self.list_widget.setCurrentRow(new_row)

    def _remove_selected(self):
        row = self.list_widget.currentRow()
        if row < 0:
            return
        removed = self.files.pop(row)
        self._refresh_list()
        self.statusBar().showMessage(f"Removed: {os.path.basename(removed)}", 2500)

    def _clear_all(self):
        if not self.files:
            return
        self.files.clear()
        self._refresh_list()
        self.statusBar().showMessage("List cleared.", 2000)

    def _refresh_list(self):
        self.list_widget.clear()
        for path in self.files:
            name = os.path.basename(path)
            item = QListWidgetItem(name)
            item.setToolTip(path)
            ext = os.path.splitext(path)[1].lower()
            if ext == ".pdf":
                item.setIcon(merge_icon("#ef4444"))
            else:
                item.setIcon(merge_icon("#3b82f6"))
            self.list_widget.addItem(item)

        fmt = detect_format(self.files)
        self.format_label.setText(
            f"Format: PDF" if fmt == "pdf" else
            f"Format: Word (.docx)" if fmt == "word" else "Format: —"
        )
        self._refresh_count()

    def _refresh_count(self):
        self.count_label.setText(f"{len(self.files)} file{'s' if len(self.files) != 1 else ''}")

    # ------------------------------------------------------------------
    # Output + merge
    # ------------------------------------------------------------------
    def _choose_output(self):
        fmt = detect_format(self.files)
        if not fmt:
            self.statusBar().showMessage("Add files first to pick a format.", 3000)
            return
        ext = ".pdf" if fmt == "pdf" else ".docx"
        default = os.path.join(os.path.expanduser("~"), f"merged{ext}")
        path, _ = QFileDialog.getSaveFileName(
            self, "Save merged file", default,
            f"{'PDF' if ext == '.pdf' else 'Word'} file (*{ext})",
        )
        if path:
            if not path.lower().endswith(ext):
                path += ext
            self.out_path.setText(path)
            self.out_path.setObjectName("path")
            self.out_path.setStyleSheet("color: #a5b4fc;")

    def _merge_clicked(self):
        if len(self.files) < 2:
            QMessageBox.warning(self, "Not enough files", "Add at least two files to merge.")
            return

        fmt = detect_format(self.files)
        ext = ".pdf" if fmt == "pdf" else ".docx"
        output = self.out_path.text()
        if not output or output.startswith("Output not chosen"):
            output = os.path.join(os.path.expanduser("~"), f"merged{ext}")
        if not output.lower().endswith(ext):
            output += ext

        self.btn_merge.setEnabled(False)
        self.btn_merge.setText("Merging…")
        QApplication.processEvents()

        try:
            merge(self.files, output)
            self.statusBar().showMessage(f"Merged {len(self.files)} files → {output}", 6000)
            self.btn_merge.setText("⚡  MERGE FILES")
            self.btn_merge.setEnabled(True)
            QMessageBox.information(
                self, "Merge complete",
                f"✅ Successfully merged {len(self.files)} files into:\n\n{output}",
            )
        except MergeError as exc:
            self.btn_merge.setText("⚡  MERGE FILES")
            self.btn_merge.setEnabled(True)
            QMessageBox.critical(self, "Merge failed", str(exc))
        except Exception as exc:  # noqa: BLE001
            self.btn_merge.setText("⚡  MERGE FILES")
            self.btn_merge.setEnabled(True)
            QMessageBox.critical(self, "Merge failed", f"Unexpected error:\n{exc}")

    # ------------------------------------------------------------------
    # Styling
    # ------------------------------------------------------------------
    def _apply_style(self):
        self.setStyleSheet(f"""
            QMainWindow {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {BG_TOP}, stop:1 {BG_BOTTOM});
            }}
            QLabel#title {{
                color: {TEXT};
                font-size: 26px;
                font-weight: 700;
            }}
            QLabel#muted {{ color: {MUTED}; font-size: 13px; }}
            QLabel#badge {{
                color: {ACCENT};
                background: rgba(139, 92, 246, 0.15);
                border: 1px solid rgba(139, 92, 246, 0.4);
                border-radius: 12px;
                padding: 4px 14px;
                font-weight: 600;
            }}
            QLabel#pill {{
                color: {GOLD};
                background: rgba(245, 158, 11, 0.12);
                border: 1px solid rgba(245, 158, 11, 0.4);
                border-radius: 14px;
                padding: 6px 16px;
                font-weight: 700;
                letter-spacing: 1px;
            }}
            QLabel#path {{ color: #a5b4fc; font-size: 13px; }}

            QFrame#card {{
                background: {CARD};
                border: 2px dashed {BORDER};
                border-radius: 16px;
            }}
            QListWidget#filelist {{
                background: {BG_BOTTOM};
                border: 1px solid {BORDER};
                border-radius: 12px;
                padding: 6px;
                color: {TEXT};
                font-size: 14px;
                outline: 0;
            }}
            QListWidget#filelist::item {{
                padding: 8px 10px;
                border-radius: 8px;
                margin: 2px 0;
            }}
            QListWidget#filelist::item:hover {{
                background: {CARD_HOVER};
            }}
            QListWidget#filelist::item:selected {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ACCENT}, stop:1 {ACCENT_2});
                color: white;
            }}

            QPushButton {{
                background: {CARD};
                color: {TEXT};
                border: 1px solid {BORDER};
                border-radius: 10px;
                padding: 10px 18px;
                font-size: 14px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background: {CARD_HOVER};
                border-color: {ACCENT};
            }}
            QPushButton:pressed {{
                background: {BG_BOTTOM};
            }}
            QPushButton#accent {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ACCENT}, stop:1 {ACCENT_2});
                border: none;
                color: white;
            }}
            QPushButton#accent:hover {{
                border: 1px solid {TEXT};
            }}
            QPushButton#danger {{
                border: 1px solid rgba(239, 68, 68, 0.5);
                color: #fca5a5;
            }}
            QPushButton#danger:hover {{
                background: rgba(239, 68, 68, 0.15);
                border-color: {RED};
            }}
            QPushButton#ghost {{
                background: transparent;
                color: {MUTED};
            }}
            QPushButton#ghost:hover {{
                color: {TEXT};
                border-color: {BORDER};
            }}
            QPushButton#secondary {{
                background: {CARD};
                color: {TEXT};
            }}
            QPushButton#big {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {GREEN}, stop:1 #10b981);
                color: white;
                font-size: 18px;
                font-weight: 700;
                border: none;
                border-radius: 12px;
            }}
            QPushButton#big:hover {{
                border: 1px solid white;
            }}
            QPushButton#big:disabled {{
                background: {CARD};
                color: {MUTED};
            }}
            QStatusBar {{
                background: transparent;
                color: {MUTED};
            }}
        """)


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    win = FileMergerWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
