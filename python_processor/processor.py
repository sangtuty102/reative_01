import sys
import time
import math
import random
import threading
import numpy as np

# Khởi tạo tùy biến giao diện Matplotlib 3D
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
from matplotlib.widgets import Button

# Cố gắng import thư viện Serial (pyserial)
try:
    import serial
except ImportError:
    print("[WARNING] Chưa cài đặt thư viện 'pyserial'.")

# Thư viện âm thanh bíp cảnh báo
try:
    import winsound
    def play_beep():
        winsound.Beep(1200, 200) # Còi hú cao độ hơn
except ImportError:
    def play_beep():
        sys.stdout.write('\a')
        sys.stdout.flush()

def trigger_alarm_sound():
    threading.Thread(target=play_beep, daemon=True).start()

# ===========================================================================
# 1. HÌNH HỘP 3D TIỆN ÍCH (3D BOX HELPER)
# ===========================================================================
class Box3D:
    """Quản lý hiển thị và cập nhật khung dây 3D (Wireframe Bounding Box)"""
    def __init__(self, ax, color='cyan', alpha=1.0, linewidth=1.5):
        self.ax = ax
        self.color = color
        self.alpha = alpha
        self.linewidth = linewidth
        # Tạo sẵn 12 cạnh của khối hộp 3D
        self.lines = [ax.plot([], [], [], color=color, alpha=alpha, linewidth=linewidth)[0] for _ in range(12)]
        
    def update(self, x_center, y_center, z_bottom, dx, dy, dz, visible=True):
        if not visible:
            for line in self.lines:
                line.set_data([], [])
                line.set_3d_properties([])
            return
            
        # Xác định 8 đỉnh của khối hộp
        x = [x_center - dx/2, x_center + dx/2]
        y = [y_center - dy/2, y_center + dy/2]
        z = [z_bottom, z_bottom + dz]
        
        # Tọa độ 12 đường nối tạo thành khối hộp chữ nhật
        edges = [
            # Mặt đáy (Z_bottom)
            ((x[0], x[1]), (y[0], y[0]), (z[0], z[0])),
            ((x[1], x[1]), (y[0], y[1]), (z[0], z[0])),
            ((x[1], x[0]), (y[1], y[1]), (z[0], z[0])),
            ((x[0], x[0]), (y[1], y[0]), (z[0], z[0])),
            # Mặt đỉnh (Z_top)
            ((x[0], x[1]), (y[0], y[0]), (z[1], z[1])),
            ((x[1], x[1]), (y[0], y[1]), (z[1], z[1])),
            ((x[1], x[0]), (y[1], y[1]), (z[1], z[1])),
            ((x[0], x[0]), (y[1], y[0]), (z[1], z[1])),
            # 4 Cạnh thẳng đứng
            ((x[0], x[0]), (y[0], y[0]), (z[0], z[1])),
            ((x[1], x[1]), (y[0], y[0]), (z[0], z[1])),
            ((x[1], x[1]), (y[1], y[1]), (z[0], z[1])),
            ((x[0], x[0]), (y[1], y[1]), (z[0], z[1])),
        ]
        
        # Cập nhật tọa độ thực tế lên đồ thị
        for i, (xs, ys, zs) in enumerate(edges):
            self.lines[i].set_data(xs, ys)
            self.lines[i].set_3d_properties(zs)

