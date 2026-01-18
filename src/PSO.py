#!/usr/bin/env python2
# -*- coding: utf-8 -*-

import numpy as np
import random
import copy
import sys
import math
from GAcore import GAcore


class PSOAlgorithm(GAcore):
    """
    Lop thuc thi thuat toan PSO.
    Da fix loi logic Repair cua GAcore thong qua viec Override.
    """

    def __init__(self, system, populationSeed, evolutionSeed, conf_):
        GAcore.__init__(self, system, populationSeed, evolutionSeed, conf_)

        # Tham so PSO
        self.w = 0.7  # Quan tinh
        self.c1 = 1.5  # Ca nhan
        self.c2 = 1.5  # Xa hoi

        # Gioi han van toc
        self.v_max = 4.0
        self.v_min = -4.0

        self.gbest_position = None
        self.gbest_fitness_value = float('inf')
        self.gbest_solution_binary = None
        self.particles = []

    # =========================================================
    # BUG FIX: Ghi de ham nay de kich hoat co che Repair
    # =========================================================
    def notEnoughResourceFogDeviceWithRepair(self, chromosome, fogId):
        """
        Phien ban sua loi cua ham notEnoughResourceFogDeviceWithRepair trong GAcore.
        Cho phep vong lap while chay de sua chua cac giai phap bi qua tai.
        """
        fogConsumResource = 0
        allocatedServices = list()

        # Tinh toan tai nguyen dang su dung
        for servId in range(0, self.system.serviceNumber):
            if chromosome[servId][fogId] == 1:
                allocatedServices.append(servId)
                fogConsumResource = fogConsumResource + self.system.serviceResources[servId]

        # --- FIX: Xoa bo dong 'return True' som o day de vong lap while duoc chay ---

        # Vong lap sua chua: Go bo bot dich vu neu qua tai
        while fogConsumResource > self.system.fogResources[fogId]:
            if len(allocatedServices) == 0:
                return True  # Khong the sua duoc nua (ly thuyet khong xay ra neu capacity >= 0)

            # Chon ngau nhien mot dich vu de go bo
            removeIdx = self.rndEVOL.randint(0, len(allocatedServices) - 1)
            removeServId = allocatedServices[removeIdx]

            # Dat ve 0 (go bo khoi thiet bi nay)
            chromosome[removeServId][fogId] = 0

            # Cap nhat lai tai nguyen
            fogConsumResource = fogConsumResource - self.system.serviceResources[removeServId]
            allocatedServices.remove(removeServId)

        return False  # Da sua chua thanh cong (hoac khong vi pham)

    def to_binary(self, position_matrix):
        """
        Chuyen doi su dung Winner-Takes-All (WTA).
        """
        rows = self.system.serviceNumber
        cols = self.system.fogNumber
        binary_sol = [[0 for _ in xrange(cols)] for _ in xrange(rows)]

        for r in xrange(rows):
            # Chien luoc: Chon node co gia tri lon nhat (Winner-Takes-All)
            best_node_index = np.argmax(position_matrix[r])
            binary_sol[r][best_node_index] = 1

        # Dam bao luon co Replica o Cloud
        self.placeReplicasInCloud(binary_sol)

        return binary_sol

    def initialize_swarm(self):
        self.particles = []
        rows = self.system.serviceNumber
        cols = self.system.fogNumber

        for i in xrange(self.populationSize):
            particle = {}

            # Khoi tao ngau nhien [-4, 4]
            particle['position'] = np.random.uniform(-4, 4, (rows, cols))
            particle['velocity'] = np.zeros((rows, cols))

            # Danh gia
            binary_sol = self.to_binary(particle['position'])

            # Ham nay se goi notEnoughResourceFogDeviceWithRepair (da duoc fix o tren)
            # de sua lai binary_sol neu no bi qua tai, sau do moi tinh diem.
            fit_obj = self.calculateFitnessObjectives(binary_sol)
            current_fitness = fit_obj['total']

            # Luu PBest
            particle['pbest_position'] = np.copy(particle['position'])
            particle['pbest_val'] = current_fitness

            # Luu GBest
            if self.gbest_position is None or current_fitness < self.gbest_fitness_value:
                self.gbest_fitness_value = current_fitness
                self.gbest_position = np.copy(particle['position'])
                self.gbest_solution_binary = copy.deepcopy(binary_sol)

            self.particles.append(particle)

    def run(self):
        self.initialize_swarm()
        return self.gbest_solution_binary, self.gbest_fitness_value, []