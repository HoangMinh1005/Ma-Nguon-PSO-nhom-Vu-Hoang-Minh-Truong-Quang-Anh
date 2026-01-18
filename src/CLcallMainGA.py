#!/usr/bin/env python2
# -*- coding: utf-8 -*-
"""
Modified version to support PSO and Append Mode
"""

import weightedGA as wga
import SYSTEMMODEL as systemmodel
import pickle
from datetime import datetime
import os
import copy
import time
import CONFIG as config
import NSGA2 as nsga2
import MOEAD as moead
import sys
import json
import numpy as np
import PSO

# Lấy tham số từ dòng lệnh
numApps = int(sys.argv[1])
networkTopology = sys.argv[2]
gatype = sys.argv[3]
executionId = sys.argv[4]

file_path = "./" + executionId

cnf = config.CONFIG()
if cnf.storeData:
    if not os.path.exists(file_path):
        os.makedirs(file_path)

    # --- SỬA ĐỔI QUAN TRỌNG: CHẾ ĐỘ APPEND ('ab') ---
    csv_file = file_path + '/execution_data.csv'
    file_exists = os.path.exists(csv_file)

    # Mở file để ghi nối tiếp
    outputCSV = open(csv_file, 'ab')

    # Chỉ ghi tiêu đề nếu file chưa tồn tại (lần chạy đầu tiên)
    if not file_exists:
        strTitle = "topology;algorithm;numapss;total;wspr;wmak;wres;spread;makespan;resources"
        outputCSV.write(strTitle + "\n")

if cnf.storeData:
    f_stdout = open(os.path.join(file_path, 'log.txt'), 'ab')
else:
    f_stdout = open('./log.txt', 'ab')

networkTopologyStr = networkTopology

cnf = config.CONFIG()
cnf.topologyGraphml = networkTopology
cnf.numberOfReplicatedApps = numApps
system = systemmodel.SYSTEMMODEL(cnf)
system.FGCSmodel3(cnf.modelSeed)

# =============================================================================
# KHỞI TẠO CÁC THUẬT TOÁN
# =============================================================================

if gatype == 'weightedga':
    g = wga.weightedGA(system, cnf.populationSeed, cnf.evolutionSeed, cnf)

if gatype == 'nsga2':
    g = nsga2.NSGA2(system, cnf.populationSeed, cnf.evolutionSeed, cnf)

if gatype == 'moead':
    g = moead.MOEAD(system, cnf.populationSeed, cnf.evolutionSeed, cnf)

if gatype == 'pso':
    g = PSO.PSOAlgorithm(system, cnf.populationSeed, cnf.evolutionSeed, cnf)
    g.corega = g
    g.initialize_swarm()

    # Đồng bộ dữ liệu ban đầu
    for i, particle in enumerate(g.particles):
        binary_sol = g.to_binary(particle['position'])
        g.populationPt.population[i] = binary_sol
        g.populationPt.fitness[i] = g.calculateFitnessObjectives(binary_sol)
        g.populationPt.fitness[i]['index'] = i


    # Hàm evolve wrapper cho PSO
    def pso_evolve_step():
        for i, particle in enumerate(g.particles):
            # Update Velocity & Position
            r1 = np.random.rand(*particle['position'].shape)
            r2 = np.random.rand(*particle['position'].shape)

            new_velocity = (g.w * particle['velocity']) + \
                           (g.c1 * r1 * (particle['pbest_position'] - particle['position'])) + \
                           (g.c2 * r2 * (g.gbest_position - particle['position']))
            new_velocity = np.clip(new_velocity, g.v_min, g.v_max)
            particle['velocity'] = new_velocity
            particle['position'] = particle['position'] + new_velocity

            # Evaluate
            binary_sol = g.to_binary(particle['position'])
            fit_obj = g.calculateFitnessObjectives(binary_sol)
            current_fitness = fit_obj['total']

            if current_fitness < particle['pbest_val']:
                particle['pbest_val'] = current_fitness
                particle['pbest_position'] = np.copy(particle['position'])

            if current_fitness < g.gbest_fitness_value:
                g.gbest_fitness_value = current_fitness
                g.gbest_position = np.copy(particle['position'])
                g.gbest_solution_binary = copy.deepcopy(binary_sol)

            # Sync for logging
            g.populationPt.population[i] = binary_sol
            g.populationPt.fitness[i] = fit_obj
            g.populationPt.fitness[i]['index'] = i

        # Đảm bảo kết quả best toàn cục luôn có mặt trong populationPt
        # để các bước log/ghi file phía dưới lấy đúng PSO gbest.
        if g.gbest_solution_binary is not None:
            g.populationPt.population[0] = copy.deepcopy(g.gbest_solution_binary)
            g.populationPt.fitness[0] = g.calculateFitnessObjectives(g.gbest_solution_binary)
            g.populationPt.fitness[0]['index'] = 0


    g.evolve = pso_evolve_step

