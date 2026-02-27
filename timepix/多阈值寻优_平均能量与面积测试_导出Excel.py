import numpy as np
import glob
import os
from scipy import ndimage
import pandas as pd
import tkinter as tk
from tkinter import filedialog


def process_file_with_threshold(file_path, data, area_threshold):
    labeled, num_features = ndimage.label(data > 0)
    num, total_energy, total_area = 0, 0, 0

    for feature in range(1, num_features + 1):
        single_particle = labeled == feature
        area = np.sum(single_particle)
        if area > area_threshold:
            energy = np.sum(data[single_particle])
            if energy > 0:
                total_energy += energy
                total_area += area
                num += 1

    return {
        "alpha粒子的数量": num,
        "粒子能量的平均值": total_energy / num if num > 0 else 0,
        "粒子占像素点平均值": total_area / num if num > 0 else 0
    }


def main():
    root = tk.Tk()
    root.withdraw()
    folder = filedialog.askdirectory(title="选择要进行阈值测试的数据文件夹")
    if not folder: return

    output_dir = filedialog.askdirectory(title="选择保存结果的文件夹")
    if not output_dir: return

    file_paths = glob.glob(os.path.join(folder, "*ToT.txt"))
    thresholds = list(range(0, 71, 10))
    results = []

    print(f"开始处理，共 {len(file_paths)} 个文件...")

    for file_path in file_paths:
        try:
            data = np.loadtxt(file_path)
            if data.ndim != 2: continue

            # ✅ 修复：为每一个文件的不同阈值记录文件名
            file_name = os.path.basename(file_path)
            for threshold in thresholds:
                stat = process_file_with_threshold(file_path, data, threshold)
                stat["文件夹"] = os.path.basename(folder)
                stat["文件名"] = file_name
                stat["面积阈值"] = threshold
                results.append(stat)
        except Exception as e:
            print(f"读取失败: {file_path}")

    # 调整列顺序，让表格更好看
    df = pd.DataFrame(results)
    if not df.empty:
        df = df[["文件夹", "文件名", "面积阈值", "alpha粒子的数量", "粒子能量的平均值", "粒子占像素点平均值"]]
        output_excel_path = os.path.join(output_dir, "不同阈值下的粒子参数对比.xlsx")
        df.to_excel(output_excel_path, index=False)
        print(f"✅ 数据已保存至: {output_excel_path}")
    else:
        print("⚠️ 未提取到任何有效数据。")


if __name__ == "__main__":
    main()