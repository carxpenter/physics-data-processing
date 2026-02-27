import numpy as np
import matplotlib.pyplot as plt
import glob
from scipy import ndimage
from scipy.interpolate import make_interp_spline
import os
import csv
import tkinter as tk
from tkinter import filedialog, simpledialog


def process_data(file_paths, max_files):
    energy_list = []
    numb = 0

    selected_files = file_paths[:max_files] if max_files > 0 else file_paths

    for file_path in selected_files:
        try:
            data = np.loadtxt(file_path)
            if data.ndim != 2: continue  # 兼容 256 或 2048

            labeled, num_features = ndimage.label(data > 5)
            for feature in range(1, num_features + 1):
                mask = labeled == feature
                area = np.sum(mask)
                energy = np.sum(data[mask])

                if energy > 0 and 0 < area < 150:
                    energy_list.append(energy)
                    numb += 1
        except Exception as e:
            pass

    return energy_list, numb


def save_histogram_csv(file_name, energy_centers, particle_counts):
    # ✅ 修复了双重定义的函数
    with open(file_name, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Energy Center', 'Particle Count'])
        for center, count in zip(energy_centers, particle_counts):
            writer.writerow([center, count])


def main():
    root = tk.Tk()
    root.withdraw()
    folder = filedialog.askdirectory(title="选择包含 .txt 的数据文件夹")
    if not folder: return

    output_dir = filedialog.askdirectory(title="选择保存 CSV 数据的文件夹")
    if not output_dir: return

    file_paths = sorted(glob.glob(os.path.join(folder, '*ToT.txt')))
    if not file_paths:
        print("未找到文件")
        return

    # 弹窗询问处理数量
    max_files_str = simpledialog.askstring("文件数量限制",
                                           f"共发现 {len(file_paths)} 个文件。\n输入要处理的数量 (输入 0 或留空表示处理全部):",
                                           initialvalue="0")
    max_files = int(max_files_str) if max_files_str and max_files_str.isdigit() else 0

    print("正在处理，请稍候...")
    energy_list, total_particle_count = process_data(file_paths, max_files)
    print(f'✅ 粒子的总数量为: {total_particle_count}')

    if not energy_list: return

    # 统计直方图数据
    particle_counts, energy_bins = np.histogram(energy_list, bins=np.arange(0, max(energy_list) + 5, 5))
    energy_centers = (energy_bins[:-1] + energy_bins[1:]) / 2

    # 保存数据
    csv_path = os.path.join(output_dir, 'histogram_data_能谱.csv')
    save_histogram_csv(csv_path, energy_centers, particle_counts)
    print(f"✅ 直方图数据已保存至: {csv_path}")

    # 绘图（补上了丢失的平滑曲线）
    spline = make_interp_spline(energy_centers, particle_counts)
    energy_centers_smooth = np.linspace(energy_centers.min(), energy_centers.max(), 300)
    particle_counts_smooth = spline(energy_centers_smooth)

    plt.figure(figsize=(10, 6))
    plt.bar(energy_centers, particle_counts, width=4.5, align='center', label='Data Bar', alpha=0.7)
    plt.plot(energy_centers_smooth, particle_counts_smooth, color='red', label='Smoothed Fit')  # ✅ 修复
    plt.xlabel('Energy')
    plt.ylabel('Particle Count')
    plt.title('Particle Count vs. Energy')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()