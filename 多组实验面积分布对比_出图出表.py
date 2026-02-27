import numpy as np
import glob
import os
import pandas as pd
import matplotlib.pyplot as plt
from scipy import ndimage
import tkinter as tk
from tkinter import filedialog, messagebox
from collections import defaultdict
import matplotlib

# ✅ 设置字体以支持中文
matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False

def process_file(file_path, area_counter):
    try:
        data = np.loadtxt(file_path)
    except Exception as e:
        print(f"文件 {file_path} 读取失败: {e}")
        return

    if data.shape != (256, 256):
        print(f"文件 {file_path} 尺寸错误: {data.shape}")
        return

    labeled, num_features = ndimage.label(data > 0)

    for feature in range(1, num_features + 1):
        mask = labeled == feature
        area = np.sum(mask)
        energy = np.sum(data[mask])

        if area > 0 and energy > 0:
            area_counter[area] += 1

def select_directories():
    root = tk.Tk()
    root.withdraw()
    folders = []
    while True:
        folder = filedialog.askdirectory(title="选择一个数据文件夹")
        if folder:
            folders.append(folder)
        else:
            break
        more = messagebox.askyesno("继续选择？", "是否继续添加另一个文件夹？")
        if not more:
            break
    return folders

def select_output_directory():
    root = tk.Tk()
    root.withdraw()
    output_dir = filedialog.askdirectory(title="选择保存输出文件的文件夹")
    return output_dir

def plot_area_distribution(df, output_path):
    plt.figure(figsize=(10, 6))
    for col in df.columns[1:]:  # 跳过第一列“Area”
        plt.plot(df['Area'], df[col], label=col)
    plt.xlabel("面积 (像素数)")
    plt.ylabel("粒子数")
    plt.title("粒子面积分布折线图")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    print(f"折线图已保存至：{output_path}")
    plt.close()

def main():
    all_area_data = defaultdict(dict)
    all_area_values = set()

    folders = select_directories()
    if not folders:
        print("未选择文件夹，程序终止。")
        return

    output_dir = select_output_directory()
    if not output_dir:
        print("未选择输出文件夹，程序终止。")
        return

    for folder in folders:
        area_counter = defaultdict(int)
        file_paths = glob.glob(os.path.join(folder, "*ToT.txt"))
        print(f"正在处理文件夹：{folder}，共 {len(file_paths)} 个文件")

        for file_path in file_paths:
            process_file(file_path, area_counter)

        folder_name = os.path.basename(folder)
        for area, count in area_counter.items():
            all_area_data[area][folder_name] = count
            all_area_values.add(area)

    # 构建 DataFrame
    all_area_values = sorted(all_area_values)
    df = pd.DataFrame({'Area': all_area_values})

    for folder in folders:
        folder_name = os.path.basename(folder)
        df[folder_name] = [all_area_data[area].get(folder_name, 0) for area in all_area_values]

    # 保存 Excel
    excel_path = os.path.join(output_dir, '粒子面积统计.xlsx')
    df.to_excel(excel_path, index=False)
    print(f"Excel 结果已保存至：{excel_path}")

    # 画图并保存
    plot_path = os.path.join(output_dir, '粒子面积分布图.png')
    plot_area_distribution(df, plot_path)

if __name__ == "__main__":
    main()
