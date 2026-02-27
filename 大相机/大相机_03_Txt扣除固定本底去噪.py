import os
import numpy as np
import tkinter as tk
from tkinter import filedialog
from tqdm import tqdm  # 安装方式：pip install tqdm

def subtract_background(input_folder, offset_file_path, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # 获取输入文件夹中所有 .txt 文件
    txt_files = sorted([f for f in os.listdir(input_folder) if f.endswith('.txt')])

    # 读取本底数据
    background_data = np.loadtxt(offset_file_path)

    # 遍历所有文件，显示进度条
    for file_name in tqdm(txt_files, desc="正在处理", unit="文件"):
        input_file_path = os.path.join(input_folder, file_name)
        output_file_path = os.path.join(output_folder, file_name)

        try:
            data = np.loadtxt(input_file_path)
        except Exception as e:
            print(f"⚠️ 文件 {file_name} 读取失败：{e}")
            continue

        if data.shape != background_data.shape:
            print(f"⚠️ 文件 {file_name} 尺寸与本底不一致，跳过。")
            continue

        # 执行本底扣除
        subtracted_data = data - background_data

        # 小于等于5的值归零
        subtracted_data[subtracted_data <= 5] = 0

        # 保存结果
        np.savetxt(output_file_path, subtracted_data, fmt='%d')

    print("✅ 所有文件处理完成。")

def select_folder(title):
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title=title)

def select_file(title):
    root = tk.Tk()
    root.withdraw()
    return filedialog.askopenfilename(title=title, filetypes=[("Text files", "*.txt")])

def main():
    print("📁 请选择原始数据文件夹")
    input_folder = select_folder("选择原始数据文件夹")

    print("📄 请选择本底文件（output_offset_data.txt）")
    offset_file_path = select_file("选择本底数据文件")

    print("📁 请选择处理后数据的保存位置")
    output_folder = select_folder("选择输出文件夹")

    if not input_folder or not offset_file_path or not output_folder:
        print("❌ 所有路径都必须选择，程序终止。")
        return

    subtract_background(input_folder, offset_file_path, output_folder)

if __name__ == "__main__":
    main()
