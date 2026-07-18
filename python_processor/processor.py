import sys
import time
import math
import random
import threading
import numpy as np

# Khởi tạo tùy biến giao diện Matplotlib
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.animation as animation

# Cố gắng import thư viện Serial (pyserial)
try:
    import serial
except ImportError:
    print("[WARNING] Chưa cài đặt thư viện 'pyserial'.")

# Import thư viện âm thanh bíp trên Windows
try:
    import winsound
    def play_beep():
        # Phát tiếng bíp cảnh báo tần số 1000Hz kéo dài 150ms
        winsound.Beep(1000, 150)
except ImportError:
    # Fallback cho hệ điều hành khác
    def play_beep():
        sys.stdout.write('\a')
        sys.stdout.flush()

def trigger_alarm_sound():
    """Phát âm thanh cảnh báo không gây đứng hình giao diện (Non-blocking)"""
    threading.Thread(target=play_beep, daemon=True).start()

# ===========================================================================
# LỚP GIẢ LẬP VẬT THỂ (SIMULATED TARGET)
# ===========================================================================
class SimulatedTarget:
    def __init__(self, target_id, x, y):
        self.id = target_id
        self.x = x # Mét
        self.y = y # Mét
        # Hướng di chuyển ngẫu nhiên
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(0.3, 0.8) # m/s
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.last_update = time.time()

    def update(self):
        """Cập nhật tọa độ di chuyển vật thể"""
        now = time.time()
        dt = now - self.last_update
        self.last_update = now
        
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # Giới hạn vật thể di chuyển trong biên độ Radar quét
        if self.x < -3.0 or self.x > 3.0:
            self.vx = -self.vx
            self.x = np.clip(self.x, -3.0, 3.0)
        if self.y < 0.2 or self.y > 5.0:
            self.vy = -self.vy
            self.y = np.clip(self.y, 0.2, 5.0)

# ===========================================================================
# LỚP KẾT NỐI & XỬ LÝ DỮ LIỆU RADAR (RADAR PROCESSOR)
# ===========================================================================
class RadarProcessor:
    def __init__(self, port=None, baudrate=115200):
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.is_simulating = False
        
        # Danh sách lưu trữ 3 vật thể: { id: (x_meters, y_meters, speed_cms, resolution) }
        self.targets = {
            1: None,
            2: None,
            3: None
        }
        
        # Biến quản lý giả lập
        self.simulated_targets = []
        
        if port == 'SIMULATE' or port is None:
            self.is_simulating = True
            print("[INFO] Đang chạy ở chế độ MÔ PHỎNG (Simulation Mode).")
            # Khởi tạo sẵn 1 vật thể chạy ngẫu nhiên làm mẫu
            self.simulated_targets.append(SimulatedTarget(1, 0.0, 2.5))
        else:
            try:
                self.serial_conn = serial.Serial(port, baudrate, timeout=0.1)
                print(f"[SUCCESS] Đã kết nối thành công với ESP32 qua cổng {port}")
            except Exception as e:
                print(f"[ERROR] Không thể mở cổng {port}: {e}")
                print("[INFO] Tự động chuyển đổi sang chế độ MÔ PHỎNG.")
                self.is_simulating = True
                self.simulated_targets.append(SimulatedTarget(1, 0.0, 2.5))

    def add_simulated_target(self, x, y):
        """Thêm vật thể ảo khi sếp click chuột vào tọa độ trên đồ thị"""
        if not self.is_simulating:
            print("[WARNING] Đang dùng thiết bị thật, không thể tạo vật thể ảo.")
            return
            
        next_id = 1
        # Tìm ID trống từ 1 đến 3
        existing_ids = [t.id for t in self.simulated_targets]
        for idx in [1, 2, 3]:
            if idx not in existing_ids:
                next_id = idx
                break
        else:
            # Nếu đã đủ 3 vật thể, xóa vật thể cũ nhất
            removed = self.simulated_targets.pop(0)
            next_id = removed.id
            
        new_target = SimulatedTarget(next_id, x, y)
        self.simulated_targets.append(new_target)
        print(f"[EVENT] Đã tạo vật thể ảo ID: {next_id} tại tọa độ X={x:.2f}m, Y={y:.2f}m")

    def clear_simulated_targets(self):
        """Xóa sạch vật thể ảo"""
        self.simulated_targets.clear()
        print("[EVENT] Đã xóa toàn bộ vật thể.")

    def read_radar_data(self):
        """Đọc tọa độ của 3 vật thể từ cảm biến hoặc bộ mô phỏng"""
        if self.is_simulating:
            # Reset dữ liệu
            self.targets = {1: None, 2: None, 3: None}
            # Cập nhật tọa độ vật thể mô phỏng
            for t in self.simulated_targets:
                t.update()
                # Quy đổi sang định dạng của radar: X, Y tính bằng mm, Tốc độ bằng cm/s
                self.targets[t.id] = (
                    t.x * 1000.0, 
                    t.y * 1000.0, 
                    math.sqrt(t.vx**2 + t.vy**2) * 100.0, 
                    100
                )
            return

        # Đọc dữ liệu cổng Serial thực tế
        try:
            if self.serial_conn and self.serial_conn.in_waiting:
                line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
                if line.startswith("RADAR"):
                    # Format: RADAR,id1,x1,y1,speed1,res1,id2,x2,y2,speed2,res2,id3,x3,y3,speed3,res3
                    parts = line.split(',')
                    for t in range(3):
                        offset = 1 + t * 5
                        t_id = int(parts[offset])
                        x = int(parts[offset + 1])
                        y = int(parts[offset + 2])
                        speed = int(parts[offset + 3])
                        res = int(parts[offset + 4])
                        
                        if y > 0: # Cảm biến phát hiện vật thể hợp lệ
                            self.targets[t_id] = (x, y, speed, res)
                        else:
                            self.targets[t_id] = None
        except Exception as e:
            pass

