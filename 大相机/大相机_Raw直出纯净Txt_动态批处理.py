import os
import numpy as np
import tkinter as tk
from tkinter import filedialog
from tqdm import tqdm


def subtract_background_from_raw(raw_folder, output_folder, width=2048, height=2048, batch_size=10):
    os.makedirs(output_folder, exist_ok=True)

    raw_files = sorted([f for f in os.listdir(raw_folder) if f.lower().endswith('.raw')])
    num_batches = len(raw_files) // batch_size

    for batch_index in tqdm(range(num_batches), desc="处理中", unit="批次"):
        start = batch_index * batch_size
        end = min(start + batch_size, len(raw_files))
        batch_files = raw_files[start:end]

        batch_data = []
        file_shapes = []

        # 读取每个 .raw 文件并转换为图像矩阵
        for file_name in batch_files:
            file_path = os.path.join(raw_folder, file_name)
            try:
                with open(file_path, 'rb') as file:
                    binary = file.read()
                if len(binary) != width * height:
                    print(f"⚠️ {file_name} 尺寸不匹配，跳过。")
                    continue
                img = np.frombuffer(binary, dtype=np.uint8).reshape((height, width))
                batch_data.append(img)
                file_shapes.append(file_name)
            except Exception as e:
                print(f"❌ 无法处理 {file_name}: {e}")

        if not batch_data:
            continue  # 当前批次无可用文件

        batch_median = np.median(batch_data, axis=0)

        for file_name, data in zip(file_shapes, batch_data):
            subtracted = data - batch_median
            subtracted[subtracted <= 5] = 0
            output_name = os.path.splitext(file_name)[0] + '.txt'
            output_path = os.path.join(output_folder, output_name)
            np.savetxt(output_path, subtracted.astype(int), fmt='%d')

    print("✅ 全部处理完成！")


def select_folder(prompt):
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title=prompt)


def main():
    print("📂 请选择包含 .raw 文件的文件夹：")
    raw_folder = select_folder("选择原始 RAW 文件夹")

    print("📂 请选择最终输出文件夹：")
    output_folder = select_folder("选择输出文件夹")

    if not raw_folder or not output_folder:
        print("❌ 必须选择文件夹，程序终止。")
        return

    subtract_background_from_raw(raw_folder, output_folder)


if __name__ == "__main__":
    main()