# ===========================================================================
# 2. LỚP GIẢ LẬP NGƯỜI 3D (3D SIMULATED HUMAN TARGET)
# ===========================================================================
class SimulatedHuman:
    def __init__(self, target_id, x, y):
        self.id = target_id
        self.x = x # m
        self.y = y # m
        self.z = 0.0 # Bắt đầu sát đất
        self.state = "STANDING" # STANDING, FALLING, FALLEN
        
        # Kích thước hình bao người 3D (Đứng mặc định)
        self.dx = 0.4
        self.dy = 0.4
        self.dz = 1.6 # Cao 1m60
        
        # Di chuyển ngẫu nhiên
        angle = random.uniform(0, 2 * math.pi)
        self.speed = random.uniform(0.3, 0.7) # m/s
        self.vx = math.cos(angle) * self.speed
        self.vy = math.sin(angle) * self.speed
        self.last_update = time.time()
        self.fall_start_time = 0.0

    def trigger_fall(self):
        """Kích hoạt sự kiện NGÃ"""
        if self.state == "STANDING":
            self.state = "FALLING"
            self.fall_start_time = time.time()
            self.speed = 3.0 # Tăng tốc độ đột ngột khi ngã
            print(f"[EVENT] >>> CẢNH BÁO: Người ảo ID: {self.id} bắt đầu rơi tự do (Ngã)!")

    def update(self):
        now = time.time()
        dt = now - self.last_update
        self.last_update = now
        
        if self.state == "STANDING":
            self.x += self.vx * dt
            self.y += self.vy * dt
            
            # Giữ người di chuyển trong căn phòng 3D
            if self.x < -2.8 or self.x > 2.8:
                self.vx = -self.vx
            if self.y < 0.3 or self.y > 4.7:
                self.vy = -self.vy
                
        elif self.state == "FALLING":
            # Giai đoạn ngã kéo dài 0.8 giây
            progress = (now - self.fall_start_time) / 0.8
            if progress >= 1.0:
                self.state = "FALLEN"
                # Đổi hình bao thành hình hộp nằm ngang
                self.dx = 1.6
                self.dy = 0.4
                self.dz = 0.4
                self.speed = 0.0
                print(f"[EVENT] >>> BÁO ĐỘNG: Người ảo ID: {self.id} đã ngã xuống đất!")
            else:
                # Trọng tâm người hạ dần độ cao và ngả ngang
                self.dz = 1.6 * (1.0 - progress * 0.7)
                self.dx = 0.4 + 1.2 * progress
                self.speed = 3.0 * (1.0 - progress)
                
        elif self.state == "FALLEN":
            # Nằm im bất động sau khi ngã
            self.speed = 0.0

# ===========================================================================
# 3. BỘ KẾT NỐI VÀ QUẢN LÝ THIẾT BỊ RADAR
# ===========================================================================
class RadarProcessor:
    def __init__(self, port=None, baudrate=115200):
        self.port = port
        self.is_simulating = False
        self.targets = {1: None, 2: None, 3: None}
        self.simulated_targets = []
        
        if port == 'SIMULATE' or port is None:
            self.is_simulating = True
            print("[INFO] Đang chạy ở chế độ MÔ PHỎNG RADAR 3D.")
            # Tạo sẵn 1 người ảo
            self.simulated_targets.append(SimulatedHuman(1, 0.0, 3.0))
        else:
            try:
                self.serial_conn = serial.Serial(port, baudrate, timeout=0.1)
                print(f"[SUCCESS] Đã kết nối với Radar qua cổng {port}")
            except Exception as e:
                print(f"[ERROR] Lỗi cổng {port}: {e}. Chuyển sang MÔ PHỎNG.")
                self.is_simulating = True
                self.simulated_targets.append(SimulatedHuman(1, 0.0, 3.0))

    def add_target(self, x, y):
        if len(self.simulated_targets) >= 3:
            self.simulated_targets.pop(0)
        new_id = 1
        existing_ids = [t.id for t in self.simulated_targets]
        for idx in [1, 2, 3]:
            if idx not in existing_ids:
                new_id = idx
                break
        self.simulated_targets.append(SimulatedHuman(new_id, x, y))
        print(f"[EVENT] Đã tạo người ảo ID: {new_id} tại X={x:.2f}m, Y={y:.2f}m")

    def trigger_fall_nearest(self):
        """Kích hoạt ngã cho người ảo gần trung tâm phòng nhất"""
        if not self.simulated_targets:
            return
        # Tìm người đang STANDING
        for t in self.simulated_targets:
            if t.state == "STANDING":
                t.trigger_fall()
                break

    def clear_all(self):
        self.simulated_targets.clear()
        print("[EVENT] Đã xóa toàn bộ người ảo.")

    def update(self):
        if self.is_simulating:
            self.targets = {1: None, 2: None, 3: None}
            for t in self.simulated_targets:
                t.update()
                # Gửi thông tin (tọa độ mm, tốc độ cm/s, và trạng thái)
                self.targets[t.id] = (
                    t.x * 1000.0, 
                    t.y * 1000.0, 
                    t.speed * 100.0, 
                    t.dx, t.dy, t.dz, # Gửi kèm kích thước 3D
                    t.state
                )

