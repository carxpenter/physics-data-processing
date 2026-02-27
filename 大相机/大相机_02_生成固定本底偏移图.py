import os
import numpy as np
from PIL import Image
import sys

file_log = open('./offset.log', mode = 'w',encoding='utf-8')
sys.stdout = file_log

#创建三维数组
array_tri = np.ones((2048,2048,11))
array_offset = np.ones((2048, 2048))

def generate_array(input_txt, cnt):
    # 从txt文件中读取数据
    data = np.loadtxt(input_txt)

    # 检查数据尺寸
    if data.shape != (2048, 2048):
        raise ValueError("数据尺寸不正确"+str(data.shape))
        return
    #print(data)
    #dataset = data.reshape(4, 5)
    #print(dataset)

    for m in range(2048):
        for n in range(2048):
            array_tri[m, n, cnt] = data[m, n]
            if(cnt == 10): array_offset[m, n] = int(np.median(array_tri[m,n]))

def generate_offset_files(input_dir, output_dir):
    # 确保输出目录存在
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 从输入目录中找10个 .txt 文件，生成三维数组
    i = 0
    for filename in os.listdir(input_dir):
        i = i + 1
        if i > 11: break
        if filename.endswith('.txt'):
            input_txt = os.path.join(input_dir, filename)
            generate_array(input_txt, (i - 1))

    #txt_file = open('./output_offset_data.txt', mode = 'w',encoding='utf-8')
    output_txt = os.path.join(output_dir, 'output_offset_data.txt')
    txt_file = open(output_txt, mode = 'w',encoding='utf-8')
    #with open('.\output_offset_data.txt', 'w') as txt_file:
    for row in array_offset:
        row_str = ' '.join(map(str, row))
        txt_file.write(row_str + '\n')
    txt_file.close()

# 输入和输出目录
input_directory = r'F:\1.实验数据及结果\2.第二次上海医院实验数据处理\1.物理实验-本底\1.原始raw文件转txt'
output_directory = r'F:\1.实验数据及结果\2.第二次上海医院实验数据处理\1.物理实验-本底\2.txt文件生成本底'

# 批量处理 .tif 文件
generate_offset_files(input_directory, output_directory)


file_log.close()

