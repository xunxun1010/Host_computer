"""主窗口 - 菜单栏、工具栏、停靠面板管理、信号路由"""
import numpy as np
import pyvista as pv
import qtawesome as qta
from PyQt5 import QtWidgets, QtCore, QtGui

from .viewport_3d import Viewport3D
from .panels.data_panel import DataPanel
from .panels.analysis_panel import AnalysisPanel
from .panels.legend_panel import LegendPanel
from .widgets import C, icon as _icon

from core.data_loader import generate_test_data, generate_test_mesh
from core.curvature import compute_curvature
from core.deviation import compute_deviation, icp_align
from core.measurement import point_distance, section_curvature_radius
from core.section import slice_mesh, slice_pointcloud, section_plane_from_axes
from utils.colormap import jet_colors, deviation_colors


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('水火弯板 · 三维重建')
        self.setMinimumSize(1280, 800)
        self.resize(1600, 900)

        self._datasets = {}
        self._current_mesh = None
        self._setup_ui()
        self._connect_signals()

    def center_on_screen(self):
        screen = self.screen().availableGeometry()
        self.move(
            (screen.width() - self.width()) // 2,
            (screen.height() - self.height()) // 2)

    def _setup_ui(self):
        # ── 3D 视口（内部已带卡片边框）──
        self.viewport = Viewport3D()
        self.setCentralWidget(self.viewport)

        # ── 停靠面板 ──
        self.data_panel = DataPanel()
        self.addDockWidget(QtCore.Qt.LeftDockWidgetArea, self.data_panel)

        self.analysis_panel = AnalysisPanel()
        self.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.analysis_panel)

        self.legend_panel = LegendPanel()
        self.addDockWidget(QtCore.Qt.RightDockWidgetArea, self.legend_panel)

        self._setup_menubar()
        self._setup_toolbar()

        self.statusbar = self.statusBar()
        self._status_label = QtWidgets.QLabel('就绪')
        self.statusbar.addWidget(self._status_label)
        self.statusbar.addPermanentWidget(
            QtWidgets.QLabel('Ctrl+O 导入  ·  Ctrl+S 截图  ·  Ctrl+Q 退出'))

    def _setup_menubar(self):
        mb = self.menuBar()
        file_menu = mb.addMenu(' 文件 ')
        for label, shortcut, slot in [
            ('导入数据...', 'Ctrl+O', self.data_panel._on_import),
            ('截图保存...', 'Ctrl+S', self._on_screenshot),
        ]:
            act = QtWidgets.QAction(label, self)
            act.setShortcut(shortcut)
            act.triggered.connect(slot)
            file_menu.addAction(act)
        file_menu.addSeparator()
        act_quit = QtWidgets.QAction('退出', self)
        act_quit.setShortcut('Ctrl+Q')
        act_quit.triggered.connect(self.close)
        file_menu.addAction(act_quit)

        view_menu = mb.addMenu(' 视图 ')
        for label, slot in [
            ('等轴测', self.viewport.view_isometric),
            ('XY 俯视', self.viewport.view_xy),
            ('XZ 正视', self.viewport.view_xz),
            ('YZ 侧视', self.viewport.view_yz),
        ]:
            act = QtWidgets.QAction(label, self)
            act.triggered.connect(slot)
            view_menu.addAction(act)
        view_menu.addSeparator()
        act_reset = QtWidgets.QAction('重置视角', self)
        act_reset.triggered.connect(self.viewport.reset_camera)
        view_menu.addAction(act_reset)

        help_menu = mb.addMenu(' 帮助 ')
        act_about = QtWidgets.QAction('关于', self)
        act_about.triggered.connect(lambda: QtWidgets.QMessageBox.about(
            self, '关于',
            '水火弯板三维重建可视化系统\n\n'
            '船舶制造 — 线加热弯板工艺\n'
            '三维扫描数据可视化与分析'))
        help_menu.addAction(act_about)

    def _setup_toolbar(self):
        tb = self.addToolBar('主工具栏')
        tb.setMovable(False)
        tb.setIconSize(QtCore.QSize(18, 18))

        actions = [
            ('导入', 'Ctrl+O', 'fa5s.folder-open', self.data_panel._on_import),
            (None, None, None, None),
            ('等轴测', '', 'fa5s.cube', self.viewport.view_isometric),
            ('俯视', '', 'fa5s.arrow-down', self.viewport.view_xy),
            ('正视', '', 'fa5s.arrow-right', self.viewport.view_xz),
            ('侧视', '', 'fa5s.arrow-left', self.viewport.view_yz),
            (None, None, None, None),
            ('截图', 'Ctrl+S', 'fa5s.camera', self._on_screenshot),
        ]
        for entry in actions:
            if entry[0] is None:
                tb.addSeparator()
                continue
            label, shortcut, icon_name, slot = entry
            act = QtWidgets.QAction(_icon(icon_name, C['text_dim']), label, self)
            if shortcut:
                act.setShortcut(shortcut)
            act.triggered.connect(slot)
            tb.addAction(act)

    # ── 信号连接 ──
    def _connect_signals(self):
        self.data_panel.data_loaded.connect(self._on_data_loaded)
        self.data_panel.data_removed.connect(self._on_data_removed)
        self.data_panel.data_visibility_changed.connect(self._on_visibility_changed)
        self.data_panel.generate_test_requested.connect(self._on_generate_test)

        self.analysis_panel.curvature_requested.connect(self._on_curvature)
        self.analysis_panel.deviation_requested.connect(self._on_deviation)
        self.analysis_panel.section_requested.connect(self._on_section)
        self.analysis_panel.measure_mode_toggled.connect(self._on_measure_toggle)
        self.analysis_panel.measure_clear_requested.connect(self._on_measure_clear)

        self.viewport.point_added.connect(self._on_measure_point_added)

    def _status(self, msg):
        self._status_label.setText(msg)

    # ── 数据 ──
    def _on_data_loaded(self, data, data_type, name):
        self._datasets[name] = (data, data_type)
        if data_type == 'pointcloud':
            self.viewport.add_pointcloud(
                data.points, name=name,
                point_size=6 if len(data.points) > 10000 else 10)
        else:
            self.viewport.add_mesh(data, name=name)
            self.viewport.add_wireframe(data, name=f'{name}_wf', color='#3a4560')
            self._current_mesh = data
        self.viewport.reset_camera()
        self._status(f'已加载: {name}  ·  {data.n_points} 点')

    def _on_data_removed(self, name):
        for sfx in ['', '_wf', '_deviation', '_curvature']:
            self.viewport.remove_actor(f'{name}{sfx}')
        self._datasets.pop(name, None)
        self._status(f'已移除: {name}')

    def _on_visibility_changed(self, name, visible):
        if name in self.viewport._actors:
            self.viewport._actors[name].SetVisibility(visible)

    def _on_generate_test(self, data_type):
        if data_type == 'pointcloud':
            points = generate_test_data(5000, noise_level=0.03)
            pdata = pv.PolyData(points)
            name = '扫描点云'
            self._datasets[name] = (pdata, 'pointcloud')
            self.viewport.add_pointcloud(points, name=name, point_size=6)
            self.data_panel.add_layer(name, 'pointcloud')
        else:
            mesh = generate_test_mesh(80, 40)
            name = '设计模型'
            self._datasets[name] = (mesh, 'mesh')
            self.viewport.add_mesh(mesh, name=name)
            self.viewport.add_wireframe(mesh, name=f'{name}_wf', color='#3a4560')
            self._current_mesh = mesh
            self.data_panel.add_layer(name, 'mesh')
        self.viewport.reset_camera()
        self._status(f'已生成: {name}')

    # ── 曲率 ──
    def _on_curvature(self, ctype, options):
        mesh = self._current_mesh
        if mesh is None:
            for data, d_type in self._datasets.values():
                if d_type == 'mesh':
                    mesh = data
                    break
        if mesh is None:
            QtWidgets.QMessageBox.warning(self, '无数据', '请先加载或生成网格模型')
            return
        self._status('计算曲率中...')
        QtWidgets.QApplication.processEvents()
        curv = compute_curvature(mesh, curvature_type=ctype)
        _, (vmin, vmax) = jet_colors(curv)
        cname = f'{self._mesh_name(mesh)}_curvature'
        self.viewport.add_mesh(mesh, name=cname, scalars=curv, cmap='jet')
        self.legend_panel.update_colormap(
            title={'mean': '平均曲率 (1/m)', 'gaussian': '高斯曲率 (1/m2)',
                   'max_principal': '最大主曲率 (1/m)'}.get(ctype, '曲率'),
            vmin=vmin, vmax=vmax)
        self._status(f'曲率完成  ·  [{vmin:.3f}, {vmax:.3f}]')

    def _mesh_name(self, mesh):
        for name, (data, _) in self._datasets.items():
            if id(data) == id(mesh):
                return name
        return 'target'

    # ── 偏差 ──
    def _on_deviation(self, tolerance):
        pc_data, pc_name = None, None
        mesh_data = None
        for name, (data, d_type) in self._datasets.items():
            if d_type == 'pointcloud' and pc_data is None:
                pc_data, pc_name = data, name
            if d_type == 'mesh' and mesh_data is None:
                mesh_data = data
        if pc_data is None or mesh_data is None:
            QtWidgets.QMessageBox.warning(
                self, '数据不足',
                '偏差比对需同时有点云和网格。\n先生成"扫描点云"和"设计模型"。')
            return
        self._status('计算偏差中...')
        QtWidgets.QApplication.processEvents()
        if tolerance < 0:
            aligned, _ = icp_align(pc_data.points, mesh_data.points)
            pc_data = pv.PolyData(aligned)
            self._status('ICP 配准完成')
        dists, stats = compute_deviation(pc_data.points, mesh_data)
        if tolerance > 0:
            colors, (vmin, vmax) = deviation_colors(dists, tolerance=tolerance)
            self.viewport.add_pointcloud(
                pc_data.points, name=f'{pc_name}_deviation',
                colors=colors, point_size=6)
            self.legend_panel.update_deviation_legend(vmin, vmax, tolerance)
            self.analysis_panel.update_deviation_stats(stats)
            self._status(f'偏差完成  ·  Max={stats["max"]:.3f}  RMS={stats["rms"]:.3f}mm')

    # ── 截面 ──
    def _on_section(self, axis, position):
        mesh = self._current_mesh
        if mesh is None:
            for data, d_type in self._datasets.values():
                if d_type == 'mesh':
                    mesh = data
                    break
        if mesh is None:
            QtWidgets.QMessageBox.warning(self, '无网格', '请先加载网格模型')
            return
        origin, normal = section_plane_from_axes(axis, position, mesh)
        pts = slice_mesh(mesh, origin, normal)
        if len(pts) < 2:
            for data, d_type in self._datasets.values():
                if d_type == 'pointcloud':
                    pts = slice_pointcloud(data.points, origin, normal, band_width=0.05)
                    break
        if len(pts) >= 2:
            self.viewport.add_section_lines(pts, name='section_current', color='#00fcfc', line_width=3)
            center = np.mean(pts, axis=0)
            pts_c = pts - center
            if abs(normal[0]) > 0.9:
                pts_2d = pts_c[:, 1:3]
            elif abs(normal[1]) > 0.9:
                pts_2d = pts_c[:, [0, 2]]
            else:
                pts_2d = pts_c[:, :2]
            radius = section_curvature_radius(pts_2d)
            self.analysis_panel.update_section_info(radius)
            self._status(f'截面 {axis}={position:.3f}  ·  {len(pts)}点  ·  Rmin={radius:.3f}')
        else:
            self._status(f'截面 {axis}={position:.3f}  ·  无交点')

    # ── 测量 ──
    def _on_measure_toggle(self, checked):
        if checked:
            self.viewport.start_pick_mode()
            self._status('测量模式: 在视口中点击选取测量点')
        else:
            self.viewport.stop_pick_mode()

    def _on_measure_clear(self):
        self.viewport.clear_measurement_points()
        self.analysis_panel.update_measurement('选点后在此显示距离')

    def _on_measure_point_added(self, pt):
        pts = self.viewport.get_measurement_points()
        if len(pts) == 1:
            self.analysis_panel.update_measurement(
                f'P1: ({pts[0][0]:.3f}, {pts[0][1]:.3f}, {pts[0][2]:.3f})\n— 请选取 P2')
        elif len(pts) == 2:
            d = point_distance(pts[0], pts[1])
            self.analysis_panel.update_measurement(
                f'P1: ({pts[0][0]:.3f}, {pts[0][1]:.3f}, {pts[0][2]:.3f})\n'
                f'P2: ({pts[1][0]:.3f}, {pts[1][1]:.3f}, {pts[1][2]:.3f})\n'
                f'距离: {d:.4f} mm')
        elif len(pts) >= 3:
            d = point_distance(pts[-2], pts[-1])
            self.analysis_panel.update_measurement(
                f'{len(pts)}个点  ·  最近距离: {d:.4f} mm')

    # ── 截图 ──
    def _on_screenshot(self):
        filepath, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, '保存截图', 'screenshot.png', 'PNG (*.png);;JPEG (*.jpg)')
        if filepath:
            self.viewport.screenshot(filepath)
            self._status(f'截图已保存: {filepath}')
