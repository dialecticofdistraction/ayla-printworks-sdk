# SPDX-License-Identifier: GPL-2.0-or-later
"""Export one QGIS layout page and open an optional print preview."""
from pathlib import Path

from qgis.PyQt.QtCore import QByteArray, QBuffer, QIODevice, Qt, QUrl, QEvent
from qgis.PyQt.QtGui import QDesktopServices, QIcon, QPixmap
from qgis.PyQt.QtWidgets import (
    QAction, QComboBox, QDialog, QDialogButtonBox, QFormLayout,
    QLabel, QMessageBox, QPushButton, QScrollArea, QSpinBox, QVBoxLayout,
    QHBoxLayout, QWidget, QToolButton,
)
from qgis.core import QgsLayoutExporter, QgsProject

from .bridge import LocalPreview, MAX_BYTES

MAX_PIXELS = 60_000_000
BASE = Path(__file__).parent


def render_page(layout, page, dpi, image_format="PNG"):
    """Render the selected whole page; retain labels and attribution as drawn."""
    page_item = layout.pageCollection().page(page)
    if page_item is None:
        raise ValueError("Choose an existing layout page.")
    dimensions = page_item.pageSize()
    # QGIS print layouts use millimetres in pageSize().
    w = round(dimensions.width() / 25.4 * dpi)
    h = round(dimensions.height() / 25.4 * dpi)
    if w < 1 or h < 1 or w * h > MAX_PIXELS:
        raise ValueError("This page is too large at that resolution. Choose a lower DPI.")
    image = QgsLayoutExporter(layout).renderPageToImage(page, dpi=dpi)
    if image.isNull():
        raise ValueError("QGIS could not render this page.")
    if image.width() * image.height() > MAX_PIXELS:
        raise ValueError("The exported page exceeds the 60-megapixel safety limit.")
    if image_format == "JPEG":
        # Flatten transparent pixels onto white instead of black.
        from qgis.PyQt.QtGui import QImage, QPainter
        white = QImage(image.size(), QImage.Format.Format_RGB32)
        white.fill(Qt.GlobalColor.white)
        painter = QPainter(white)
        painter.drawImage(0, 0, image)
        painter.end()
        image = white
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    saved = image.save(buffer, image_format, 95 if image_format == "JPEG" else -1)
    buffer.close()
    if not saved or not data:
        raise ValueError("Could not encode the selected page.")
    result = bytes(data)
    if len(result) > MAX_BYTES:
        raise ValueError("The image exceeds 24 MB. Try JPEG or a lower DPI.")
    return image, result


