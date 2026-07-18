import sys
import time
import math
import random
import numpy as np
from scipy.signal import butter, lfilter

# Khởi tạo tùy biến giao diện để không bị treo trên một số HĐH
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# Cố gắng import thư viện Serial (pyserial)
try:
    import serial
except ImportError:
    print("[WARNING] Chưa cài đặt thư viện 'pyserial'. Chế độ kết nối phần cứng sẽ không khả dụng.")
    print("Vui lòng chạy lệnh: pip install pyserial")

# ===========================================================================
# 1. THUẬT TOÁN BỘ LỌC SỐ (BUTTERWORTH FILTER)
# ===========================================================================
def butter_bandpass(lowcut, highcut, fs, order=5):
    """Tạo các hệ số cho bộ lọc dải thông (Bandpass)"""
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype='band')
    return b, a

def butter_bandpass_filter(data, lowcut, highcut, fs, order=5):
    """Áp bộ lọc lên chuỗi tín hiệu"""
    b, a = butter_bandpass(lowcut, highcut, fs, order=order)
    y = lfilter(b, a, data)
    return y

# ===========================================================================
# 2. LỚP XỬ LÝ TÍN HIỆU CSI (CSI PROCESSOR)
# ===========================================================================
class CSIProcessor:
    def __init__(self, port=None, baudrate=115200):
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.is_simulating = False
        
        # Buffer lưu trữ biên độ phục vụ đồ thị
        self.history_len = 200
        self.raw_history = [20.0] * self.history_len
        self.filtered_history = [0.0] * self.history_len
        
        # Tần số lấy mẫu giả định (Hz)
        self.fs = 20.0
        
        # Trạng thái giả lập chuyển động
        self.simulated_movement = False
        self.movement_time = 0
        
        if port == 'SIMULATE' or port is None:
            self.is_simulating = True
            print("[INFO] Đang chạy ở chế độ MÔ PHỎNG (Simulation Mode).")
            print("[TIP] Ấn nút 'Space' (Dấu cách) trên cửa sổ đồ thị để giả lập có người chuyển động qua!")
        else:
            try:
                self.serial_conn = serial.Serial(port, baudrate, timeout=1)
                print(f"[SUCCESS] Đã kết nối thành công với ESP32 qua cổng {port}")
            except Exception as e:
                print(f"[ERROR] Không thể kết nối với cổng {port}: {e}")
                print("[INFO] Tự động chuyển đổi sang chế độ MÔ PHỎNG.")
                self.is_simulating = True
                print("[TIP] Ấn nút 'Space' (Dấu cách) trên cửa sổ đồ thị để giả lập có người chuyển động qua!")

    def trigger_simulated_motion(self):
        """Kích hoạt mô phỏng chuyển động trong 3 giây"""
        self.simulated_movement = True
        self.movement_time = time.time()
        print("[EVENT] >>> Đang mô phỏng chuyển động qua Anten WiFi...")

    def read_csi_amplitude(self):
        """Đọc và tính toán biên độ trung bình sóng WiFi CSI"""
        if self.is_simulating:
            # Kiểm tra thời gian mô phỏng chuyển động
            if self.simulated_movement and (time.time() - self.movement_time > 3.0):
                self.simulated_movement = False
                print("[EVENT] >>> Hết chuyển động. Tín hiệu ổn định trở lại.")
                
            base_noise = random.normalvariate(0, 0.15)
            
            # Nếu đang có chuyển động, tạo dao động mạnh tần số 1.5Hz
            if self.simulated_movement:
                motion_wave = math.sin(time.time() * 2 * math.pi * 1.5) * 4.0
                simulated_val = 20.0 + base_noise + motion_wave
            else:
                # Dao động nhẹ tự nhiên của môi trường tĩnh
                simulated_val = 20.0 + base_noise + math.sin(time.time() * 0.2) * 0.3
                
            time.sleep(1.0 / self.fs) # Sleep đúng chu kỳ tần số lấy mẫu (20Hz)
            return simulated_val

        try:
            if self.serial_conn and self.serial_conn.in_waiting:
                line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
                if line.startswith("CSI_DATA"):
                    parts = line.split(',')
                    # Format: CSI_DATA, MAC, RSSI, NoiseFloor, Rate, SigMode, MCS, Len, I0, Q0, I1, Q1...
                    csi_len = int(parts[7])
                    csi_raw = [int(x) for x in parts[8:]]
                    
                    # Tính biên độ từng subcarrier: A = sqrt(I^2 + Q^2)
                    amplitudes = []
                    for i in range(0, len(csi_raw) - 1, 2):
                        i_val = csi_raw[i]
                        q_val = csi_raw[i+1]
                        amp = math.sqrt(i_val**2 + q_val**2)
                        amplitudes.append(amp)
                    
                    if amplitudes:
                        return float(np.mean(amplitudes))
        except Exception as e:
            pass
        return None

    def update(self):
        """Cập nhật dữ liệu mới vào lịch sử tín hiệu"""
        amp = self.read_csi_amplitude()
        if amp is not None:
            self.raw_history.pop(0)
            self.raw_history.append(amp)
            
            # Áp dụng bộ lọc dải thông (Bandpass Butterworth Filter)
            # Dải tần số 0.5Hz đến 3.0Hz là dải tần chuyển động phổ biến của cơ thể người
            try:
                filtered_data = butter_bandpass_filter(
                    self.raw_history, 
                    lowcut=0.5, 
                    highcut=3.0, 
                    fs=self.fs, 
                    order=3
                )
                self.filtered_history.pop(0)
                self.filtered_history.append(filtered_data[-1])
            except Exception as e:
                self.filtered_history.pop(0)
                self.filtered_history.append(0.0)

