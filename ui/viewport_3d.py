"""3D视口控件 - 基于 PyVista QtInteractor"""
import numpy as np
import pyvista as pv
from pyvistaqt import QtInteractor
from PyQt5 import QtWidgets, QtCore


class Viewport3D(QtWidgets.QWidget):
    point_added = QtCore.pyqtSignal(tuple)
    points_cleared = QtCore.pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(600, 400)
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

        # 卡片边框包裹 PyVista 交互器
        card = QtWidgets.QFrame()
        card.setObjectName('card')
        card_layout = QtWidgets.QVBoxLayout(card)
        card_layout.setContentsMargins(2, 2, 2, 2)

        self.plotter = QtInteractor(card)
        card_layout.addWidget(self.plotter.interactor)
        layout.addWidget(card)

        self._setup_scene()
        self._actors = {}
        self._measurement_points = []
        self._pick_mode = False
        self._setup_picker()

    def _setup_scene(self):
        from .widgets import C
        self.plotter.set_background('#0d111d')
        self.plotter.add_axes(
            xlabel='X', ylabel='Y', zlabel='Z',
            color='#8892b0', line_width=1
        )
        self.plotter.show_grid(
            xtitle='X', ytitle='Y', ztitle='Z',
            color='#1e2d40', font_size=7,
        )
        # 不添加标题文字，让视口清爽
        self.plotter.enable_trackball_style()
        self.plotter.camera_position = 'iso'

        # 抑制 PyVista 默认的交互提示文本
        try:
            self.plotter.render_window.interactor().GetInteractorStyle()
        except Exception:
            pass

    def _setup_picker(self):
        from .widgets import C
        self.plotter.enable_point_picking(
            callback=self._on_point_picked,
            show_message=False,
            color=C['accent'],
            point_size=12,
            pickable_window=True,
        )

    def _on_point_picked(self, point):
        if self._pick_mode:
            self._measurement_points.append(tuple(point))
            self.plotter.add_points(
                np.array([point]),
                color='#00fcfc',
                point_size=14,
                render_points_as_spheres=True,
                name=f'_measure_pt_{len(self._measurement_points)}',
            )
            self.point_added.emit(tuple(point))

    # ── 测量模式 ──
    def start_pick_mode(self):
        self._pick_mode = True
        self._measurement_points.clear()
        self.remove_actors_by_prefix('_measure_pt_')

    def stop_pick_mode(self):
        self._pick_mode = False

    def get_measurement_points(self):
        return list(self._measurement_points)

    def clear_measurement_points(self):
        self._measurement_points.clear()
        self.remove_actors_by_prefix('_measure_pt_')
        self.points_cleared.emit()

    # ── 渲染方法 ──
    def add_pointcloud(self, points, name='pointcloud', colors=None,
                       point_size=5, opacity=1.0):
        self.remove_actor(name)
        if colors is None:
            colors = '#00bfff'
        actor = self.plotter.add_points(
            points, scalars=colors,
            rgb=True if isinstance(colors, np.ndarray) else False,
            point_size=point_size, opacity=opacity,
            render_points_as_spheres=True, name=name,
        )
        self._actors[name] = actor
        return actor

    def add_mesh(self, mesh, name='mesh', scalars=None, cmap='jet',
                 opacity=1.0, show_edges=False, color=None):
        self.remove_actor(name)
        if scalars is not None:
            actor = self.plotter.add_mesh(
                mesh, scalars=scalars, cmap=cmap, opacity=opacity,
                show_edges=show_edges, name=name,
                scalar_bar_args={
                    'title': '', 'color': '#8892b0',
                    'width': 0.35, 'height': 0.25,
                },
            )
        elif color is not None:
            actor = self.plotter.add_mesh(
                mesh, color=color, opacity=opacity,
                show_edges=show_edges, name=name,
            )
        else:
            actor = self.plotter.add_mesh(
                mesh, cmap=cmap, opacity=opacity,
                show_edges=show_edges, name=name,
            )
        self._actors[name] = actor
        return actor

    def add_wireframe(self, mesh, name='wireframe', color='#3a4560', line_width=1):
        self.remove_actor(name)
        edges = mesh.extract_all_edges()
        actor = self.plotter.add_mesh(
            edges, color=color, line_width=line_width, name=name
        )
        self._actors[name] = actor
        return actor

    def add_section_lines(self, points, name='section', color='#00fcfc', line_width=2):
        self.remove_actor(name)
        if len(points) < 2:
            return None
        n = len(points)
        edges = np.column_stack([
            np.full(n - 1, 2),
            np.arange(n - 1),
            np.arange(1, n),
        ])
        lines = pv.PolyData(points, lines=np.hstack([[n], *edges]))
        actor = self.plotter.add_mesh(
            lines, color=color, line_width=line_width, name=name
        )
        self._actors[name] = actor
        return actor

    def add_points(self, points, name='highlight_points', color='#00fcfc',
                   point_size=12):
        self.remove_actor(name)
        actor = self.plotter.add_points(
            points, color=color, point_size=point_size,
            render_points_as_spheres=True, name=name,
        )
        self._actors[name] = actor
        return actor

    def remove_actor(self, name):
        if name in self._actors:
            self.plotter.remove_actor(self._actors[name])
            del self._actors[name]

    def remove_actors_by_prefix(self, prefix):
        for name in list(self._actors.keys()):
            if name.startswith(prefix):
                self.plotter.remove_actor(self._actors[name])
                del self._actors[name]

    def clear_all(self):
        for name in list(self._actors.keys()):
            if not name.startswith('_measure_pt_'):
                self.plotter.remove_actor(self._actors[name])
                del self._actors[name]

    # ── 视角 ──
    def reset_camera(self):
        self.plotter.reset_camera()

    def view_xy(self):
        self.plotter.view_xy()
    def view_xz(self):
        self.plotter.view_xz()
    def view_yz(self):
        self.plotter.view_yz()
    def view_isometric(self):
        self.plotter.view_isometric()

    def screenshot(self, filepath):
        self.plotter.screenshot(filepath)