# ===========================================================================
# GIAO DIỆN HIỂN THỊ RADAR & THIẾT LẬP VÙNG CẤM (GEOFENCE)
# ===========================================================================
def run_app():
    print("=========================================================")
    print("      HLK-LD2450 RADAR TARGET TRACKER & GEOFENCING       ")
    print("=========================================================")
    
    port_input = input("Nhập cổng COM của ESP32 (Ví dụ: COM3, COM4) hoặc ấn Enter để chạy MÔ PHỎNG: ").strip()
    if not port_input:
        port_input = "SIMULATE"
        
    processor = RadarProcessor(port=port_input)
    
    # Tạo giao diện biểu đồ Radar
    fig, ax = plt.subplots(figsize=(8, 8))
    fig.canvas.manager.set_window_title('Radar 2D Target Tracker')
    
    # Thiết lập kích thước trục tọa độ (X: -3m đến 3m, Y: 0m đến 5m)
    ax.set_xlim(-3.0, 3.0)
    ax.set_ylim(0, 5.0)
    ax.set_xlabel("Trục Ngang X (Meters)")
    ax.set_ylabel("Khoảng Cách Phía Trước Y (Meters)")
    ax.set_aspect('equal')
    
    # Vẽ mạng lưới hình bán nguyệt (Lưới Radar)
    angles = np.linspace(0, np.pi, 100)
    for r in [1.0, 2.0, 3.0, 4.0, 5.0]:
        x_circle = r * np.cos(angles)
        y_circle = r * np.sin(angles)
        ax.plot(x_circle, y_circle, color='gray', linestyle=':', alpha=0.5)
        ax.text(0.1, r - 0.25, f"{r}m", color='gray', fontsize=8)
        
    # Đường quét thẳng đứng trung tâm
    ax.plot([0, 0], [0, 5.0], color='gray', linestyle='--', alpha=0.5)
    
    # ===========================================================================
    # ĐỊNH NGHĨA VÙNG CẤM (GEOFENCE ZONE)
    # Tọa độ vùng cấm: X từ -1.2m đến 1.2m, Y từ 1.5m đến 3.5m
    # ===========================================================================
    geofence_x_min, geofence_x_max = -1.2, 1.2
    geofence_y_min, geofence_y_max = 1.5, 3.5
    
    # Vẽ hình chữ nhật vùng cấm màu đỏ lên đồ thị
    geofence_patch = patches.Rectangle(
        (geofence_x_min, geofence_y_min),
        geofence_x_max - geofence_x_min,
        geofence_y_max - geofence_y_min,
        linewidth=2,
        edgecolor='red',
        facecolor='red',
        alpha=0.2,
        label='Restricted Zone'
    )
    ax.add_patch(geofence_patch)
    
    # Vẽ điểm đại diện cho 3 vật thể
    colors = {1: 'cyan', 2: 'magenta', 3: 'yellow'}
    target_plots = {}
    target_labels = {}
    
    for t_id in [1, 2, 3]:
        # Khởi tạo điểm ảo nằm ngoài màn hình
        plot_dot, = ax.plot([], [], marker='o', markersize=12, 
                            color=colors[t_id], markeredgecolor='black', markeredgewidth=1.5)
        # Thêm nhãn text mô tả thông tin vật thể
        label_text = ax.text(0, 0, "", color='white', fontsize=9, 
                             bbox=dict(facecolor='black', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.2'))
        target_plots[t_id] = plot_dot
        target_labels[t_id] = label_text
        
    # Tạo nhãn tiêu đề cảnh báo động dạng Text lớn phía trên đồ thị
    status_text = ax.text(0.0, 4.5, "✅ SYSTEM SECURE", color='green', 
                          fontsize=14, fontweight='bold', ha='center',
                          bbox=dict(facecolor='black', alpha=0.8, edgecolor='green', boxstyle='round,pad=0.3'))
    
    # Nhãn hướng dẫn thao tác giả lập cho người dùng
    instruction_text = ax.text(0.0, 0.2, "👉 Click chuột trái lên lưới để tạo vật thể | Bấm 'Space' để xóa sạch", 
                               color='gray', fontsize=9, ha='center')

    # Xử lý khi click chuột để tạo vật thể giả lập
    def on_click(event):
        if event.xdata is not None and event.ydata is not None:
            # Chỉ cho phép tạo vật thể phía trước (Y > 0)
            if event.ydata > 0.1:
                processor.add_simulated_target(event.xdata, event.ydata)

    # Xử lý khi nhấn nút Spacebar để xóa toàn bộ vật thể
    def on_press(event):
        if event.key == ' ':
            processor.clear_simulated_targets()

    fig.canvas.mpl_connect('button_press_event', on_click)
    fig.canvas.mpl_connect('key_press_event', on_press)
    
    # Cấu hình màu nền mang phong cách Radar quân sự tối
    ax.set_facecolor('#1a1a1a')
    fig.patch.set_facecolor('#121212')
    ax.spines['bottom'].set_color('#444444')
    ax.spines['left'].set_color('#444444')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.tick_params(colors='white')
    
    # Quản lý thời gian phát tiếng bíp (giới hạn tần suất phát âm thanh cảnh báo)
    last_alarm_time = [0.0] 

    # Hàm cập nhật đồ thị động theo chu kỳ
    def animate(frame):
        processor.read_radar_data()
        
        any_intrusion = False
        
        for t_id in [1, 2, 3]:
            t_data = processor.targets[t_id]
            if t_data is not None:
                x_mm, y_mm, speed, res = t_data
                x_m = x_mm / 1000.0
                y_m = y_mm / 1000.0
                
                # Cập nhật điểm tọa độ vẽ
                target_plots[t_id].set_data([x_m], [y_m])
                
                # Cập nhật nhãn text mô tả
                target_labels[t_id].set_position((x_m + 0.15, y_m + 0.1))
                target_labels[t_id].set_text(f"ID:{t_id}\nX={x_m:.2f}m\nY={y_m:.2f}m\nS={speed:.0f}cm/s")
                target_labels[t_id].set_visible(True)
                
                # Kiểm tra va chạm: Vật thể có đi vào Vùng cấm (Geofence) không
                if (geofence_x_min <= x_m <= geofence_x_max) and (geofence_y_min <= y_m <= geofence_y_max):
                    any_intrusion = True
            else:
                # Ẩn điểm và nhãn nếu không có vật thể
                target_plots[t_id].set_data([], [])
                target_labels[t_id].set_visible(False)
                
        # Cập nhật trạng thái Báo động / An toàn
        if any_intrusion:
            # Nhấp nháy màu đỏ cho hình chữ nhật vùng cấm
            # Đổi màu xen kẽ theo khung hình chẵn/lẻ để tạo hiệu ứng nhấp nháy
            flash_color = 'red' if frame % 2 == 0 else '#8b0000'
            geofence_patch.set_facecolor(flash_color)
            geofence_patch.set_alpha(0.4)
            
            # Đổi nhãn báo động lớn
            status_text.set_text("🚨 MOTION INTRUSION DETECTED 🚨")
            status_text.set_color('red')
            status_text.get_bbox_patch().set_edgecolor('red')
            status_text.get_bbox_patch().set_facecolor('#2b0000')
            
            # Còi hú cảnh báo (giới hạn tối đa 1 tiếng bíp mỗi 0.8 giây để tránh treo máy)
            now = time.time()
            if now - last_alarm_time[0] > 0.8:
                trigger_alarm_sound()
                last_alarm_time[0] = now
        else:
            # Trạng thái an toàn
            geofence_patch.set_facecolor('red')
            geofence_patch.set_alpha(0.15)
            
            status_text.set_text("✅ SYSTEM SECURE")
            status_text.set_color('green')
            status_text.get_bbox_patch().set_edgecolor('green')
            status_text.get_bbox_patch().set_facecolor('#002b00')

        return list(target_plots.values()) + list(target_labels.values()) + [status_text, geofence_patch]

    # Khởi chạy hoạt họa animation 50ms một lần (~20FPS)
    ani = animation.FuncAnimation(fig, animate, interval=50, blit=False, save_count=100)
    
    plt.show()

if __name__ == "__main__":
    run_app()
