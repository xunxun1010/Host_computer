"""三维测量工具 - 点选测距、角度测量"""
import numpy as np


def point_distance(p1, p2):
    """两点间欧氏距离"""
    return float(np.linalg.norm(np.array(p1) - np.array(p2)))


def three_point_angle(p1, p2, p3):
    """计算三点形成的角度 (p2为顶点)，返回角度（度）"""
    v1 = np.array(p1) - np.array(p2)
    v2 = np.array(p3) - np.array(p2)
    v1_n = np.linalg.norm(v1)
    v2_n = np.linalg.norm(v2)
    if v1_n < 1e-10 or v2_n < 1e-10:
        return 0.0
    cos_angle = np.clip(np.dot(v1, v2) / (v1_n * v2_n), -1.0, 1.0)
    return float(np.degrees(np.arccos(cos_angle)))


def section_curvature_radius(points_2d):
    """从截面二维点列估算最小曲率半径"""
    if len(points_2d) < 3:
        return float('inf')
    min_radius = float('inf')
    for i in range(1, len(points_2d) - 1):
        p0, p1, p2 = points_2d[i - 1], points_2d[i], points_2d[i + 1]
        x1, y1 = p1[0] - p0[0], p1[1] - p0[1]
        x2, y2 = p2[0] - p0[0], p2[1] - p0[1]
        cross = x1 * y2 - x2 * y1
        if abs(cross) < 1e-12:
            continue
        a = x1 * x1 + y1 * y1
        b = x2 * x2 + y2 * y2
        c = (x1 - x2) ** 2 + (y1 - y2) ** 2
        denom = 2 * abs(cross)
        radius = np.sqrt(a * b * c) / denom if denom > 1e-12 else float('inf')
        if radius < min_radius:
            min_radius = radius
    return min_radius
