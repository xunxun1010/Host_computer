"""水火弯板三维重建可视化系统 - 入口"""
import sys
from PyQt5 import QtWidgets, QtCore, QtGui
from ui.widgets import C as _C

QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)


def build_stylesheet():
    c = _C
    return f"""
    /* ═══════════════════════════════════════
       水火弯板三维重建 — 全局样式表
       ═══════════════════════════════════════ */

    QMainWindow {{
        background-color: {c['bg']};
    }}

    /* ── 字体 ── */
    * {{
        font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif;
    }}

    /* ── 停靠面板 ── */
    QDockWidget {{
        background-color: {c['bg']};
        border: none;
        font-size: 12px;
        color: {c['text']};
    }}
    QDockWidget::title {{
        background-color: #101624;
        border: none;
        border-bottom: 1px solid {c['border']};
        padding: 8px 16px;
        font-size: 12px;
        font-weight: 600;
        color: {c['text_dim']};
        letter-spacing: 1px;
        text-align: left;
        padding-left: 16px;
    }}

    /* ── 卡片容器 ── */
    QFrame#card {{
        background-color: {c['card']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 0px;
    }}

    /* ── 按钮 — 实心 ── */
    QPushButton {{
        background-color: {c['accent_dark']};
        color: {c['white']};
        border: none;
        border-radius: 5px;
        padding: 7px 15px;
        font-size: 12px;
        font-weight: 500;
        min-height: 14px;
    }}
    QPushButton:hover {{
        background-color: #00b8b8;
    }}
    QPushButton:pressed {{
        background-color: {c['accent_dim']};
    }}
    QPushButton:disabled {{
        background-color: #1a2235;
        color: {c['text_muted']};
    }}
    QPushButton:checked {{
        background-color: {c['danger']};
        color: #fff;
    }}
    QPushButton:checked:hover {{
        background-color: #ff6666;
    }}

    /* 按钮 — 轮廓线 */
    QPushButton#btnOutline {{
        background-color: transparent;
        border: 1px solid {c['accent_dark']};
        color: {c['accent']};
    }}
    QPushButton#btnOutline:hover {{
        background-color: rgba(0, 160, 160, 0.12);
        border-color: {c['accent']};
    }}
    QPushButton#btnOutline:pressed {{
        background-color: rgba(0, 160, 160, 0.25);
    }}

    /* 按钮 — 危险/删除 */
    QPushButton#btnDanger {{
        background-color: transparent;
        border: 1px solid {c['danger']};
        color: {c['danger']};
        font-weight: 500;
    }}
    QPushButton#btnDanger:hover {{
        background-color: {c['danger']};
        color: #fff;
    }}

    /* ── 输入控件 ── */
    QComboBox {{
        background-color: {c['input']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 5px;
        padding: 6px 10px;
        font-size: 12px;
        min-height: 16px;
    }}
    QComboBox:hover {{
        border-color: {c['accent_dark']};
    }}
    QComboBox:focus {{
        border-color: {c['accent']};
    }}
    QComboBox::drop-down {{
        border: none;
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 20px;
        padding-right: 8px;
    }}
    QComboBox::down-arrow {{
        border: none;
    }}
    QComboBox QAbstractItemView {{
        background-color: {c['card']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 4px;
        selection-background-color: {c['accent_dark']};
        selection-color: #fff;
        outline: none;
    }}

    QDoubleSpinBox, QSpinBox {{
        background-color: {c['input']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 5px;
        padding: 6px 10px;
        font-size: 12px;
        min-height: 16px;
    }}
    QDoubleSpinBox:hover, QSpinBox:hover {{
        border-color: {c['accent_dark']};
    }}
    QDoubleSpinBox:focus, QSpinBox:focus {{
        border-color: {c['accent']};
    }}

    /* ── 树形列表 ── */
    QTreeWidget {{
        background-color: {c['input']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 5px;
        font-size: 12px;
        alternate-background-color: #182036;
        outline: none;
        padding: 2px;
    }}
    QTreeWidget::item {{
        padding: 4px 8px;
        border-radius: 3px;
        min-height: 22px;
    }}
    QTreeWidget::item:selected {{
        background-color: {c['accent_dark']};
        color: #fff;
    }}
    QTreeWidget::item:hover:!selected {{
        background-color: #1c2a44;
    }}
    QHeaderView::section {{
        background-color: #111928;
        color: {c['text_dim']};
        border: none;
        border-bottom: 1px solid {c['border']};
        padding: 5px 8px;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.5px;
    }}

    /* ── 标签 ── */
    QLabel {{
        color: {c['text']};
        font-size: 12px;
        background: transparent;
        border: none;
    }}

    /* ── 滚动条 ── */
    QScrollArea {{
        background: transparent;
        border: none;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 6px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background-color: {c['text_muted']};
        border-radius: 3px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background-color: {c['accent_dark']};
    }}
    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QScrollBar:horizontal {{
        background: transparent;
        height: 6px;
    }}
    QScrollBar::handle:horizontal {{
        background-color: {c['text_muted']};
        border-radius: 3px;
        min-width: 30px;
    }}
    QScrollBar::handle:horizontal:hover {{
        background-color: {c['accent_dark']};
    }}
    QScrollBar::add-line:horizontal,
    QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    /* ── 菜单栏 ── */
    QMenuBar {{
        background-color: #0f1624;
        color: {c['text_dim']};
        border-bottom: 1px solid {c['border']};
        padding: 1px 0;
        font-size: 12px;
    }}
    QMenuBar::item {{
        padding: 5px 12px;
        border-radius: 3px;
        margin: 2px;
    }}
    QMenuBar::item:selected {{
        background-color: #1a2338;
        color: {c['accent']};
    }}
    QMenu {{
        background-color: {c['card']};
        color: {c['text']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 6px;
    }}
    QMenu::item {{
        padding: 7px 32px 7px 16px;
        border-radius: 4px;
    }}
    QMenu::item:selected {{
        background-color: {c['accent_dark']};
        color: #fff;
    }}
    QMenu::separator {{
        height: 1px;
        background: {c['border']};
        margin: 4px 8px;
    }}

    /* ── 工具栏 ── */
    QToolBar {{
        background-color: #0f1624;
        border-bottom: 1px solid {c['border']};
        padding: 4px 8px;
        spacing: 4px;
    }}
    QToolBar QToolButton {{
        background: transparent;
        color: {c['text_dim']};
        border: 1px solid transparent;
        border-radius: 4px;
        padding: 4px 10px;
        font-size: 12px;
        margin: 1px;
    }}
    QToolBar QToolButton:hover {{
        background-color: #1a2338;
        color: {c['accent']};
        border-color: {c['border']};
    }}
    QToolBar QToolButton:pressed {{
        background-color: #0d111d;
    }}
    QToolBar::separator {{
        width: 1px;
        margin: 3px 6px;
        background-color: {c['border']};
    }}

    /* ── 状态栏 ── */
    QStatusBar {{
        background-color: #0f1624;
        color: {c['text_muted']};
        border-top: 1px solid {c['border']};
        font-size: 11px;
        padding: 3px 12px;
        min-height: 24px;
    }}

    /* ── 工具提示 ── */
    QToolTip {{
        background-color: {c['card']};
        color: {c['text']};
        border: 1px solid {c['accent_dark']};
        border-radius: 4px;
        padding: 6px 10px;
        font-size: 11px;
    }}

    /* ── 消息框 ── */
    QMessageBox {{
        background-color: {c['card']};
    }}
    QMessageBox QLabel {{
        color: {c['text']};
        font-size: 13px;
    }}

    /* ── 分割线 ── */
    QFrame#sep {{
        border: none;
        max-height: 1px;
        min-height: 1px;
        background-color: {c['border']};
        margin: 2px 0;
    }}
    """


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName('水火弯板三维重建可视化系统')
    app.setStyle('Fusion')

    # Fusion 原生调色板（最小化原生控件色差）
    palette = app.palette()
    palette.setColor(palette.Window, QtGui.QColor(_C['bg']))
    palette.setColor(palette.WindowText, QtGui.QColor(_C['text']))
    palette.setColor(palette.Base, QtGui.QColor(_C['input']))
    palette.setColor(palette.Text, QtGui.QColor(_C['text']))
    palette.setColor(palette.Button, QtGui.QColor(_C['accent_dark']))
    palette.setColor(palette.ButtonText, QtGui.QColor(_C['white']))
    palette.setColor(palette.Highlight, QtGui.QColor(_C['accent_dark']))
    palette.setColor(palette.HighlightedText, QtGui.QColor('#ffffff'))
    app.setPalette(palette)

    app.setStyleSheet(build_stylesheet())

    from ui.main_window import MainWindow
    window = MainWindow()
    window.center_on_screen()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
