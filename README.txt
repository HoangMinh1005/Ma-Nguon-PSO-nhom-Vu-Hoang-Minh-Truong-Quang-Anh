Cách sửa code cho bài toán của bạn:
1. Sửa hàm mục tiêu (objective_function)Đây là nơi bạn định nghĩa bài toán. Bạn muốn tìm cực tiểu của hàm nào thì viết công thức hàm đó vào đây.
Ví dụ trong đoạn code mẫu: hàm f(x, y) = (x - 3)^2 + (y + 5)^2.
-->def objective_function(x):
    # x[0] là biến thứ nhất (x), x[1] là biến thứ hai (y)
    f = (x[0] - 3)**2 + (x[1] + 5)**2
    return f

2. Sửa không gian tìm kiếm (bounds)
Bạn cần cho thuật toán biết phạm vi tìm kiếm của các biến.

Ví dụ: Biến x nằm trong khoảng [-10, 10], biến y nằm trong khoảng [-100, 100].
-->bounds = [(-10, 10), (-100, 100)]


3. Sửa số lượng hạt và số vòng lặp
Ví dụ: sửa số hạt thành 30 và số vòng lặp là 100
-->best_pos, best_val = pso_algorithm(bounds, num_particles=30, max_iter=100)


Bước 4: Tinh chỉnh tham số
Nếu thuật toán chạy mãi không ra kết quả tốt, hoặc bị kẹt, bạn hãy thử thay đổi các giá trị ở đầu hàm pso_algorithm:

w = 0.7       # Quán tính:
              # Tăng lên (0.9) nếu muốn tìm kiếm rộng hơn.
              # Giảm xuống (0.4) nếu muốn kết quả chính xác hơn.
    
c1 = 1.4      # Cá nhân: Tăng lên nếu muốn hạt tin vào kinh nghiệm của chính nó.
c2 = 1.4      # Bầy đàn: Tăng lên nếu muốn hạt tin vào con đầu đàn (hội tụ nhanh hơn).