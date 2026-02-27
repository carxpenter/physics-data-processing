import numpy as np
import os
import glob
import tkinter as tk
from tkinter import filedialog
from scipy import ndimage
from tqdm import tqdm
from numba import njit

# 全局统计
num = 0
total_energy = 0.0
total_area = 0

# 🚀 用 numba 加速像素分析
@njit
def compute_particle_stats(data, labels, num_features):
    n = 0
    energy_sum = 0.0
    area_sum = 0

    for feature in range(1, num_features + 1):
        mask = labels == feature
        area = np.sum(mask)
        if area <= 10:
            continue
        energy = np.sum(data * mask)
        if energy > 0:
            n += 1
            energy_sum += energy
            area_sum += area

    return n, energy_sum, area_sum

def process_file(file_path):
    try:
        data = np.loadtxt(file_path)
    except Exception as e:
        print(f"❌ 无法读取文件 {file_path}: {e}")
        return 0, 0.0, 0

    if data.ndim != 2:
        print(f"⚠️ 文件格式错误，非2维数组：{file_path}")
        return 0, 0.0, 0

    labels, num_features = ndimage.label(data > 0)
    return compute_particle_stats(data, labels, num_features)

def select_folder():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title="选择包含 .txt 文件的文件夹")

def main():
    global num, total_area, total_energy

    folder = select_folder()
    if not folder:
        print("❌ 未选择文件夹，程序终止")
        return

    txt_files = glob.glob(os.path.join(folder, "*.txt"))
    print(f"📂 共找到 {len(txt_files)} 个 .txt 文件")

    for file_path in tqdm(txt_files, desc="处理进度", unit="文件"):
        n, energy, area = process_file(file_path)
        num += n
        total_energy += energy
        total_area += area

    print("\n📊 统计结果：")
    if num > 0:
        print(f"✅ 粒子总数: {num}")
        print(f"✅ 平均粒子能量: {total_energy / num:.2f}")
        print(f"✅ 平均粒子面积: {total_area / num:.2f}")
    else:
        print("⚠️ 未检测到合格粒子")

if __name__ == "__main__":
    main()
