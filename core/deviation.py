"""偏差比对 - 3D扫描数据与目标模型之间的偏差分析"""
import numpy as np
from scipy.spatial import KDTree


def compute_deviation(source_points, target_mesh):
    """计算源点云到目标网格的有符号距离

    Returns:
        distances: 带符号距离数组 (正=外侧/凸起, 负=内侧/凹陷)
        stats: dict with max, min, mean, std, rms, in_tolerance_ratio
    """
    target_pts = target_mesh.points

    # 构建目标点云的KD树
    tree = KDTree(target_pts)

    # 计算最近点距离
    dists, indices = tree.query(source_points)
    target_nn = target_pts[indices]

    # 估算法向量方向（用符号决定正负）
    if target_mesh.n_cells > 0 and target_mesh.active_normals is not None:
        normals = target_mesh.active_normals
        if len(normals) == len(target_pts):
            target_normals = normals[indices]
        else:
            target_normals = _estimate_normals(target_pts, indices, tree)
    else:
        target_normals = _estimate_normals(target_pts, indices, tree)

    # 有符号距离: 正=点在外侧/凸起方向
    vecs = source_points - target_nn
    signs = np.sign(np.sum(vecs * target_normals, axis=1))
    signed_dists = dists * signs

    stats = {
        'max': float(np.max(signed_dists)),
        'min': float(np.min(signed_dists)),
        'mean': float(np.mean(signed_dists)),
        'std': float(np.std(signed_dists)),
        'rms': float(np.sqrt(np.mean(signed_dists ** 2))),
        'max_abs': float(np.max(np.abs(signed_dists))),
    }
    return signed_dists, stats


def _estimate_normals(points, indices, tree):
    """KD树邻域法向量估计"""
    n = len(indices)
    normals = np.zeros((n, 3))
    for i, idx in enumerate(indices):
        nb_idx = tree.query(points[idx], k=min(15, len(points)))[1]
        nb = points[nb_idx]
        center = np.mean(nb, axis=0)
        cov = np.cov((nb - center).T)
        if np.linalg.matrix_rank(cov) >= 3:
            _, _, vt = np.linalg.svd(cov)
            normals[i] = vt[2]
        else:
            normals[i] = np.array([0.0, 0.0, 1.0])
        normals[i] /= np.linalg.norm(normals[i]) + 1e-10
    return normals


def deviation_to_colors(distances, tolerance=0.05):
    """偏差距离映射到颜色 (蓝=凹陷, 绿=合格, 红=凸起)

    Args:
        distances: 有符号距离数组
        tolerance: 合格区间 [-tolerance, tolerance]

    Returns:
        colors: (N, 3) RGB数组
    """
    max_abs = max(np.max(np.abs(distances)), tolerance * 3)
    colors = np.zeros((len(distances), 3))

    for i, d in enumerate(distances):
        if abs(d) <= tolerance:
            # 绿色表示合格
            colors[i] = [0.0, 0.8, 0.0]
        elif d < 0:
            # 蓝到青表示凹陷
            t = np.clip(abs(d) / max_abs, 0.0, 1.0)
            colors[i] = [0.0, 1.0 - t, t]
        else:
            # 黄到红表示凸起
            t = np.clip(d / max_abs, 0.0, 1.0)
            colors[i] = [t, 1.0 - t, 0.0]

    return colors


def icp_align(source_pts, target_pts, max_iter=50, tol=1e-6):
    """ICP点云配准 - 将source对齐到target

    Returns:
        aligned: 变换后的source点云
        transform: 4x4变换矩阵
    """
    src = np.array(source_pts, dtype=np.float64)
    tgt = np.array(target_pts, dtype=np.float64)
    src_h = np.hstack([src, np.ones((len(src), 1))])
    tree = KDTree(tgt)
    T_total = np.eye(4)
    prev_error = float('inf')

    for _ in range(max_iter):
        dists, indices = tree.query(src)
        correspondences = tgt[indices]
        cur_error = np.mean(dists)
        if abs(prev_error - cur_error) < tol:
            break
        prev_error = cur_error

        src_centroid = np.mean(src, axis=0)
        tgt_centroid = np.mean(correspondences, axis=0)
        src_c = src - src_centroid
        tgt_c = correspondences - tgt_centroid
        H = src_c.T @ tgt_c
        U, _, Vt = np.linalg.svd(H)
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0:
            Vt[2] *= -1
            R = Vt.T @ U.T
        t = tgt_centroid - R @ src_centroid
        T = np.eye(4)
        T[:3, :3] = R
        T[:3, 3] = t
        src = (T @ src_h.T).T[:, :3]
        src_h = np.hstack([src, np.ones((len(src), 1))])
        T_total = T @ T_total

    return src, T_total
