import numpy as np
import glob
import os
from scipy import ndimage
import pandas as pd

# 统计数据
num = 0
total_energy = 0
total_area = 0
area_list = []

def center_particle_in_box(particle, original_data, box_size=64):
    rows = np.any(particle, axis=1)
    cols = np.any(particle, axis=0)

    if not np.any(rows) or not np.any(cols):
        return np.zeros((box_size, box_size), dtype=original_data.dtype)

    ymin, ymax = np.where(rows)[0][[0, -1]]
    xmin, xmax = np.where(cols)[0][[0, -1]]
    cropped = original_data[ymin:ymax+1, xmin:xmax+1]
    h, w = cropped.shape

    scale_factor = min(box_size / h, box_size / w) if max(h, w) > box_size else 1.0
    if scale_factor < 1.0:
        cropped = ndimage.zoom(cropped, scale_factor, order=1)
        h, w = cropped.shape

    y_center = (box_size - h) // 2
    x_center = (box_size - w) // 2

    centered_image = np.zeros((box_size, box_size), dtype=original_data.dtype)
    centered_image[y_center:y_center+h, x_center:x_center+w] = cropped
    return centered_image

def process_file(file_path):
    global num, total_energy, total_area, area_list

    try:
        data = np.loadtxt(file_path)
    except Exception as e:
        print(f"文件 {file_path} 读取失败: {e}")
        return

    if data.shape != (256, 256):
        print(f"文件 {file_path} 数据尺寸错误: {data.shape}")
        return

    labeled, num_features = ndimage.label(data > 0)

    for feature in range(1, num_features + 1):
        mask = labeled == feature
        area = np.sum(mask)
        energy = np.sum(data[mask])

        if area > 3 and energy > 0 and area <= 200:
            center_particle_in_box(mask, data)  # 可选保留居中操作
            num += 1
            total_energy += energy
            total_area += area
            area_list.append(area)

            print(f"文件 {file_path}, 粒子编号 {num}, 能量 {energy}, 像素点 {area}, 平均能量 {energy / area:.2f}")

# 设置实验数据文件夹
folders = [
    r'E:\物理项目\实验数据\20241031实验（真空30°和真空垂直）\20241031-真空-tpx-烟雾报警器-垂直-0.03',
    r'E:\物理项目\实验数据\20241031实验（真空30°和真空垂直）\20241031-真空-tpx-烟雾报警器-垂直-0.01',

]

# 处理所有文件
for folder in folders:
    for file_path in glob.glob(os.path.join(folder, "*ToT.txt")):
        process_file(file_path)

# 构建面积-数量统计
area_counts = {i: 0 for i in range(1, 201)}  # 1~200
for area in area_list:
    if 1 <= area <= 200:
        area_counts[area] += 1

df = pd.DataFrame({
    "面积": list(area_counts.keys()),
    "粒子数量": list(area_counts.values())
})

# 设置保存路径
save_folder = r"C:\Users\carpenter\Desktop\粒子-个数"
os.makedirs(save_folder, exist_ok=True)
output_path = os.path.join(save_folder, "area_particle_count.xlsx")
df.to_excel(output_path, index=False)

# 输出统计信息
print(f"\n共检测到 {num} 个 alpha 粒子")
if num > 0:
    print(f"平均粒子能量: {total_energy / num:.2f}")
    print(f"平均粒子面积: {total_area / num:.2f}")
print(f"结果已保存至: {output_path}")
