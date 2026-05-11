"""颜色映射工具"""
import numpy as np


def jet_colors(values, vmin=None, vmax=None):
    """MAPLAB jet colormap"""
    v = np.array(values, dtype=np.float64)
    v = np.nan_to_num(v, nan=0.0)
    if vmin is None:
        vmin = np.percentile(v, 5)
    if vmax is None:
        vmax = np.percentile(v, 95)
    if vmax - vmin < 1e-10:
        vmax = vmin + 1.0
    t = np.clip((v - vmin) / (vmax - vmin), 0.0, 1.0)
    r = np.clip(np.minimum(4 * t - 1.5, -4 * t + 4.5), 0, 1)
    g = np.clip(np.minimum(4 * t - 0.5, -4 * t + 3.5), 0, 1)
    b = np.clip(np.minimum(4 * t + 0.5, -4 * t + 2.5), 0, 1)
    return np.column_stack([r, g, b]), (vmin, vmax)


def deviation_colors(distances, tolerance=0.05):
    """偏差云图颜色: 蓝(凹) -> 绿(合格) -> 红(凸)"""
    d = np.array(distances, dtype=np.float64)
    max_abs = max(np.max(np.abs(d)), tolerance * 3)
    colors = np.zeros((len(d), 3))
    for i, dv in enumerate(d):
        if abs(dv) <= tolerance:
            colors[i] = [0.0, 0.8, 0.0]
        elif dv < 0:
            t = np.clip(abs(dv) / max_abs, 0.0, 1.0)
            colors[i] = [0.0, 1.0 - t, t]
        else:
            t = np.clip(dv / max_abs, 0.0, 1.0)
            colors[i] = [t, 1.0 - t, 0.0]
    return colors, (-max_abs, max_abs)