# ===========================================================================
# 3. GIAO DIỆN HIỂN THỊ REAL-TIME (MATPLOTLIB)
# ===========================================================================
def run_app():
    print("=========================================================")
    print("        WIFI CSI MOTION DETECTION PROCESSOR              ")
    print("=========================================================")
    
    port_input = input("Nhập cổng COM của ESP32 (Ví dụ: COM3, COM4) hoặc ấn Enter để chạy MÔ PHỎNG: ").strip()
    if not port_input:
        port_input = "SIMULATE"
        
    processor = CSIProcessor(port=port_input)
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))
    fig.canvas.manager.set_window_title('WiFi CSI Real-time Processor')
    fig.suptitle("WiFi CSI Sensing - Real-time Motion Detection", fontsize=14, fontweight='bold')
    
    # 1. Đồ thị tín hiệu biên độ thô
    ax1.set_title("CSI Raw Average Amplitude (Biên độ tín hiệu gốc)")
    line_raw, = ax1.plot(processor.raw_history, color='blue', label='Raw Signal')
    ax1.set_ylim(10, 30)
    ax1.set_ylabel("Amplitude")
    ax1.grid(True, linestyle='--', alpha=0.5)
    
    # 2. Đồ thị sau khi lọc lọc nhiễu (Dấu hiệu chuyển động)
    ax2.set_title("Filtered Signal (Biên độ sau lọc - Phát hiện chuyển động)")
    line_filtered, = ax2.plot(processor.filtered_history, color='red', label='Motion Intensity')
    ax2.set_ylim(-3, 3)
    ax2.set_ylabel("Activity Level")
    ax2.set_xlabel("Time (Samples)")
    ax2.grid(True, linestyle='--', alpha=0.5)
    
    # Hàm lắng nghe sự kiện phím ấn (Bấm Spacebar để kích hoạt chuyển động)
    def on_press(event):
        if event.key == ' ':
            processor.trigger_simulated_motion()

    fig.canvas.mpl_connect('key_press_event', on_press)
    
    # Hàm cập nhật khung hình của đồ thị
    def animate(frame):
        processor.update()
        line_raw.set_ydata(processor.raw_history)
        line_filtered.set_ydata(processor.filtered_history)
        
        # Tự động scale trục Y đồ thị gốc nếu vượt ngưỡng
        current_max = max(processor.raw_history)
        current_min = min(processor.raw_history)
        if current_max > ax1.get_ylim()[1] or current_min < ax1.get_ylim()[0]:
            ax1.set_ylim(max(0, current_min - 2), current_max + 2)
            
        return line_raw, line_filtered

    # Thiết lập bộ hoạt họa animation của matplotlib
    ani = animation.FuncAnimation(fig, animate, interval=50, save_count=100)
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    run_app()
