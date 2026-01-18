#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import SYSTEMMODEL as systemmodel
from datetime import datetime
import subprocess
import os
import pickle
import time
import sys

# --- CONFIGURATION ---
numAppsArray = [5, 10, 15]
networkTopologyArray = ['nxgenerated.100']
gatypeArray = ['nsga2', 'weightedga', 'moead', 'pso']

# Create Execution ID
executionId = datetime.now().strftime('%Y%m%d%H%M%S')
base_path = "./" + executionId

# =============================================================================
# 1. EXECUTION PHASE
# =============================================================================
print("=" * 80)
print("STARTING SIMULATION (ID: %s)" % executionId)
print("=" * 80)

for networkTopology in networkTopologyArray:
    for numApps in numAppsArray:
        networkTopologyStr = networkTopology.split('/')[-1].replace('.graphml', '')

        for gatype in gatypeArray:
            print("\n[Running] Apps=%d | Topo=%s | Algorithm=%s" % (numApps, networkTopologyStr, gatype))

            # Gọi process con
            subprocess.call([sys.executable, 'CLcallMainGA.py', str(numApps), networkTopology, gatype, executionId])

            # Đợi 1 chút để file kịp ghi (tránh lỗi file system trên một số máy)
            time.sleep(0.5)

# =============================================================================
# 2. TABLE REPORT PHASE
# =============================================================================
print("\n" + "=" * 105)
print("PERFORMANCE COMPARISON TABLE".center(105))
print("=" * 105)

# Header
print("{:<15} | {:<20} | {:<20} | {:<20} | {:<15}".format(
    "ALGORITHM", "TOTAL FITNESS (*)", "MAKESPAN (Time)", "SPREAD (Var)", "RESOURCES"
))
print("-" * 105)

csv_file = base_path + '/execution_data.csv'
if os.path.exists(csv_file):
    try:
        with open(csv_file, 'r') as f:
            lines = f.readlines()

        # Đọc từng dòng trong CSV và in ra
        for line in lines[1:]:  # Bỏ qua dòng tiêu đề
            line = line.strip()
            if not line: continue

            parts = line.split(';')
            if len(parts) < 10: continue

            algo = parts[1]
            # Sửa lỗi: Đôi khi file ghi bị lỗi dòng trống hoặc format sai, cần try-except nhẹ ở đây
            try:
                total = float(parts[3])
                spread = float(parts[7])
                makespan = float(parts[8])
                resources = float(parts[9])

                algo_name = algo.upper()
                prefix = ">> " if "pso" in algo.lower() else "   "

                print("{}{:<12} | {:<20.6f} | {:<20.4f} | {:<20.4f} | {:<15.4f}".format(
                    prefix, algo_name, total, makespan, spread, resources
                ))
            except ValueError:
                continue  # Bỏ qua dòng lỗi nếu có

    except Exception as e:
        print("Error reading CSV: " + str(e))
else:
    print("Error: CSV file not found at " + csv_file)

print("-" * 105)
print("(*) Lower Total Fitness is BETTER.")
print("=" * 105)

# =============================================================================
# 3. CHART PLOTTING PHASE
# =============================================================================
print("\nGenerating Charts...")

try:
    import matplotlib.pyplot as plt

    for networkTopology in networkTopologyArray:
        for numApps in numAppsArray:

            plt.figure(figsize=(10, 6))
            title_str = "Evolution of Fitness - Topo: %s, Apps: %d" % (networkTopology, numApps)
            plt.title(title_str)
            plt.xlabel("Generation")
            plt.ylabel("Total Fitness (Lower is Better)")
            plt.grid(True, linestyle='--', alpha=0.7)

            has_plot_data = False

            for gatype in gatypeArray:
                pkl_name = "%s.%s.%s.selectedEvolution.pkl" % (networkTopology, gatype, numApps)
                pkl_path = base_path + '/' + pkl_name

                if os.path.exists(pkl_path):
                    try:
                        with open(pkl_path, 'rb') as pkl_f:
                            data = pickle.load(pkl_f)

                        fitness_history = [gen['fitness']['total'] for gen in data]
                        generations = range(len(fitness_history))

                        if 'pso' in gatype.lower():
                            plt.plot(generations, fitness_history, label=gatype.upper(),
                                     linewidth=3, marker='o', markersize=5, color='red')
                        else:
                            plt.plot(generations, fitness_history, label=gatype.upper(),
                                     linewidth=1.5, alpha=0.8)

                        has_plot_data = True
                    except:
                        pass

            if has_plot_data:
                plt.legend()
                chart_file = "%s/Chart_%s_%d.png" % (base_path, networkTopology, numApps)
                plt.savefig(chart_file)
                print(">> Chart saved to: " + chart_file)
                plt.show()

except ImportError:
    print("[Error] Matplotlib not found.")
except Exception as e:
    print("[Error] Plotting failed: " + str(e))