class FrameDialog(QDialog):
    def __init__(self, iface, open_preview):
        super().__init__(iface.mainWindow())
        self.setWindowTitle("Frame This Map · Āyla Printworks")
        self.setObjectName("aylaDialog")
        self.resize(720, 780)
        self.setMinimumSize(510, 620)
        self.open_preview = open_preview
        self.layouts = list(QgsProject.instance().layoutManager().printLayouts())
        self.rendered = None
        self.preview_pixmap = None
        self.setStyleSheet("""
            QDialog#aylaDialog { background: #f6f5f2; color: #172c42; }
            QLabel { color: #172c42; font-size: 13px; }
            QLabel#eyebrow { color: #526779; font-size: 10px; font-weight: 700;
                letter-spacing: 1px; }
            QLabel#hero { color: #172c42; font-size: 29px; font-weight: 700; }
            QLabel#sub { color: #4e6071; font-size: 13px; }
            QLabel#stage { background: #e9ebeb; color: #536777; font-size: 15px; }
            QLabel#info { color: #475d70; font-size: 12px; }
            QLabel#note { color: #586978; font-size: 11px; }
            QComboBox, QSpinBox { background: #ffffff; color: #172c42;
                border: 1px solid #cdd2d4; border-radius: 5px;
                padding: 6px 8px; min-height: 22px; font-size: 13px; }
            QComboBox:focus, QSpinBox:focus { border: 2px solid #3b617f; }
            QComboBox QAbstractItemView { background: white; color: #172c42;
                selection-background-color: #dbe6ef; selection-color: #172c42; }
            QPushButton { background: white; color: #172d4a; font-size: 13px;
                font-weight: 650; border: 1px solid #cbd1d4; border-radius: 6px;
                padding: 9px 14px; min-height: 19px; }
            QPushButton:hover { background: #e8edf2; }
            QPushButton:focus { border: 2px solid #3b617f; }
            QPushButton:disabled { color: #8795a0; background: #eceeed; }
            QPushButton#primary { background: #172d4a; color: white;
                border: 1px solid #172d4a; padding: 12px 16px;
                font-size: 15px; font-weight: 700; min-height: 24px; }
            QPushButton#primary:hover { background: #264563; }
            QPushButton#primary:focus { border: 2px solid #8aaecb; }
            QPushButton#primary:disabled { color: #687985; background: #dbe0e1;
                border: 1px solid #d1d7d9; }
            QToolButton { color: #344e68; background: transparent; border: 0;
                padding: 5px 2px; font-size: 12px; font-weight: 600; }
            QToolButton:focus { border: 1px solid #3b617f; }
            QScrollArea#artstage { border: 1px solid #dce0df; border-radius: 8px;
                background: #e9ebeb; }
        """)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(26, 22, 26, 18)
        outer.setSpacing(9)
        eyebrow = QLabel("FRAME THIS MAP   /   ĀYLA PRINTWORKS")
        eyebrow.setObjectName("eyebrow")
        outer.addWidget(eyebrow)
        hero = QLabel("Your map. Printed, framed, delivered.")
        hero.setObjectName("hero")
        hero.setWordWrap(True)
        outer.addWidget(hero)
        intro = QLabel("Choose a finished QGIS layout. See the whole map before framing.")
        intro.setObjectName("sub")
        intro.setWordWrap(True)
        outer.addWidget(intro)

        form = QHBoxLayout()
        form.setSpacing(10)
        self.layout_select = QComboBox()
        self.layout_select.addItems([layout.name() for layout in self.layouts])
        self.page_select = QComboBox()
        self.page_select.setMinimumWidth(70)
        self.dpi = QSpinBox()
        self.dpi.setRange(72, 600)
        self.dpi.setValue(300)
        self.dpi.setSuffix(" dpi")
        self.image_format = QComboBox()
        self.image_format.addItems(["PNG", "JPEG"])
        layout_group = QVBoxLayout()
        layout_label = QLabel("Print layout")
        layout_label.setBuddy(self.layout_select)
        layout_group.addWidget(layout_label)
        layout_group.addWidget(self.layout_select)
        page_group = QVBoxLayout()
        page_label = QLabel("Page")
        page_label.setBuddy(self.page_select)
        page_group.addWidget(page_label)
        page_group.addWidget(self.page_select)
        form.addLayout(layout_group, 1)
        form.addLayout(page_group)
        outer.addLayout(form)

        settings_row = QHBoxLayout()
        self.settings_toggle = QToolButton()
        self.settings_toggle.setText("Export settings  +")
        self.settings_toggle.setCheckable(True)
        self.settings_toggle.setAccessibleName("Show advanced export settings")
        settings_row.addWidget(self.settings_toggle)
        self.settings_summary = QLabel("300 dpi · PNG")
        self.settings_summary.setObjectName("note")
        settings_row.addStretch()
        settings_row.addWidget(self.settings_summary)
        outer.addLayout(settings_row)
        self.settings_panel = QWidget()
        settings = QFormLayout(self.settings_panel)
        settings.setContentsMargins(0, 0, 0, 0)
        dpi_label = QLabel("Resolution")
        dpi_label.setBuddy(self.dpi)
        format_label = QLabel("Image format")
        format_label.setBuddy(self.image_format)
        settings.addRow(dpi_label, self.dpi)
        settings.addRow(format_label, self.image_format)
        self.settings_panel.setVisible(False)
        outer.addWidget(self.settings_panel)
        self.settings_toggle.toggled.connect(self.toggle_settings)

        self.render_button = QPushButton("Render map preview")
        outer.addWidget(self.render_button)
        self.image_label = QLabel("Your map will appear here.")
        self.image_label.setObjectName("stage")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(100, 155)
        self.image_label.setWordWrap(True)
        self.image_label.setAccessibleName("Local rendered map preview")
        self.scroll = QScrollArea()
        self.scroll.setObjectName("artstage")
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setWidget(self.image_label)
        self.scroll.viewport().installEventFilter(self)
        outer.addWidget(self.scroll, 1)
        self.info = QLabel("Local preview · no upload yet")
        self.info.setObjectName("info")
        self.info.setWordWrap(True)
        outer.addWidget(self.info)
        self.continue_button = QPushButton("Preview your framed map")
        self.continue_button.setObjectName("primary")
        self.continue_button.setEnabled(False)
        outer.addWidget(self.continue_button)
        notice = QLabel("Free preview. Optional paid printing and delivery. Secure checkout by Peecho.")
        notice.setObjectName("note")
        notice.setWordWrap(True)
        outer.addWidget(notice)
        footer = QHBoxLayout()
        self.details_toggle = QToolButton()
        self.details_toggle.setText("Privacy && print rights  +")
        self.details_toggle.setCheckable(True)
        footer.addWidget(self.details_toggle)
        footer.addStretch()
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        footer.addWidget(buttons)
        outer.addLayout(footer)
        self.details = QLabel("The selected rendered page stays on this computer until you confirm in "
            "your browser. No QGIS project or layer data is sent. Retain required attribution "
            "and only reproduce imagery you have permission to print.")
        self.details.setObjectName("note")
        self.details.setWordWrap(True)
        self.details.hide()
        outer.addWidget(self.details)
        self.details_toggle.toggled.connect(self.toggle_details)
        self.layout_select.currentIndexChanged.connect(self.update_pages)
        self.page_select.currentIndexChanged.connect(self.clear_preview)
        self.dpi.valueChanged.connect(self.clear_preview)
        self.image_format.currentIndexChanged.connect(self.clear_preview)
        self.render_button.clicked.connect(self.render)
        self.continue_button.clicked.connect(self.continue_to_browser)
        self.update_pages()

    def eventFilter(self, obj, event):
        if hasattr(self, "scroll") and obj is self.scroll.viewport() and event.type() == QEvent.Type.Resize:
            self.fit_preview()
        return super().eventFilter(obj, event)

    def fit_preview(self):
        if self.preview_pixmap is not None:
            self.image_label.setPixmap(self.preview_pixmap.scaled(
                max(1, self.scroll.viewport().width() - 16),
                max(1, self.scroll.viewport().height() - 16),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))

    def toggle_settings(self, checked):
        self.settings_panel.setVisible(checked)
        self.settings_toggle.setText("Export settings  −" if checked else "Export settings  +")

    def toggle_details(self, checked):
        self.details.setVisible(checked)
        self.details_toggle.setText("Privacy && print rights  −" if checked else "Privacy && print rights  +")

    def update_pages(self, *args):
        self.page_select.clear()
        index = self.layout_select.currentIndex()
        if 0 <= index < len(self.layouts):
            count = self.layouts[index].pageCollection().pageCount()
            self.page_select.addItems([str(i + 1) for i in range(count)])
        self.render_button.setEnabled(self.page_select.count() > 0)
        self.clear_preview()

    def clear_preview(self, *args):
        self.rendered = None
        self.preview_pixmap = None
        self.continue_button.setEnabled(False)
        self.image_label.clear()
        self.image_label.setText("Your map will appear here.")
        self.info.setText("Local preview · no upload yet")
        self.settings_summary.setText(f"{self.dpi.value()} dpi · {self.image_format.currentText()}")

    def render(self):
        try:
            layout = self.layouts[self.layout_select.currentIndex()]
            fmt = self.image_format.currentText()
            image, payload = render_page(
                layout, self.page_select.currentIndex(), self.dpi.value(), fmt
            )
            self.rendered = (payload, "image/png" if fmt == "PNG" else "image/jpeg")
            self.preview_pixmap = QPixmap.fromImage(image).scaled(
                1200, 1200, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.fit_preview()
            self.info.setText(
                f"Local proof  ·  {image.width():,} × {image.height():,} px  ·  "
                f"{len(payload)/1024/1024:.2f} MB · {fmt}"
            )
            self.continue_button.setEnabled(True)
        except Exception as exc:
            self.clear_preview()
            QMessageBox.warning(self, "Could not render map", str(exc))

    def continue_to_browser(self):
        if self.rendered:
            try:
                self.open_preview(*self.rendered)
            except Exception as exc:
                QMessageBox.warning(self, "Could not open preview", str(exc))
            else:
                self.accept()


class FrameThisMap:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.bridge = None

    def initGui(self):
        self.action = QAction(QIcon(str(BASE / "icon.svg")), "Frame This Map…",
                              self.iface.mainWindow())
        self.action.triggered.connect(self.open_dialog)
        self.iface.addPluginToWebMenu("Frame This Map", self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        if self.action:
            self.iface.removePluginWebMenu("Frame This Map", self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action.deleteLater()
            self.action = None
        if self.bridge:
            self.bridge.close()
            self.bridge = None

    def open_dialog(self):
        if not QgsProject.instance().layoutManager().printLayouts():
            QMessageBox.information(
                self.iface.mainWindow(), "Frame This Map",
                "Create a print layout first using Project → New Print Layout. "
                "Add your map, title, legend and attribution, then reopen Frame This Map."
            )
            return
        dialog = FrameDialog(self.iface, self.open_browser)
        # QGIS 3 and Qt5/6 compatibility.
        execute = getattr(dialog, "exec", None) or dialog.exec_
        execute()

    def open_browser(self, payload, mime):
        if self.bridge:
            self.bridge.close()
        self.bridge = LocalPreview(payload, mime)
        if not QDesktopServices.openUrl(QUrl(self.bridge.url)):
            self.bridge.close()
            self.bridge = None
            raise RuntimeError("QGIS could not open your default browser.")
