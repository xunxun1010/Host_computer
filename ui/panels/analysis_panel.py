"""分析工具面板 — 卡片布局 (曲率、偏差、截面、测量)"""
from PyQt5 import QtWidgets, QtCore
from ..widgets import card, info_row, param_row, make_btn, C, icon


class AnalysisPanel(QtWidgets.QDockWidget):
    curvature_requested = QtCore.pyqtSignal(str, dict)
    deviation_requested = QtCore.pyqtSignal(float)
    section_requested = QtCore.pyqtSignal(str, float)
    measure_mode_toggled = QtCore.pyqtSignal(bool)
    measure_clear_requested = QtCore.pyqtSignal()

    def __init__(self, parent=None):
        super().__init__('分析工具', parent)
        self.setMinimumWidth(240)
        self.setMaximumWidth(320)
        self.setFeatures(
            QtWidgets.QDockWidget.DockWidgetMovable |
            QtWidgets.QDockWidget.DockWidgetFloatable
        )

        container = QtWidgets.QWidget()
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(container)

        layout = QtWidgets.QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # ═══ 卡片 1: 曲率分析 ═══
        c1, l1 = card('曲率分析', 'fa5s.chart-line')
        self.curvature_combo = QtWidgets.QComboBox()
        self.curvature_combo.addItems(['平均曲率', '高斯曲率', '最大主曲率'])
        l1.addWidget(self.curvature_combo)

        self.btn_curvature = make_btn(
            '  计算曲率', icn=icon('fa5s.calculator', C['accent']), kind='solid')
        self.btn_curvature.clicked.connect(self._on_curvature)
        l1.addWidget(self.btn_curvature)
        layout.addWidget(c1)

        # ═══ 卡片 2: 偏差比对 ═══
        c2, l2 = card('偏差比对', 'fa5s.exchange-alt')
        self.tolerance_spin = QtWidgets.QDoubleSpinBox()
        self.tolerance_spin.setRange(0.001, 100.0)
        self.tolerance_spin.setValue(0.05)
        self.tolerance_spin.setSingleStep(0.01)
        self.tolerance_spin.setDecimals(4)
        l2.addLayout(param_row('容差(mm)', self.tolerance_spin))

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.setSpacing(8)
        self.btn_icp = make_btn(
            '  ICP 配准', icn=icon('fa5s.magnet', C['accent']), kind='outline')
        self.btn_icp.clicked.connect(lambda: self.deviation_requested.emit(-1))

        self.btn_deviation = make_btn(
            '  计算偏差', icn=icon('fa5s.balance-scale', C['accent']), kind='solid')
        self.btn_deviation.clicked.connect(
            lambda: self.deviation_requested.emit(self.tolerance_spin.value()))

        btn_row.addWidget(self.btn_icp)
        btn_row.addWidget(self.btn_deviation)
        l2.addLayout(btn_row)

        self.stats_label = info_row()
        l2.addWidget(self.stats_label)
        layout.addWidget(c2)

        # ═══ 卡片 3: 截面分析 ═══
        c3, l3 = card('截面分析', 'fa5s.cut')
        self.axis_combo = QtWidgets.QComboBox()
        self.axis_combo.addItems(['X', 'Y', 'Z'])
        l3.addLayout(param_row('方向', self.axis_combo))

        self.section_pos = QtWidgets.QDoubleSpinBox()
        self.section_pos.setRange(-100, 100)
        self.section_pos.setValue(0)
        self.section_pos.setDecimals(3)
        l3.addLayout(param_row('位置', self.section_pos))

        self.btn_section = make_btn(
            '  生成截面', icn=icon('fa5s.vector-square', C['accent']), kind='solid')
        self.btn_section.clicked.connect(self._on_section)
        l3.addWidget(self.btn_section)

        self.section_info = info_row()
        l3.addWidget(self.section_info)
        layout.addWidget(c3)

        # ═══ 卡片 4: 三维测量 ═══
        c4, l4 = card('三维测量', 'fa5s.ruler-combined')
        self.btn_measure_mode = make_btn(
            '  开始点选', icn=icon('fa5s.crosshairs', C['accent']), kind='solid')
        self.btn_measure_mode.setCheckable(True)
        self.btn_measure_mode.toggled.connect(self._on_measure_toggle)
        l4.addWidget(self.btn_measure_mode)

        self.btn_measure_clear = make_btn(
            '  清除测量点', icn=icon('fa5s.undo', C['text_dim']), kind='outline')
        self.btn_measure_clear.clicked.connect(lambda: self.measure_clear_requested.emit())
        l4.addWidget(self.btn_measure_clear)

        self.measure_label = info_row('选点后在此显示距离')
        l4.addWidget(self.measure_label)
        layout.addWidget(c4)

        layout.addStretch()
        self.setWidget(container)

    def _on_curvature(self):
        ctype_map = {
            '平均曲率': 'mean', '高斯曲率': 'gaussian', '最大主曲率': 'max_principal'}
        self.curvature_requested.emit(ctype_map[self.curvature_combo.currentText()], {})

    def _on_section(self):
        self.section_requested.emit(
            self.axis_combo.currentText().lower(), self.section_pos.value())

    def _on_measure_toggle(self, checked):
        if checked:
            self.btn_measure_mode.setText('  停止点选')
            self.btn_measure_mode.setIcon(icon('fa5s.times', '#fff'))
        else:
            self.btn_measure_mode.setText('  开始点选')
            self.btn_measure_mode.setIcon(icon('fa5s.crosshairs', C['accent']))
        self.measure_mode_toggled.emit(checked)

    def update_deviation_stats(self, stats):
        self.stats_label.setText(
            f'Max: {stats["max"]:.4f}  ·  Min: {stats["min"]:.4f}\n'
            f'Avg: {stats["mean"]:.4f}  ·  Std: {stats["std"]:.4f}\n'
            f'RMS: {stats["rms"]:.4f} mm')

    def update_measurement(self, text):
        self.measure_label.setText(text)

    def update_section_info(self, radius):
        if radius < float('inf'):
            self.section_info.setText(f'最小曲率半径: {radius:.4f}')
        else:
            self.section_info.setText('无法计算曲率半径')
