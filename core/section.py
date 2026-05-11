"""截面分析 - 任意方向平面截取、截面轮廓提取"""
import numpy as np


def slice_mesh(mesh, plane_origin, plane_normal):
    """用平面截取网格，返回截面轮廓点

    Args:
        mesh: PyVista PolyData 网格
        plane_origin: 平面上一点 (3,)
        plane_normal: 平面法向量 (3,)

    Returns:
        contour_points: 截面交线点 (N, 3)
    """
    origin = np.array(plane_origin, dtype=np.float64)
    normal = np.array(plane_normal, dtype=np.float64)
    normal = normal / np.linalg.norm(normal)

    # 利用PyVista的clip功能获取截面
    # 用两个方向clip得到薄切片
    thickness = mesh.length * 0.001
    above = mesh.clip(normal=normal, origin=origin + normal * thickness * 0.5, invert=False)
    below = mesh.clip(normal=-normal, origin=origin - normal * thickness * 0.5, invert=False)

    # 直接获取截面（如果支持）
    try:
        sliced = mesh.slice(normal=normal, origin=origin)
        if sliced.n_points > 0:
            return sliced.points
    except Exception:
        pass

    # 备用方案: 提取clip边界的点
    if above.n_points > 0 and below.n_points > 0:
        above_pts = set(map(tuple, np.round(above.points, decimals=6)))
        below_pts = set(map(tuple, np.round(below.points, decimals=6)))
        boundary = above_pts & below_pts
        if boundary:
            return np.array(list(boundary))

    return np.array([])


def slice_pointcloud(points, plane_origin, plane_normal, band_width=0.02):
    """提取点云在截面带内的点

    Returns:
        contour_points: 截面带内的点 (N, 3)
    """
    pts = np.array(points, dtype=np.float64)
    origin = np.array(plane_origin, dtype=np.float64)
    normal = np.array(plane_normal, dtype=np.float64)
    normal = normal / np.linalg.norm(normal)
    signed_dists = np.dot(pts - origin, normal)
    mask = np.abs(signed_dists) < band_width
    return pts[mask]


def section_plane_from_axes(axis, position, mesh):
    """根据轴方向和位置生成截面平面参数

    Args:
        axis: 'x' | 'y' | 'z'
        position: 截面在轴上的位置值
        mesh: 用于计算默认位置

    Returns:
        (origin, normal): 平面原点和法向量
    """
    bounds = mesh.bounds  # xmin, xmax, ymin, ymax, zmin, zmax
    if axis == 'x':
        return ([position, 0, 0], [1, 0, 0])
    elif axis == 'y':
        return ([0, position, 0], [0, 1, 0])
    elif axis == 'z':
        return ([0, 0, position], [0, 0, 1])
    else:
        raise ValueError(f"axis must be 'x', 'y', or 'z', got {axis}")
