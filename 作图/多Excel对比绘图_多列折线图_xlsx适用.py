import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import os
import matplotlib

# ✅ 添加了中文支持，统一体验
matplotlib.rcParams['font.sans-serif'] = ['SimHei']
matplotlib.rcParams['axes.unicode_minus'] = False


def select_excel_file():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askopenfilename(
        title="选择 Excel 数据文件",
        filetypes=[("Excel files", "*.xlsx *.xls")]
    )


def select_output_folder():
    root = tk.Tk()
    root.withdraw()
    return filedialog.askdirectory(title="选择输出图片文件夹")


def ask_x_range():
    root = tk.Tk()
    root.withdraw()
    value = simpledialog.askstring(
        "横轴范围限制",
        "是否限制横轴范围？格式: 起始,结束（如 1,100）\n留空则显示全部"
    )
    if not value:
        return None
    try:
        start, end = map(float, value.split(","))
        return (start, end)
    except:
        print("⚠️ 横坐标范围格式不正确，将使用默认范围")
        return None


def safe_read_excel(path):
    try:
        return pd.read_excel(path)
    except Exception as e:
        print(f"❌ 读取 Excel 文件失败: {e}")
        return None


def plot_excel_chart(excel_path, output_folder, log_scale=False, x_range=None):
    df = safe_read_excel(excel_path)
    if df is None:
        return

    if df.shape[1] < 2:
        print("❌ Excel 文件必须至少包含两列数据（一列X轴，至少一列Y轴）。")
        return

    x = df.iloc[:, 0]

    # ✅ 改进：提前截取数据，防止 X 轴限制后图片依旧被拉得很长
    if x_range:
        mask = (x >= x_range[0]) & (x <= x_range[1])
        df = df[mask]
        x = df.iloc[:, 0]

    y_columns = df.columns[1:]

    # 基于过滤后的数据计算宽度
    fig_width = max(10, min(30, len(x) * 0.05))
    plt.figure(figsize=(fig_width, 6))

    for col in y_columns:
        plt.plot(x, df[col], label=col, linewidth=1.5, marker='o', markersize=3)  # 加了小圆点标记，折线图更清晰

    plt.xlabel(df.columns[0])
    plt.ylabel("粒子个数 (对数坐标)" if log_scale else "粒子个数")
    plt.title("多组实验粒子分布对比折线图")

    if log_scale:
        plt.yscale("log")

    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.tight_layout()

    output_path = os.path.join(output_folder, "Excel多组折线对比图.png")
    plt.savefig(output_path, dpi=300)
    plt.show()
    print(f"✅ 图像已保存至：{output_path}")


def main():
    excel_file = select_excel_file()
    if not excel_file:
        print("❌ 未选择 Excel 文件，程序终止。")
        return

    output_folder = select_output_folder()
    if not output_folder:
        print("❌ 未选择输出文件夹，程序终止。")
        return

    # ✅ 改进：使用原生消息框
    root = tk.Tk()
    root.withdraw()
    log_flag = messagebox.askyesno("对数坐标", "是否启用 Y 轴对数坐标？")

    x_range = ask_x_range()
    plot_excel_chart(excel_file, output_folder, log_scale=log_flag, x_range=x_range)


if __name__ == "__main__":
    main()