"""数据管理面板 — 卡片布局"""
import os
import qtawesome as qta
from PyQt5 import QtWidgets, QtCore
from ..widgets import card, info_row, make_btn, h_sep, C, icon


class DataPanel(QtWidgets.QDockWidget):
    data_loaded = QtCore.pyqtSignal(object, str, str)
    data_removed = QtCore.pyqtSignal(str)
    data_visibility_changed = QtCore.pyqtSignal(str, bool)
    generate_test_requested = QtCore.pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__('数据管理', parent)
        self.setMinimumWidth(240)
        self.setMaximumWidth(320)
        self.setFeatures(
            QtWidgets.QDockWidget.DockWidgetMovable |
            QtWidgets.QDockWidget.DockWidgetFloatable
        )

        container = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # ═══ 卡片 1: 数据源 ═══
        c1, l1 = card('数据源', 'fa5s.folder-open')
        self.btn_import = make_btn(
            '  打开文件...',
            icn=icon('fa5s.folder-open', C['accent']),
            kind='solid',
        )
        self.btn_import.clicked.connect(self._on_import)
        l1.addWidget(self.btn_import)

        # 测试数据行
        test_row = QtWidgets.QHBoxLayout()
        test_row.setSpacing(8)
        self.btn_test_pc = make_btn(
            '点云', icn=icon('fa5s.cloud', C['accent']), kind='outline')
        self.btn_test_pc.clicked.connect(lambda: self.generate_test_requested.emit('pointcloud'))

        self.btn_test_mesh = make_btn(
            '网格', icn=icon('fa5s.cube', C['accent']), kind='outline')
        self.btn_test_mesh.clicked.connect(lambda: self.generate_test_requested.emit('mesh'))

        test_row.addWidget(QtWidgets.QLabel('测试:'))
        test_row.addWidget(self.btn_test_pc)
        test_row.addWidget(self.btn_test_mesh)
        test_row.addStretch()
        l1.addLayout(test_row)
        layout.addWidget(c1)

        # ═══ 卡片 2: 图层 ═══
        c2, l2 = card('图层', 'fa5s.layer-group')
        self.layer_list = QtWidgets.QTreeWidget()
        self.layer_list.setHeaderLabels(['名称', '可见'])
        self.layer_list.setColumnWidth(0, 148)
        self.layer_list.setColumnWidth(1, 44)
        self.layer_list.setRootIsDecorated(False)
        self.layer_list.setIndentation(0)
        self.layer_list.itemChanged.connect(self._on_visibility_changed)
        l2.addWidget(self.layer_list)

        del_row = QtWidgets.QHBoxLayout()
        del_row.addStretch()
        btn_del = make_btn(
            '删除', icn=icon('fa5s.trash-alt', C['danger']), kind='danger')
        btn_del.setFixedWidth(80)
        btn_del.clicked.connect(self._on_remove)
        del_row.addWidget(btn_del)
        l2.addLayout(del_row)
        layout.addWidget(c2)

        layout.addStretch()
        self.setWidget(container)

    def add_layer(self, name, data_type):
        item = QtWidgets.QTreeWidgetItem([name, ''])
        item.setFlags(item.flags() | QtCore.Qt.ItemIsUserCheckable)
        item.setCheckState(1, QtCore.Qt.Checked)
        item.setData(0, QtCore.Qt.UserRole, data_type)
        self.layer_list.addTopLevelItem(item)

    def _on_import(self):
        filepath, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, '打开三维数据文件', '',
            '所有支持格式 (*.xyz *.csv *.txt *.pts *.stl *.ply *.obj);;'
            '点云 (*.xyz *.csv *.txt *.pts);;'
            '网格 (*.stl *.ply *.obj)')
        if not filepath:
            return
        from core.data_loader import load_file
        try:
            data, data_type = load_file(filepath)
            name = os.path.basename(filepath)
            self.add_layer(name, data_type)
            self.data_loaded.emit(data, data_type, name)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, '加载失败', str(e))

    def _on_visibility_changed(self, item, column):
        if column != 1:
            return
        name = item.text(0)
        visible = item.checkState(1) == QtCore.Qt.Checked
        self.data_visibility_changed.emit(name, visible)

    def _on_remove(self):
        items = self.layer_list.selectedItems()
        if not items:
            return
        for item in items:
            name = item.text(0)
            self.data_removed.emit(name)
            idx = self.layer_list.indexOfTopLevelItem(item)
            self.layer_list.takeTopLevelItem(idx)
