"""多格式三维数据加载器 - 支持 XYZ/CSV/STL/PLY/OBJ"""
import os
import numpy as np
import pyvista as pv


def load_file(filepath):
    """自动检测格式并加载文件，返回 (data, data_type)
    data_type: 'pointcloud' | 'mesh'
    """
    ext = os.path.splitext(filepath)[1].lower()
    if ext in ('.xyz', '.csv', '.txt', '.pts'):
        return load_pointcloud(filepath), 'pointcloud'
    elif ext in ('.stl', '.ply', '.obj'):
        return load_mesh(filepath), 'mesh'
    else:
        raise ValueError(f"不支持的文件格式: {ext}")


def load_pointcloud(filepath):
    """加载点云文件 (XYZ/CSV/TXT/PTS)，返回 PyVista PolyData"""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == '.pts':
        points = _read_pts(filepath)
    else:
        points = _read_xyz_csv(filepath)
    pdata = pv.PolyData(points)
    pdata['z'] = points[:, 2]  # 默认按Z轴着色
    return pdata


def load_mesh(filepath):
    """加载网格文件 (STL/PLY/OBJ)，返回 PyVista PolyData"""
    mesh = pv.read(filepath)
    if isinstance(mesh, pv.MultiBlock):
        mesh = mesh.combine()
    if mesh.n_points > 0 and mesh.n_cells > 0:
        mesh['z'] = mesh.points[:, 2]
    return mesh


def _read_xyz_csv(filepath):
    """读取通用XYZ/CSV/TXT格式，自动跳过非数字行"""
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        lines = f.readlines()
    data_lines = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#') or line.startswith('//'):
            continue
        parts = line.replace(',', ' ').split()
        if len(parts) >= 3:
            try:
                float(parts[0]), float(parts[1]), float(parts[2])
                data_lines.append(parts)
            except ValueError:
                continue
    if not data_lines:
        raise ValueError("未找到有效坐标数据")
    arr = np.array(data_lines, dtype=np.float64)
    return arr[:, :3]


def _read_pts(filepath):
    """读取PTS格式点云（Leica格式）"""
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        lines = f.readlines()
    data = []
    in_header = True
    for line in lines:
        line = line.strip()
        if line.startswith('#'):
            continue
        parts = line.replace(',', ' ').split()
        if len(parts) >= 3:
            try:
                x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
                data.append([x, y, z])
                in_header = False
            except ValueError:
                continue
    if not data:
        raise ValueError("PTS文件未找到有效坐标数据")
    return np.array(data)


def generate_test_data(n_points=5000, noise_level=0.02):
    """生成模拟水火弯板点云——弯曲的钢板形状带噪声"""
    # 生成矩形板: X方向长, Y方向宽
    x = np.linspace(-2, 2, int(np.sqrt(n_points * 4)))
    y = np.linspace(-1, 1, int(np.sqrt(n_points)))
    xx, yy = np.meshgrid(x, y)
    # 水火弯板特征: 双曲率变形 + 加热线痕迹
    zz = (0.3 * np.sin(0.8 * xx) * np.cos(0.6 * yy)
          + 0.2 * np.cos(1.5 * xx) * np.sin(0.4 * yy)
          - 0.1 * np.sin(2.0 * yy))
    # 添加加热线痕迹（局部凸起）
    heat_lines = 0.05 * np.exp(-((xx - 0.5) / 0.15)**2) + 0.04 * np.exp(-((xx + 1.0) / 0.12)**2)
    zz += heat_lines
    # 添加随机噪声
    zz += noise_level * np.random.randn(*zz.shape)
    points = np.column_stack([xx.ravel(), yy.ravel(), zz.ravel()])
    return points[:n_points]


def generate_test_mesh(nx=80, ny=40):
    """生成模拟水火弯板的目标网格（设计形状）"""
    x = np.linspace(-2, 2, nx)
    y = np.linspace(-1, 1, ny)
    xx, yy = np.meshgrid(x, y)
    zz = (0.3 * np.sin(0.8 * xx) * np.cos(0.6 * yy)
          + 0.2 * np.cos(1.5 * xx) * np.sin(0.4 * yy)
          - 0.1 * np.sin(2.0 * yy))
    grid = pv.StructuredGrid(xx, yy, zz)
    mesh = grid.extract_surface()
    mesh['z'] = mesh.points[:, 2]
    return mesh
