import numpy as np
import matplotlib.pyplot as plt
import glob
from scipy import ndimage
import os
from tqdm import tqdm
import tkinter as tk
from tkinter import filedialog
import csv

numb = 0

def center_particle_in_box(particle, original_data, box_size=64):
    rows = np.any(particle, axis=1)
    cols = np.any(particle, axis=0)
    if not np.any(rows) or not np.any(cols):
        return None
    ymin, ymax = np.where(rows)[0][[0, -1]]
    xmin, xmax = np.where(cols)[0][[0, -1]]
    cropped = original_data[ymin:ymax + 1, xmin:xmax + 1]
    centered_image = np.zeros((box_size, box_size), dtype=original_data.dtype)
    y_center = (box_size - cropped.shape[0]) // 2
    x_center = (box_size - cropped.shape[1]) // 2
    centered_image[y_center:y_center + cropped.shape[0], x_center:x_center + cropped.shape[1]] = cropped
    return centered_image

def process_file(file_path, energy_list, area_list):
    global numb
    data = np.loadtxt(file_path)
    threshold = 5
    high_energy_pixels = data > threshold
    labeled, num_features = ndimage.label(high_energy_pixels)

    particle_count = 0
    for feature in range(1, num_features + 1):
        single_particle = labeled == feature
        area = np.sum(single_particle)
        if np.sum(data[single_particle]) > 0 and 0 < area < 150:
            particle_count += 1
            centered_particle = center_particle_in_box(single_particle, data)
            if centered_particle is not None:
                numb += 1
                energy = np.sum(data[single_particle])
                energy_list.append(energy)
                area_list.append(area)
    return particle_count

def save_histogram_data(file_name, energy_centers, particle_counts):
    with open(file_name, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Energy Center', 'Particle Count'])
        for center, count in zip(energy_centers, particle_counts):
            writer.writerow([center, count])

def select_folders():
    root = tk.Tk()
    root.withdraw()
    folders = []
    while True:
        folder = filedialog.askdirectory(title="选择包含 .txt 文件的文件夹")
        if folder:
            folders.append(folder)
        else:
            break
        more = tk.messagebox.askyesno("继续选择", "是否继续选择文件夹？")
        if not more:
            break
    return folders

def main():
    global numb
    energy_list, area_list = [], []
    total_particle_count = 0

    folders = select_folders()
    if not folders:
        print("❌ 未选择文件夹")
        return

    file_paths = []
    for folder in folders:
        file_paths.extend(glob.glob(os.path.join(folder, '*.txt')))
    file_paths = sorted(file_paths)

    for file_path in tqdm(file_paths, desc="处理进度", unit="文件"):
        total_particle_count += process_file(file_path, energy_list, area_list)

    print(f'粒子总数量: {total_particle_count}')

    if energy_list:
        particle_counts, energy_bins = np.histogram(energy_list, bins=np.arange(0, max(energy_list) + 5, 5))
        energy_centers = (energy_bins[:-1] + energy_bins[1:]) / 2
        plt.bar(energy_centers, particle_counts, width=5, align='center')
        plt.xlabel('能量')
        plt.ylabel('粒子个数')
        plt.title('粒子个数 vs 能量')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

        output_dir = filedialog.askdirectory(title="选择输出文件夹")
        if output_dir:
            save_histogram_data(os.path.join(output_dir, 'histogram_data.csv'),
                                energy_centers.tolist(), particle_counts.tolist())
            print(f"✅ 数据已保存到 {output_dir}")

if __name__ == "__main__":
    main()
