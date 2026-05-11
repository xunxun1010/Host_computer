"""曲率计算 - 平均曲率、高斯曲率、最大主曲率"""
import numpy as np
from scipy.spatial import KDTree


def compute_curvature(mesh, curvature_type='mean', k_neighbors=20):
    """计算网格/点云每个顶点的曲率，返回标量数组

    curvature_type: 'mean' | 'gaussian' | 'max_principal'
    """
    points = mesh.points
    n = len(points)
    curvatures = np.zeros(n)
    tree = KDTree(points)

    for i in range(n):
        nb_indices = tree.query(points[i], k=min(k_neighbors + 1, n))[1][1:]
        nb_pts = points[nb_indices]
        center = np.mean(nb_pts, axis=0)
        cov = np.cov((nb_pts - center).T)
        if np.linalg.matrix_rank(cov) < 3:
            continue
        _, _, vt = np.linalg.svd(cov)
        normal = vt[2]
        normal = normal / np.linalg.norm(normal)
        # 在切平面中估计曲率
        curvatures[i] = _estimate_curvature_local(nb_pts - center, normal, curvature_type)

    curvatures = np.nan_to_num(curvatures, nan=0.0)
    return curvatures


def _estimate_curvature_local(centered_pts, normal, ctype):
    """局部曲率估算 - 用二次曲面拟合"""
    n_pts = len(centered_pts)
    if n_pts < 6:
        return 0.0
    # 建立局部坐标系
    v1 = np.array([1.0, 0.0, 0.0])
    if abs(np.dot(v1, normal)) > 0.9:
        v1 = np.array([0.0, 1.0, 0.0])
    u = np.cross(v1, normal)
    u = u / np.linalg.norm(u)
    v = np.cross(normal, u)
    # 投影到局部切平面
    u_coords = np.dot(centered_pts, u)
    v_coords = np.dot(centered_pts, v)
    w_coords = np.dot(centered_pts, normal)
    # 二次曲面拟合: w = a*u^2 + b*v^2 + c*u*v + d*u + e*v
    A = np.column_stack([
        u_coords ** 2,
        v_coords ** 2,
        u_coords * v_coords,
        u_coords,
        v_coords,
        np.ones_like(u_coords),
    ])
    coeffs, _, _, _ = np.linalg.lstsq(A, w_coords, rcond=None)
    a, b, c, d, e, f = coeffs

    if ctype == 'mean':
        H = a + b
    elif ctype == 'gaussian':
        H = 4 * a * b - c ** 2
    elif ctype == 'max_principal':
        mean = a + b
        gauss = 4 * a * b - c ** 2
        disc = max(mean ** 2 - gauss, 0)
        H = mean + np.sqrt(disc)
    else:
        H = a + b
    return H


def curvature_to_colors(curvature, vmin=None, vmax=None):
    """将曲率值映射到RGB颜色 (jet colormap)"""
    c = np.array(curvature, dtype=np.float64)
    c = np.nan_to_num(c, nan=0.0)
    if vmin is None:
        vmin = np.percentile(c, 5)
    if vmax is None:
        vmax = np.percentile(c, 95)
    if vmax - vmin < 1e-10:
        return np.zeros((len(c), 3), dtype=np.float64)
    c_norm = np.clip((c - vmin) / (vmax - vmin), 0.0, 1.0)
    return _jet_colormap(c_norm)


def _jet_colormap(t):
    """MATLAB jet colormap"""
    r = np.clip(np.minimum(4 * t - 1.5, -4 * t + 4.5), 0, 1)
    g = np.clip(np.minimum(4 * t - 0.5, -4 * t + 3.5), 0, 1)
    b = np.clip(np.minimum(4 * t + 0.5, -4 * t + 2.5), 0, 1)
    return np.column_stack([r, g, b])
