
# -*- coding: utf-8 -*-

import os
import glob
import csv
import matplotlib.pyplot as plt

# Path to src directory
SRC_DIR = os.path.dirname(os.path.abspath(__file__))

# Find all execution_data.csv files in subfolders
csv_files = glob.glob(os.path.join(SRC_DIR, '*', 'execution_data.csv'))

if not csv_files:
    print('No execution_data.csv files found!')
    exit(1)

# Đọc dữ liệu từ tất cả các file
data = []
for file in csv_files:
    with open(file, 'r') as f:
        reader = csv.DictReader(f, delimiter=';')
        folder = os.path.basename(os.path.dirname(file))
        for row in reader:
            row['source_folder'] = folder
            data.append(row)

# Phân loại thuật toán
def get_algo(row):
    for algo in ['nsga2', 'weightedga', 'moead', 'pso']:
        if algo in row.get('algorithm', '').lower():
            return algo.upper()
        if algo in row.get('source_folder', '').lower():
            return algo.upper()
    return 'UNKNOWN'

# Chuẩn bị dữ liệu cho từng thuật toán
algos = set(get_algo(row) for row in data)
metrics = ['total', 'makespan', 'resources']

for metric in metrics:
    plt.figure(figsize=(8,5))
    for algo in algos:
        y = [float(row[metric]) for row in data if get_algo(row) == algo and metric in row and row[metric] != '']
        if y:
            plt.plot(y, label=algo)
    plt.title('Comparison of {} between algorithms'.format(metric))
    plt.xlabel('Run')
    plt.ylabel(metric)
    plt.legend()
    plt.tight_layout()
    plt.show()
