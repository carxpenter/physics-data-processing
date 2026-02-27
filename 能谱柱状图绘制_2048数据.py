import numpy as np
import matplotlib.pyplot as plt
import glob
from scipy import ndimage
from scipy.interpolate import make_interp_spline

numb = 0

def center_particle_in_box(particle, original_data, box_size=64):
    # 找到粒子的边界
    rows = np.any(particle, axis=1)
    cols = np.any(particle, axis=0)
    ymin, ymax = np.where(rows)[0][[0, -1]]
    xmin, xmax = np.where(cols)[0][[0, -1]]

    # 裁剪粒子
    cropped = original_data[ymin:ymax+1, xmin:xmax+1]

    # 计算新图像的中心
    centered_image = np.zeros((box_size, box_size), dtype=original_data.dtype)
    y_center = (box_size - (ymax - ymin + 1)) // 2
    x_center = (box_size - (xmax - xmin + 1)) // 2

    # 将粒子置于中心
    centered_image[y_center:y_center+ymax-ymin+1, x_center:x_center+xmax-xmin+1] = cropped
    return centered_image

def process_file(file_path, energy_list, area_list):
    global numb  # 声明numb为全局变量
    # 读取数据
    data = np.loadtxt(file_path)

    # 检查数据尺寸
    if data.shape != (2048, 2048):
        raise ValueError("数据尺寸不正确")

    # 设置阈值
    threshold = 0

    # 找到所有像素值大于阈值的区域
    high_energy_pixels = data > threshold

    # 计算连通区域
    labeled, num_features = ndimage.label(high_energy_pixels)

    # 处理每个区域
    particle_count = 0
    for feature in range(1, num_features + 1):
        
        # 提取单个粒子轨迹
        single_particle = labeled == feature

        # 检查该区域的总能量是否大于10（随意设定的阈值）
        if np.sum(data[single_particle]) > 10 and np.sum(single_particle) > 10: # 连通区域大于**个像素点
            particle_count += 1
            # 将粒子轨迹居中，使用原始数据中的灰度值

            centered_particle = center_particle_in_box(single_particle, data)

            if centered_particle is not None:
                # 计算粒子连通区域面积
                area = np.sum(single_particle)
                numb += 1
                energy = np.sum(data[single_particle])
                
                # 获取粒子中心点在原始数据中的位置
                rows = np.any(single_particle, axis=1)
                cols = np.any(single_particle, axis=0)
                ymin, ymax = np.where(rows)[0][[0, -1]]
                xmin, xmax = np.where(cols)[0][[0, -1]]
                center_x = (xmin + xmax) // 2
                center_y = (ymin + ymax) // 2

                # 将值记录到列表中
                energy_list.append(energy)
                area_list.append(area)

                print (f'文件{file_path}粒子编号"{numb:}中心点是:{center_x,center_y} 能量是{energy} 像素点数量{area}')
        
    return particle_count

# 记录能量和像素点数量的列表
energy_list = []
area_list = []

total_particle_count = 0

# 处理文件s
for file_path in glob.glob(r'E:\物理项目\实验数据\20241201实验\5s本底处理后\*.txt'):
    total_particle_count += process_file(file_path, energy_list, area_list)
    

print (f'alpha粒子的总数量为:{total_particle_count}')

# 统计每个能量范围内的粒子数量
particle_counts, energy_bins = np.histogram(energy_list, bins=np.arange(0, max(energy_list) + 100, 100))

# 计算能量范围的中心点
energy_centers = (energy_bins[:-1] + energy_bins[1:]) / 2

# 使用样条插值平滑曲线
spline = make_interp_spline(energy_centers, particle_counts)
energy_centers_smooth = np.linspace(energy_centers.min(), energy_centers.max(), 100)
particle_counts_smooth = spline(energy_centers_smooth)

# 绘制平滑曲线图
plt.figure(figsize=(10, 6))

# 绘制柱状图
plt.bar(energy_centers, particle_counts, width=100, align='center', label='Data')

# 绘制拟合曲线
plt.plot(energy_centers_smooth, particle_counts_smooth, marker='', linestyle='-', color='red', label='Smoothed Fit')

plt.xlabel('Energy')
plt.ylabel('Particle Count')
plt.title('Particle Count vs. Energy')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