# =============================================================================
# LOGIC CHẠY VÒNG LẶP
# =============================================================================

generationSolution = list()
generationPareto = list()

# Tìm best ban đầu
minV = float('inf')
minIdx = -1
for idx, v in enumerate(g.corega.populationPt.fitness):
    if v['total'] < minV:
        minIdx = idx
        minV = v['total']

if len(g.corega.populationPt.population) > 0:
    # print "Initial Best:", g.corega.populationPt.fitness[minIdx]['total']
    if cnf.storeData:
        currentSolution = {}
        currentSolution['fitness'] = g.corega.populationPt.fitness[minIdx]
        currentSolution['population'] = g.corega.populationPt.population[minIdx]
        currentSolution['executiontime'] = 0
        generationSolution.append(currentSolution)

# Chạy vòng lặp các thế hệ
for i in range(0, cnf.numberGenerations):
    t = cnf.getTime()
    g.evolve()

    f_stdout.write(time.strftime("%H:%M:%S") + '\n')
    timestep = cnf.printTime(t, "Evolving time: ")

    # Tìm best của thế hệ này
    minV = float('inf')
    minIdx = -1
    for idx, v in enumerate(g.corega.populationPt.fitness):
        if v['total'] < minV:
            minIdx = idx
            minV = v['total']

    if cnf.storeData:
        currentSolution = {}
        currentSolution['fitness'] = g.corega.populationPt.fitness[minIdx]
        currentSolution['executiontime'] = timestep
        generationSolution.append(currentSolution)

# Lưu kết quả
if cnf.storeData:
    generationPareto = {}
    generationPareto['fitness'] = list()
    if gatype == 'nsga2':
        for i in g.corega.populationPt.fronts[0]:
            generationPareto['fitness'].append(g.corega.populationPt.fitness[i])
    else:
        for i in g.corega.populationPt.fitness:
            generationPareto['fitness'].append(i)

    idString = networkTopologyStr + "." + gatype + "." + str(numApps) + "."

    output = open(file_path + '/' + idString + 'selectedEvolution.pkl', 'wb')
    pickle.dump(generationSolution, output)
    output.close()

    # Ghi vào CSV (Dùng outputCSV đã mở ở chế độ APPEND)
    best_fit = g.corega.populationPt.fitness[minIdx]
    strValue = networkTopologyStr + ";" + gatype + ";" + str(numApps) + ";" + str(best_fit['total']) + ";" + str(
        best_fit['wspr']) + ";" + str(best_fit['wmak']) + ";" + str(best_fit['wres']) + ";" + str(
        best_fit['spread']) + ";" + str(best_fit['makespan']) + ";" + str(best_fit['resources'])

    outputCSV.write(strValue + "\n")
    outputCSV.flush()
    outputCSV.close()  # Đóng file sau khi ghi xong

f_stdout.close()