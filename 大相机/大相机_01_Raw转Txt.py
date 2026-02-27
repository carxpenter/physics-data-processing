import os
import tkinter as tk
from tkinter import filedialog
import numpy as np

def convert_raw_to_txt(file_path, output_txt_path, width=2048, height=2048):
    try:
        # 使用更快的文件读取方法
        file_size = os.path.getsize(file_path)
        expected_size = width * height
        if file_size != expected_size:
            print(f"文件 {file_path} 的大小与期望的尺寸不匹配：{file_size} vs {expected_size}")
            return

        # 直接内存映射读取，提高IO性能
        with open(file_path, 'rb') as file:
            img_array = np.frombuffer(file.read(), dtype=np.uint8).reshape((height, width))

        # 使用更高效的写法，减少 Python 循环
        np.savetxt(output_txt_path, img_array, fmt='%d', delimiter=' ')

        print(f"转换完成，输出文件保存在：{output_txt_path}")

    except Exception as e:
        print(f"处理文件 {file_path} 时出错：{e}")


def choose_folder(entry_widget):
    folder_path = filedialog.askdirectory()
    if folder_path:
        entry_widget.delete(0, tk.END)
        entry_widget.insert(0, folder_path)


def convert_folder(input_folder, output_folder):
    if not (os.path.isdir(input_folder) and os.path.isdir(output_folder)):
        print("输入或输出路径无效。")
        return

    for file_name in os.listdir(input_folder):
        if file_name.lower().endswith('.raw'):
            file_path = os.path.join(input_folder, file_name)
            output_txt_path = os.path.join(output_folder, file_name.replace('.raw', '.txt'))
            convert_raw_to_txt(file_path, output_txt_path)


def main():
    root = tk.Tk()
    root.title("文件夹转换工具（优化版）")

    tk.Label(root, text="输入文件夹:").grid(row=0, column=0)
    input_entry = tk.Entry(root, width=50)
    input_entry.grid(row=0, column=1)
    tk.Button(root, text="选择文件夹", command=lambda: choose_folder(input_entry)).grid(row=0, column=2)

    tk.Label(root, text="输出文件夹:").grid(row=1, column=0)
    output_entry = tk.Entry(root, width=50)
    output_entry.grid(row=1, column=1)
    tk.Button(root, text="选择文件夹", command=lambda: choose_folder(output_entry)).grid(row=1, column=2)

    tk.Button(root, text="开始转换", command=lambda: convert_folder(input_entry.get(), output_entry.get())).grid(row=2, columnspan=3)

    root.mainloop()


if __name__ == "__main__":
    main()
