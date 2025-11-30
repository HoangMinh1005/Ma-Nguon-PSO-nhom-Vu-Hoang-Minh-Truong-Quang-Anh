import random

# Hàm mục tiêu (Cần tìm giá trị nhỏ nhất)
def objective_function(x):
    f = (x[0] - 3)**2 + (x[1] + 5)**2
    return f
class Particle:
    def __init__(self, bounds):
        self.position = []
        self.velocity = []
        self.best_position = []
        self.best_value = float('inf')
        
        for i in range(len(bounds)):
            self.position.append(random.uniform(bounds[i][0], bounds[i][1]))
            self.velocity.append(random.uniform(-1, 1))
        
        self.best_position = list(self.position)
        self.best_value = objective_function(self.position)

def pso_algorithm(bounds, num_particles, max_iter):
    # Tham số PSO
    w = 0.7       # Inertia weight
    c1 = 1.4      # Cognitive constant
    c2 = 1.4      # Social constant
    
    # Khởi tạo quần thể
    particles = [Particle(bounds) for _ in range(num_particles)]
    
    global_best_position = []
    global_best_value = float('inf')
    
    # Tìm Gbest ban đầu
    for p in particles:
        if p.best_value < global_best_value:
            global_best_value = p.best_value
            global_best_position = list(p.best_position)
            
    # Vòng lặp chính
    for i in range(max_iter):
        for p in particles:
            for d in range(len(bounds)):
                # 1. Cập nhật vận tốc
                r1 = random.random()
                r2 = random.random()
                
                cognitive = c1 * r1 * (p.best_position[d] - p.position[d])
                social = c2 * r2 * (global_best_position[d] - p.position[d])
                
                p.velocity[d] = w * p.velocity[d] + cognitive + social
                
                # 2. Cập nhật vị trí
                p.position[d] = p.position[d] + p.velocity[d]
                
            # 3. Đánh giá lại Fitness
            current_fitness = objective_function(p.position)
            
            # Cập nhật Pbest
            if current_fitness < p.best_value:
                p.best_value = current_fitness
                p.best_position = list(p.position)
                
                # Cập nhật Gbest
                if current_fitness < global_best_value:
                    global_best_value = current_fitness
                    global_best_position = list(p.position)
                    
        print(f"Iteration {i+1}: Best Cost = {global_best_value}")

    return global_best_position, global_best_value

# Chạy thử với không gian 2 chiều, giới hạn [-10, 10]
bounds = [(-10, 10), (-10, 10)]
best_pos, best_val = pso_algorithm(bounds, num_particles=30, max_iter=50)
print(f"\nKết quả tối ưu: Vị trí {best_pos}, Giá trị {best_val}")