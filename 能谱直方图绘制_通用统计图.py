import os
import glob
import numpy as np
import matplotlib.pyplot as plt
from scipy import ndimage
from scipy.interpolate import make_interp_spline
import tkinter as tk
from tkinter import filedialog
from tqdm import tqdm
import matplotlib

# ✅ 设置中文支持
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体支持中文
matplotlib.rcParams['axes.unicode_minus'] = False     # 正确显示负号

# 全局变量
energy_list = []
area_list = []
numb = 0

def center_particle_in_box(particle, original_data, box_size=64):
    rows = np.any(particle, axis=1)
    cols = np.any(particle, axis=0)
    if not np.any(rows) or not np.any(cols):
        return np.zeros((box_size, box_size), dtype=original_data.dtype)
    ymin, ymax = np.where(rows)[0][[0, -1]]
    xmin, xmax = np.where(cols)[0][[0, -1]]
    cropped = original_data[ymin:ymax+1, xmin:xmax+1]
    h, w = cropped.shape
    scale_factor = min(box_size / h, box_size / w) if max(h, w) > box_size else 1.0
    if scale_factor < 1.0:
        cropped = ndimage.zoom(cropped, scale_factor, order=1)
        h, w = cropped.shape
    y_center = (box_size - h) // 2
    x_center = (box_size - w) // 2
    centered = np.zeros((box_size, box_size), dtype=original_data.dtype)
    centered[y_center:y_center+h, x_center:x_center+w] = cropped
    return centered

def process_file(file_path):
    global energy_list, area_list, numb

    try:
        data = np.loadtxt(file_path)
    except Exception as e:
        print(f"❌ 无法读取 {file_path}，原因：{e}")
        return

    if data.ndim != 2:
        print(f"⚠️ 文件不是二维图像，跳过：{file_path}")
        return

    labeled, num_features = ndimage.label(data > 0)

    for feature_num in range(1, num_features + 1):
        mask = labeled == feature_num
        energy = np.sum(data[mask])
        area = np.sum(mask)

        if energy > 5 and area > 1:
            coordinates = np.argwhere(mask)
            center = np.mean(coordinates, axis=0)
            print(f"{os.path.basename(file_path)} 粒子#{feature_num} | 中心: ({center[0]:.1f}, {center[1]:.1f}) | 能量: {energy:.1f} | 面积: {area}")
            centered_particle = center_particle_in_box(mask, data)
            energy_list.append(energy)
            area_list.append(area)
            numb += 1

def select_folder():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title="选择含 .txt 粒子图像的文件夹")

def main():
    global energy_list, numb

    folder = select_folder()
    if not folder:
        print("❌ 未选择文件夹，程序终止。")
        return

    txt_files = glob.glob(os.path.join(folder, "*.txt"))
    if not txt_files:
        print("⚠️ 文件夹中没有 .txt 文件。")
        return

    print(f"📂 共找到 {len(txt_files)} 个 .txt 文件，开始处理...")

    for file_path in tqdm(txt_files, desc="处理进度", unit="文件"):
        process_file(file_path)

    print(f"\n✅ 粒子总数为：{numb}")
    if not energy_list:
        print("⚠️ 没有有效粒子，程序终止。")
        return

    # 能量直方图统计
    max_energy = max(energy_list)
    particle_counts, energy_bins = np.histogram(energy_list, bins=np.arange(0, max_energy + 20, 20))
    energy_centers = 0.5 * (energy_bins[1:] + energy_bins[:-1])

    # 平滑插值
    x_smooth = np.linspace(energy_centers.min(), energy_centers.max(), 500)
    spline = make_interp_spline(energy_centers, particle_counts)
    y_smooth = spline(x_smooth)

    # 绘图
    plt.figure(figsize=(10, 6))
    plt.bar(energy_centers, particle_counts, width=15, alpha=0.6, label='原始数据')
    plt.plot(x_smooth, y_smooth, color='red', label='平滑拟合曲线')
    plt.xlabel("能量")
    plt.ylabel("粒子个数")
    plt.title("粒子能谱分布图")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