# ===========================================================================
# 4. GIAO DIỆN 3D VẼ RADAR & KHÔNG GIAN PHÒNG (ROOM SHAPE)
# ===========================================================================
def run_app():
    port_input = input("Nhập cổng COM của ESP32 hoặc nhấn Enter để chạy MÔ PHỎNG 3D: ").strip()
    if not port_input:
        port_input = "SIMULATE"
        
    processor = RadarProcessor(port=port_input)
    
    fig = plt.figure(figsize=(10, 8))
    fig.subplots_adjust(bottom=0.15) # Dành khoảng trống bên dưới cho các nút điều hướng
    ax = fig.add_subplot(111, projection='3d')
    fig.canvas.manager.set_window_title('Radar 3D Space & Fall Detector')
    
    # Thiết lập giới hạn căn phòng 3D
    # X: -3m đến 3m, Y: 0m đến 5m (Chiều dài phòng), Z: 0m đến 2.5m (Chiều cao trần)
    ax.set_xlim(-3.0, 3.0)
    ax.set_ylim(0, 5.0)
    ax.set_zlim(0, 2.5)
    ax.set_xlabel("Trục Ngang X (Mét)")
    ax.set_ylabel("Độ Sâu Y (Mét)")
    ax.set_zlabel("Chiều Cao Z (Mét)")
    
    # ---------------------------------------------------------------------------
    # VẼ HÌNH DẠNG KHÔNG GIAN PHÒNG XUNG QUANH (ROOM SHAPE BLUEPRINT)
    # ---------------------------------------------------------------------------
    # 1. Vẽ sàn nhà (Z=0) dạng ô lưới (Grid) màu xám
    x_grid, y_grid = np.meshgrid(np.linspace(-3, 3, 7), np.linspace(0, 5, 6))
    ax.plot_wireframe(x_grid, y_grid, np.zeros_like(x_grid), color='#444444', linestyle='-', alpha=0.3)
    
    # 2. Vẽ tường bao quanh (Đường khung dây bao quanh phòng)
    # Đường viền trần nhà (Z = 2.5m)
    ax.plot([-3.0, 3.0, 3.0, -3.0, -3.0], [5.0, 5.0, 0.0, 0.0, 5.0], [2.5, 2.5, 2.5, 2.5, 2.5], 
            color='#555555', linestyle='-', linewidth=1.5)
    # Các cột dọc góc phòng
    ax.plot([-3.0, -3.0], [5.0, 5.0], [0.0, 2.5], color='#555555', linestyle='-')
    ax.plot([3.0, 3.0], [5.0, 5.0], [0.0, 2.5], color='#555555', linestyle='-')
    ax.plot([3.0, 3.0], [0.0, 0.0], [0.0, 2.5], color='#555555', linestyle='-')
    ax.plot([-3.0, -3.0], [0.0, 0.0], [0.0, 2.5], color='#555555', linestyle='-')
    
    # 3. Vẽ cửa ra vào (Door) trên bức tường phía sau (Y = 5m, X: -0.6m -> 0.6m, Z: 0m -> 2m)
    ax.plot([-0.6, -0.6, 0.6, 0.6], [5.0, 5.0, 5.0, 5.0], [0.0, 2.0, 2.0, 0.0], 
            color='brown', linewidth=2.5, label='Doorway')
    
    # ---------------------------------------------------------------------------
    # VẼ VÙNG KHÔNG GIAN CẤM 3D (3D GEOFENCE BOX)
    # Vùng cấm: X[-1.2m -> 1.2m], Y[1.5m -> 3.5m], Z[0m -> 2.0m]
    # ---------------------------------------------------------------------------
    geofence_box = Box3D(ax, color='red', alpha=0.3, linewidth=2.0)
    
    # ---------------------------------------------------------------------------
    # KHỞI TẠO 3 HỘP BAO NGƯỜI 3D (3D HUMAN BOXES)
    # ---------------------------------------------------------------------------
    human_boxes = {
        1: Box3D(ax, color='#00ffff', linewidth=2.0), # Cyan
        2: Box3D(ax, color='#ff00ff', linewidth=2.0), # Magenta
        3: Box3D(ax, color='#ffff00', linewidth=2.0)  # Yellow
    }
    
    # Nhãn text hiển thị thông tin bay lơ lửng trên đầu mỗi người
    labels_3d = {
        1: ax.text(0, 0, 0, "", color='white', fontsize=8, bbox=dict(facecolor='black', alpha=0.6, edgecolor='none')),
        2: ax.text(0, 0, 0, "", color='white', fontsize=8, bbox=dict(facecolor='black', alpha=0.6, edgecolor='none')),
        3: ax.text(0, 0, 0, "", color='white', fontsize=8, bbox=dict(facecolor='black', alpha=0.6, edgecolor='none'))
    }
    
    # Nhãn trạng thái khẩn cấp siêu lớn (Đặt ở giữa trần nhà)
    status_text = ax.text2D(0.5, 0.9, "✅ SYSTEM SECURE", color='green', transform=ax.transAxes,
                            fontsize=16, fontweight='bold', ha='center',
                            bbox=dict(facecolor='black', alpha=0.8, edgecolor='green', boxstyle='round,pad=0.3'))
    
    # Thiết lập giao diện màu tối (Black Cyberpunk theme)
    ax.set_facecolor('#111111')
    fig.patch.set_facecolor('#0a0a0a')
    ax.xaxis.line.set_color('#333333')
    ax.yaxis.line.set_color('#333333')
    ax.zaxis.line.set_color('#333333')
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.zaxis.label.set_color('white')
    
    # Góc nhìn mặc định (Camera angle)
    ax.view_init(elev=25, azim=-60)
    
    # Hướng dẫn thao tác
    print("\n--- HƯỚNG DẪN TƯƠNG TÁC 3D ---")
    print("1. Kéo thả chuột trái lên màn hình để XOAY góc camera 3D.")
    print("2. Click chuột trái lên mặt sàn (Z=0) để TẠO người ảo.")
    print("3. Nhấn phím 'F' trên bàn phím để GIẢ LẬP CÓ NGƯỜI NGÃ.")
    print("4. Nhấn phím 'Space' (Dấu cách) để XÓA SẠCH người ảo.")
    print("--------------------------------\n")
    
    # Lắng nghe sự kiện click chuột để tạo vật thể ảo trên mặt sàn (Z=0)
    def on_click(event):
        if event.button == 1: # Click chuột trái
            # Vì trong không gian 3D, sự kiện trả về xdata/ydata dựa trên phép chiếu camera
            # Ta sẽ chuyển đổi thành tọa độ sàn nhà thực tế (gần đúng)
            if event.xdata is not None and event.ydata is not None:
                # Đổi sang tọa độ phòng hợp lý
                rx = np.clip(event.xdata, -2.5, 2.5)
                ry = np.clip(event.ydata, 0.5, 4.5)
                processor.add_target(rx, ry)

    # Lắng nghe bàn phím
    def on_press(event):
        if event.key == ' ':
            processor.clear_all()
        elif event.key.lower() == 'f':
            processor.trigger_fall_nearest()

    fig.canvas.mpl_connect('button_press_event', on_click)
    fig.canvas.mpl_connect('key_press_event', on_press)
    
    last_beep_time = [0.0]

    # Hàm vẽ động
    def animate(frame):
        processor.update()
        
        # 1. Cập nhật và nhấp nháy Vùng cấm 3D
        geofence_box.update(0.0, 2.5, 0.0, 2.4, 2.0, 2.0)
        
        any_fall = False
        any_intrusion = False
        
        for t_id in [1, 2, 3]:
            t_data = processor.targets[t_id]
            if t_data is not None:
                x_mm, y_mm, speed, dx, dy, dz, state = t_data
                x_m = x_mm / 1000.0
                y_m = y_mm / 1000.0
                
                # Cập nhật hộp 3D cho người ảo
                box_color = 'red' if state == "FALLEN" else ('yellow' if state == "FALLING" else colors[t_id])
                human_boxes[t_id].color = box_color
                for line in human_boxes[t_id].lines:
                    line.set_color(box_color)
                
                # Vẽ hộp 3D
                human_boxes[t_id].update(x_m, y_m, 0.0, dx, dy, dz, visible=True)
                
                # Cập nhật nhãn lơ lửng trên đầu vật thể 3D
                labels_3d[t_id].set_position((x_m, y_m))
                labels_3d[t_id].set_3d_properties(dz + 0.1, zdir='z')
                labels_3d[t_id].set_text(f"ID:{t_id} ({state})\nSpeed: {speed:.0f}cm/s")
                labels_3d[t_id].set_visible(True)
                
                # Kiểm tra xem có người bị ngã không
                if state == "FALLEN" or state == "FALLING":
                    any_fall = True
                
                # Kiểm tra xem có ai xâm nhập vùng cấm 3D không
                # Vùng cấm: X[-1.2m -> 1.2m], Y[1.5m -> 3.5m]
                if (-1.2 <= x_m <= 1.2) and (1.5 <= y_m <= 3.5):
                    any_intrusion = True
            else:
                # Ẩn vật thể
                human_boxes[t_id].update(0, 0, 0, 0, 0, 0, visible=False)
                labels_3d[t_id].set_visible(False)
                
        # 2. Xử lý trạng thái cảnh báo hệ thống
        if any_fall:
            # Nhấp nháy vùng cấm màu đỏ đậm
            for line in geofence_box.lines:
                line.set_color('red' if frame % 2 == 0 else '#440000')
                line.set_linewidth(2.5)
            
            status_text.set_text("🚨 EMERGENCY: FALL DETECTED 🚨")
            status_text.set_color('red')
            status_text.get_bbox_patch().set_edgecolor('red')
            status_text.get_bbox_patch().set_facecolor('#300000')
            
            # Còi báo động ngã dồn dập
            now = time.time()
            if now - last_beep_time[0] > 0.4:
                trigger_alarm_sound()
                last_beep_time[0] = now
                
        elif any_intrusion:
            # Nhấp nháy màu cam/đỏ khi chỉ có xâm nhập thông thường
            for line in geofence_box.lines:
                line.set_color('orange' if frame % 2 == 0 else '#442200')
                line.set_linewidth(2.0)
                
            status_text.set_text("⚠️ WARNING: INTRUSION DETECTED ⚠️")
            status_text.set_color('orange')
            status_text.get_bbox_patch().set_edgecolor('orange')
            status_text.get_bbox_patch().set_facecolor('#201000')
            
            now = time.time()
            if now - last_beep_time[0] > 0.8:
                trigger_alarm_sound()
                last_beep_time[0] = now
        else:
            # Hệ thống an toàn
            for line in geofence_box.lines:
                line.set_color('red')
                line.set_linewidth(1.0)
                
            status_text.set_text("✅ SYSTEM SECURE")
            status_text.set_color('green')
            status_text.get_bbox_patch().set_edgecolor('green')
            status_text.get_bbox_patch().set_facecolor('#002000')

        # Gom danh sách đối tượng trả về cho matplotlib vẽ lại
        ret_list = []
        for t_id in [1, 2, 3]:
            ret_list += human_boxes[t_id].lines + [labels_3d[t_id]]
        ret_list += geofence_box.lines + [status_text]
        return ret_list

    # ---------------------------------------------------------------------------
    # NÚT ĐIỀU HƯỚNG XOAY 3D (3D ROTATION BUTTONS)
    # ---------------------------------------------------------------------------
    # Vị trí các nút bấm ở dưới cùng đồ thị [left, bottom, width, height]
    ax_left = plt.axes([0.10, 0.02, 0.11, 0.05])
    ax_right = plt.axes([0.23, 0.02, 0.11, 0.05])
    ax_up = plt.axes([0.36, 0.02, 0.11, 0.05])
    ax_down = plt.axes([0.49, 0.02, 0.11, 0.05])
    ax_top = plt.axes([0.62, 0.02, 0.11, 0.05])
    ax_reset = plt.axes([0.75, 0.02, 0.11, 0.05])

    btn_left = Button(ax_left, '◀ Xoay Trai', color='#222222', hovercolor='#444444')
    btn_right = Button(ax_right, 'Xoay Phai ▶', color='#222222', hovercolor='#444444')
    btn_up = Button(ax_up, '▲ Xoay Len', color='#222222', hovercolor='#444444')
    btn_down = Button(ax_down, 'Xoay Xuong ▼', color='#222222', hovercolor='#444444')
    btn_top = Button(ax_top, '🔭 Nhin Tren', color='#222222', hovercolor='#444444')
    btn_reset = Button(ax_reset, '🔄 Mac Dinh', color='#222222', hovercolor='#444444')

    # Định dạng màu chữ trắng cho các nút để khớp với tối màu (Dark Theme)
    for btn in [btn_left, btn_right, btn_up, btn_down, btn_top, btn_reset]:
        btn.label.set_color('white')
        btn.label.set_fontsize(9)
        btn.label.set_fontweight('bold')

    # Hàm gọi khi bấm nút
    def rotate_left(event):
        ax.azim -= 15
        fig.canvas.draw_idle()

    def rotate_right(event):
        ax.azim += 15
        fig.canvas.draw_idle()

    def rotate_up(event):
        ax.elev = min(90, ax.elev + 10)
        fig.canvas.draw_idle()

    def rotate_down(event):
        ax.elev = max(-90, ax.elev - 10)
        fig.canvas.draw_idle()

    def view_top(event):
        ax.view_init(elev=90, azim=-90)
        fig.canvas.draw_idle()

    def view_reset(event):
        ax.view_init(elev=25, azim=-60)
        fig.canvas.draw_idle()

    btn_left.on_clicked(rotate_left)
    btn_right.on_clicked(rotate_right)
    btn_up.on_clicked(rotate_up)
    btn_down.on_clicked(rotate_down)
    btn_top.on_clicked(view_top)
    btn_reset.on_clicked(view_reset)

    colors = {1: '#00ffff', 2: '#ff00ff', 3: '#ffff00'}
    
    # Chạy hoạt họa đồ thị 3D liên tục (20 khung hình/giây)
    ani = animation.FuncAnimation(fig, animate, interval=50, blit=False, save_count=50)
    
    plt.show()

if __name__ == "__main__":
    run_app()
