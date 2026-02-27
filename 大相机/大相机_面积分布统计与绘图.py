import numpy as np
import os
import glob
import tkinter as tk
from tkinter import filedialog, simpledialog
from scipy import ndimage
from tqdm import tqdm
from numba import njit
from collections import defaultdict
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib

# ✅ 中文显示支持
matplotlib.rcParams['font.sans-serif'] = ['SimHei']  # 黑体支持中文
matplotlib.rcParams['axes.unicode_minus'] = False    # 正确显示负号

@njit
def extract_particle_areas(data, labels, num_features, area_min):
    area_list = []
    for feature in range(1, num_features + 1):
        mask = labels == feature
        area = np.sum(mask)
        if area >= area_min:
            area_list.append(area)
    return area_list

def process_file(file_path, area_min):
    try:
        data = np.loadtxt(file_path)
    except Exception as e:
        print(f"❌ 无法读取文件 {file_path}: {e}")
        return []

    if data.ndim != 2:
        print(f"⚠️ 文件格式错误，非二维数组：{file_path}")
        return []

    labels, num_features = ndimage.label(data > 0)
    return extract_particle_areas(data, labels, num_features, area_min)

def select_folder(title="选择包含 .txt 粒子图像的文件夹"):
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title=title)

def ask_min_area(default_value=1):
    root = tk.Tk()
    root.withdraw()
    value = simpledialog.askinteger("最小粒子面积", "请输入统计起始面积（最小像素数）", initialvalue=default_value, minvalue=1)
    return value if value else default_value

def plot_area_histogram(area_count_dict, output_path):
    areas = sorted(area_count_dict.keys())
    counts = [area_count_dict[a] for a in areas]

    plt.figure(figsize=(10, 6))
    plt.bar(areas, counts, width=1.0, color='skyblue')
    plt.xlabel("点亮像素数")
    plt.ylabel("粒子个数")
    plt.title("粒子面积分布图")
    plt.grid(True, axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    print(f"✅ 柱状图已保存至：{output_path}")
    plt.show()

def main():
    folder = select_folder()
    if not folder:
        print("❌ 未选择文件夹，程序终止")
        return

    area_min = ask_min_area()
    print(f"📊 开始统计：面积 ≥ {area_min} 的粒子")

    txt_files = glob.glob(os.path.join(folder, "*.txt"))
    if not txt_files:
        print("⚠️ 没有找到 .txt 文件")
        return

    all_areas = []
    for file_path in tqdm(txt_files, desc="处理进度", unit="文件"):
        areas = process_file(file_path, area_min)
        all_areas.extend(areas)

    if not all_areas:
        print("⚠️ 没有粒子满足条件")
        return

    area_count = defaultdict(int)
    for area in all_areas:
        area_count[area] += 1

    max_area = max(area_count.keys())
    min_area = area_min
    areas = list(range(min_area, max_area + 1))
    counts = [area_count.get(a, 0) for a in areas]

    df = pd.DataFrame({'点亮像素数': areas, '粒子个数': counts})

    # 选择保存位置
    output_dir = select_folder("选择输出保存文件夹")
    if not output_dir:
        print("❌ 未选择输出文件夹，程序终止")
        return

    # 保存 CSV
    csv_path = os.path.join(output_dir, "粒子面积统计.csv")
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"✅ 数据已保存至：{csv_path}")

    # 绘图保存
    plot_path = os.path.join(output_dir, "粒子面积柱状图.png")
    plot_area_histogram(area_count, plot_path)

if __name__ == "__main__":
    main()
