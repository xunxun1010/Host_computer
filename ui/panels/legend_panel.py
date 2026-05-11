"""颜色图例面板 — 卡片布局"""
import numpy as np
from PyQt5 import QtWidgets, QtCore, QtGui
from ..widgets import card, C


class LegendPanel(QtWidgets.QDockWidget):
    def __init__(self, parent=None):
        super().__init__('颜色图例', parent)
        self.setMinimumWidth(190)
        self.setMaximumWidth(250)
        self.setFeatures(
            QtWidgets.QDockWidget.DockWidgetMovable |
            QtWidgets.QDockWidget.DockWidgetFloatable
        )

        container = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        c1, l1 = card('色标映射', 'fa5s.palette')
        self.title_label = QtWidgets.QLabel('曲率 (1/m)')
        self.title_label.setAlignment(QtCore.Qt.AlignCenter)
        self.title_label.setStyleSheet(
            f'color: {C["text_dim"]}; font-size: 10px; font-weight: 600; '
            f'letter-spacing: 1px; border: none; background: transparent;')
        l1.addWidget(self.title_label)

        self.canvas = _ColorBarCanvas()
        l1.addWidget(self.canvas)

        range_row = QtWidgets.QHBoxLayout()
        self.vmax_label = QtWidgets.QLabel('--')
        self.vmax_label.setStyleSheet(f'color: {C["text"]}; font-size: 10px; border: none;')
        self.vmin_label = QtWidgets.QLabel('--')
        self.vmin_label.setStyleSheet(f'color: {C["text"]}; font-size: 10px; border: none;')
        self.vmin_label.setAlignment(QtCore.Qt.AlignRight)
        range_row.addWidget(self.vmax_label)
        range_row.addStretch()
        range_row.addWidget(self.vmin_label)
        l1.addLayout(range_row)
        layout.addWidget(c1)

        layout.addStretch()
        self.setWidget(container)

    def update_colormap(self, title='曲率', vmin=0, vmax=1, cmap_type='jet'):
        self.title_label.setText(title.upper())
        self.vmax_label.setText(f'{vmax:.3f}')
        self.vmin_label.setText(f'{vmin:.3f}')
        self.canvas.cmap_type = cmap_type
        self.canvas.vmin, self.canvas.vmax = vmin, vmax
        self.canvas.update()

    def update_deviation_legend(self, vmin, vmax, tolerance=0.05):
        self.title_label.setText('偏差 (mm)')
        max_abs = max(abs(vmin), abs(vmax), tolerance * 3)
        self.vmax_label.setText(f'+{max_abs:.3f}')
        self.vmin_label.setText(f'-{max_abs:.3f}')
        self.canvas.cmap_type = 'deviation'
        self.canvas.vmin, self.canvas.vmax = vmin, vmax
        self.canvas.tolerance = tolerance
        self.canvas.update()


class _ColorBarCanvas(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(160)
        self.setMaximumHeight(240)
        self.cmap_type = 'jet'
        self.vmin = 0
        self.vmax = 1
        self.tolerance = 0.05

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        w, h = self.width(), self.height()
        margin = 14
        bar_w, bar_h = 28, h - 2 * margin
        radius = 4
        bar_x = (w - bar_w) // 2

        path = QtGui.QPainterPath()
        path.addRoundedRect(bar_x, margin, bar_w, bar_h, radius, radius)
        painter.setClipPath(path)

        if self.cmap_type == 'deviation':
            self._draw_deviation_bar(painter, bar_x, margin, bar_w, bar_h)
        else:
            self._draw_jet_bar(painter, bar_x, margin, bar_w, bar_h)

        painter.setClipping(False)
        pen = QtGui.QPen(QtGui.QColor(C['border']).lighter(120), 1)
        painter.setPen(pen)
        painter.setBrush(QtCore.Qt.NoBrush)
        painter.drawRoundedRect(bar_x, margin, bar_w, bar_h, radius, radius)
        painter.end()

    def _draw_jet_bar(self, painter, bar_x, margin, bar_w, bar_h):
        for i in range(bar_h):
            t = 1.0 - i / bar_h
            r = int(255 * np.clip(min(4 * t - 1.5, -4 * t + 4.5), 0, 1))
            g = int(255 * np.clip(min(4 * t - 0.5, -4 * t + 3.5), 0, 1))
            b = int(255 * np.clip(min(4 * t + 0.5, -4 * t + 2.5), 0, 1))
            painter.setPen(QtGui.QPen(QtGui.QColor(r, g, b), 1))
            painter.drawLine(bar_x, margin + i, bar_x + bar_w, margin + i)

    def _draw_deviation_bar(self, painter, bar_x, margin, bar_w, bar_h):
        mx = max(abs(self.vmin), abs(self.vmax), self.tolerance * 3)
        for i in range(bar_h):
            t = 1.0 - 2.0 * i / bar_h
            d = t * mx
            if abs(d) <= self.tolerance:
                r, g, b = 40, 180, 80
            elif d < 0:
                tt = min(abs(d) / mx, 1.0)
                r, g, b = 30, int(255 * (1 - tt)), int(50 + 205 * tt)
            else:
                tt = min(d / mx, 1.0)
                r, g, b = int(50 + 205 * tt), int(255 * (1 - tt)), 30
            painter.setPen(QtGui.QPen(QtGui.QColor(r, g, b), 1))
            painter.drawLine(bar_x, margin + i, bar_x + bar_w, margin + i)
