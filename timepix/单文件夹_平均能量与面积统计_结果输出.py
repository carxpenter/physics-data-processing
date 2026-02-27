import numpy as np
import glob
import os
from scipy import ndimage
import tkinter as tk
from tkinter import filedialog, messagebox


def process_folder():
    root = tk.Tk()
    root.withdraw()
    folder = filedialog.askdirectory(title="选择实验数据文件夹")

    if not folder:
        print("❌ 未选择文件夹。")
        return

    num = 0
    total_energy = 0
    total_area = 0

    file_paths = glob.glob(os.path.join(folder, "*ToT.txt"))
    if not file_paths:
        print("⚠️ 该文件夹下没有找到 *ToT.txt 文件。")
        return

    for file_path in file_paths:
        try:
            data = np.loadtxt(file_path)
            if data.ndim != 2: continue  # 兼容不同尺寸相机

            labeled, num_features = ndimage.label(data > 0)
            for feature in range(1, num_features + 1):
                mask = labeled == feature
                area = np.sum(mask)
                energy = np.sum(data[mask])

                if area > 0 and energy > 0:
                    num += 1
                    total_energy += energy
                    total_area += area
        except Exception as e:
            print(f"读取 {file_path} 出错: {e}")

    if num > 0:
        msg = (f"📂 文件夹: {os.path.basename(folder)}\n"
               f"✅ alpha 粒子总数: {num}\n"
               f"⚡ 平均粒子能量: {total_energy / num:.2f}\n"
               f"🟩 平均粒子面积: {total_area / num:.2f}")
        print(msg)
        messagebox.showinfo("统计完成", msg)
    else:
        print("未检测到有效粒子")
        messagebox.showwarning("提示", "未检测到有效粒子")


if __name__ == "__main__":
    process_folder()