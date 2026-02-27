import numpy as np
import glob
import os
import tkinter as tk
from tkinter import filedialog
from scipy import ndimage
from numba import njit

# 统计数据
num = 0  # 粒子数量
total_energy = 0  # 总能量
total_area = 0  # 总面积


# 使用 numba 加速的统计函数
@njit
def fast_compute_stats(data, labels, num_features):
    """
    对所有连通域（粒子）进行面积与能量统计（不裁剪，不居中）
    """
    n = 0
    energy_sum = 0.0
    area_sum = 0

    for feature in range(1, num_features + 1):
        mask = labels == feature
        area = np.sum(mask)

        if area == 0:
            continue

        energy = np.sum(data * mask)

        if energy > 0:
            n += 1
            energy_sum += energy
            area_sum += area

    return n, energy_sum, area_sum


def process_file(file_path):
    """
    处理单个实验数据文件（不裁剪粒子图像）
    """
    global num, total_energy, total_area

    try:
        data = np.loadtxt(file_path)  # 读取数据
    except Exception as e:
        print(f"文件 {file_path} 读取失败: {e}")
        return

    if data.shape != (256, 256):  # 保持原程序检查逻辑
        print(f"文件 {file_path} 数据尺寸错误: {data.shape}")
        return

    # 连通域标记
    labels, num_features = ndimage.label(data > 0)

    # 调用 numba 加速统计
    n, energy, area = fast_compute_stats(data, labels, num_features)

    # 更新全局统计
    num += n
    total_energy += energy
    total_area += area

    # 输出每个文件的统计信息
    print(f"文件 {file_path}: 识别到 {n} 个粒子")


def select_folder():
    """
    弹出 GUI 选择文件夹
    """
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title="选择包含 *ToT.txt 文件的文件夹")


def main():
    global num, total_energy, total_area

    folder = select_folder()
    if not folder:
        print("未选择文件夹，程序终止")
        return

    file_list = glob.glob(os.path.join(folder, "*ToT.txt"))
    print(f"找到 {len(file_list)} 个 ToT 文件")

    for file_path in file_list:
        process_file(file_path)

    print("\n📊 统计结果：")
    if num > 0:
        print(f"alpha 粒子数量: {num}")
        print(f"平均粒子能量: {total_energy / num:.2f}")
        print(f"平均粒子面积: {total_area / num:.2f}")
    else:
        print("未检测到粒子")


if __name__ == "__main__":
    main()
