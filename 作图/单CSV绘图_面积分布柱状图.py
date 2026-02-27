import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import os
import matplotlib

# ✅ 中文显示支持
matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False


def select_csv_file():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askopenfilename(title="选择粒子面积统计 CSV 文件", filetypes=[("CSV files", "*.csv")])


def select_output_folder():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title="选择输出图片文件夹")


def ask_x_range():
    root = tk.Tk()
    root.withdraw()
    value = simpledialog.askstring("横轴范围限制", "是否限制横轴范围？格式: 起始,结束（如 1,100）\n留空则显示全部")
    if not value:
        return None
    try:
        start, end = map(int, value.split(","))
        return (start, end)
    except:
        print("⚠️ 横坐标范围格式不正确，将使用默认范围")
        return None


def safe_read_csv(path):
    try:
        return pd.read_csv(path, encoding='utf-8-sig')
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding='gbk')


def plot_csv_bar_chart(csv_path, output_folder, log_scale=True, x_range=None):
    df = safe_read_csv(csv_path)

    if '点亮像素数' not in df.columns or '粒子个数' not in df.columns:
        print("❌ CSV 文件中缺少“点亮像素数”或“粒子个数”列")
        return

    x = df['点亮像素数']
    y = df['粒子个数']

    if x_range:
        mask = (x >= x_range[0]) & (x <= x_range[1])
        x = x[mask]
        y = y[mask]

    n_bins = len(x)
    if n_bins == 0:
        print("❌ 在选定的范围内没有数据")
        return

    if n_bins > 300:
        print(f"⚠️ 当前柱子数量为 {n_bins}，图像可能过于拥挤")

    fig_width = max(10, min(30, n_bins * 0.05))

    plt.figure(figsize=(fig_width, 6))

    # ✅ 改进：修复对数坐标下 0 值的显示问题
    if log_scale:
        plt.bar(x, y, color='skyblue', width=1.0, bottom=0.1)  # 添加底边防止 log(0) 崩溃
        plt.yscale('log')
        plt.ylabel("粒子个数 (对数坐标)")
    else:
        plt.bar(x, y, color='skyblue', width=1.0)
        plt.ylabel("粒子个数")

    plt.xlabel("点亮像素数")
    plt.title("粒子面积分布柱状图")

    plt.grid(True, axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    output_path = os.path.join(output_folder, "CSV_粒子面积柱状图.png")
    plt.savefig(output_path, dpi=300)
    plt.show()
    print(f"✅ 图像已保存至：{output_path}")


def main():
    csv_file = select_csv_file()
    if not csv_file:
        print("❌ 未选择 CSV 文件，程序终止")
        return

    output_folder = select_output_folder()
    if not output_folder:
        print("❌ 未选择输出文件夹，程序终止")
        return

    # ✅ 改进：使用图形化按钮选择是/否
    root = tk.Tk()
    root.withdraw()
    log_flag = messagebox.askyesno("对数坐标", "是否启用 Y 轴对数坐标？\n(如果粒子数量差异极大建议选'是')")

    x_range = ask_x_range()
    plot_csv_bar_chart(csv_file, output_folder, log_scale=log_flag, x_range=x_range)


if __name__ == "__main__":
    main()