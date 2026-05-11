"""共享 UI 工具 — 卡片容器、图标工厂"""
import qtawesome as qta
from PyQt5 import QtWidgets, QtCore, QtGui

# ── 全局配色常量 ──
C = {
    'bg':          '#0d111d',
    'card':        '#141c2e',
    'input':       '#1a2338',
    'border':      'rgba(0, 252, 252, 0.18)',
    'border_glow': 'rgba(0, 252, 252, 0.40)',
    'accent':      '#00fcfc',
    'accent_dark': '#00a0a0',
    'accent_dim':  '#006666',
    'text':        '#c8d6e5',
    'text_dim':    '#8892b0',
    'text_muted':  '#5a6680',
    'danger':      '#f05555',
    'success':     '#55cc88',
    'white':       '#e8f0f8',
}


def icon(name, color=C['accent_dark']):
    """快捷创建 qtawesome 图标"""
    return qta.icon(name, color=color)


def icon_btn(name, color=None, size=16):
    """创建按钮用图标"""
    return qta.icon(name, color=color or C['accent'])


def card(title, icon_name=None, parent=None):
    """创建模块化卡片容器，返回 (card_frame, content_layout)

    用法:
        card_widget, layout = card('曲率分析', 'fa5s.chart-line')
        layout.addWidget(...)
        outer_layout.addWidget(card_widget)
    """
    frame = QtWidgets.QFrame(parent)
    frame.setObjectName('card')
    frame.setStyleSheet(f"""
        QFrame#card {{
            background-color: {C['card']};
            border: 1px solid {C['border']};
            border-radius: 8px;
            padding: 0px;
        }}
    """)

    outer = QtWidgets.QVBoxLayout(frame)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(0)

    # 标题栏
    title_bar = QtWidgets.QWidget()
    title_bar.setStyleSheet(f"""
        QWidget {{
            background-color: transparent;
            border-bottom: 1px solid {C['border']};
            padding: 0px;
        }}
    """)
    title_layout = QtWidgets.QHBoxLayout(title_bar)
    title_layout.setContentsMargins(14, 10, 14, 8)
    title_layout.setSpacing(8)

    if icon_name:
        icn = QtWidgets.QLabel()
        icn.setPixmap(qta.icon(icon_name, color=C['accent']).pixmap(16, 16))
        title_layout.addWidget(icn)

    lbl = QtWidgets.QLabel(title)
    lbl.setStyleSheet(f"""
        QLabel {{
            color: {C['accent']};
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.5px;
            border: none;
            background: transparent;
        }}
    """)
    title_layout.addWidget(lbl)
    title_layout.addStretch()
    outer.addWidget(title_bar)

    # 内容区
    inner = QtWidgets.QWidget()
    inner.setStyleSheet('background: transparent; border: none;')
    content_layout = QtWidgets.QVBoxLayout(inner)
    content_layout.setContentsMargins(14, 12, 14, 12)
    content_layout.setSpacing(8)
    outer.addWidget(inner)

    return frame, content_layout


def info_row(text=''):
    """创建暗色信息显示行"""
    lbl = QtWidgets.QLabel(text)
    lbl.setWordWrap(True)
    lbl.setStyleSheet(f"""
        QLabel {{
            color: {C['text_dim']};
            font-size: 11px;
            padding: 6px 10px;
            background-color: {C['input']};
            border-radius: 4px;
            border: 1px solid {C['border']};
        }}
    """)
    return lbl


def param_row(label_text, widget, label_width=52):
    """创建 标签+控件 的参数行"""
    row = QtWidgets.QHBoxLayout()
    row.setSpacing(8)
    lbl = QtWidgets.QLabel(label_text)
    lbl.setFixedWidth(label_width)
    lbl.setStyleSheet(f'color: {C["text_dim"]}; font-size: 12px; border: none; background: transparent;')
    row.addWidget(lbl)
    row.addWidget(widget)
    return row


def make_btn(text, icn=None, kind='solid', cursor=True):
    """统一按钮工厂

    kind: 'solid' | 'outline' | 'danger'
    """
    btn = QtWidgets.QPushButton(text)
    if icn:
        btn.setIcon(icn)
        btn.setIconSize(QtCore.QSize(16, 16))
    if cursor:
        btn.setCursor(QtCore.Qt.PointingHandCursor)

    if kind == 'outline':
        btn.setObjectName('btnOutline')
    elif kind == 'danger':
        btn.setObjectName('btnDanger')
    # solid uses default (no object name needed)
    return btn


def h_sep():
    f = QtWidgets.QFrame()
    f.setObjectName('sep')
    f.setStyleSheet(f'QFrame#sep {{ color: {C["border"]}; border: none; max-height: 1px; }}')
    f.setFrameShape(QtWidgets.QFrame.HLine)
    f.setFrameShadow(QtWidgets.QFrame.Plain)
    return f
