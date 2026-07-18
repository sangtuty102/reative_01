# WiFi CSI Sensing Starter Template

Dự án này là mã nguồn mẫu (Starter Template) giúp sếp kết nối phần cứng ESP32 để thu thập dữ liệu **WiFi Channel State Information (CSI)** và sử dụng mã Python xử lý tín hiệu theo thời gian thực (Real-time).

---

## 📌 Nguyên lý hoạt động
1. **ESP32 (Collector):** Chuyển card mạng WiFi sang chế độ **Promiscuous Mode** (chế độ lắng nghe). Khi nhận được gói tin WiFi, phần cứng ESP32 tự động trích xuất gói dữ liệu CSI (chứa sự thay đổi biên độ/pha của sóng WiFi do tác động môi trường). Dữ liệu này được gửi trực tiếp qua cổng **Serial (USB)** lên máy tính dưới dạng chuỗi CSV.
2. **Python Processor:** Đọc dữ liệu từ cổng Serial, áp dụng thuật toán lọc nhiễu **Butterworth Bandpass Filter** và hiển thị biểu đồ trực quan (Real-time Visualization).

---

## 🛠 Yêu cầu chuẩn bị
### 1. Phần cứng
* **01 hoặc 02 board ESP32** (ESP32 thường hoặc ESP32-S3).
* Dây cáp kết nối micro-USB hoặc Type-C truyền dữ liệu tốt.

### 2. Phần mềm
* **Arduino IDE** (để nạp firmware cho ESP32).
* **Python 3.8+** cài sẵn trên máy tính.

---

## 🚀 Hướng dẫn cài đặt & Chạy thực tế

### Bước 1: Nạp Code cho ESP32
1. Mở Arduino IDE.
2. Cài đặt board ESP32 trong Arduino IDE (vào `Preferences` -> thêm link ESP32 URL và tải gói board qua `Boards Manager`).
3. Mở file [esp32_csi_collector.ino](file:///E:/reative_01/esp32_firmware/esp32_csi_collector.ino) nằm trong thư mục `esp32_firmware`.
4. Chọn đúng Board (ví dụ `ESP32 Dev Module` hoặc `ESP32S3 Dev Module`) và chọn đúng Port USB kết nối.
5. Nhấn **Upload** để nạp code. 
6. Mở **Serial Monitor** (set baudrate là `115200`) sếp sẽ thấy các dòng dữ liệu dạng CSV chạy liên tục.

### Bước 2: Cài đặt Python Processor
1. Di chuyển vào thư mục `python_processor`:
   ```bash
   cd python_processor
   ```
2. Cài đặt các thư viện phụ thuộc:
   ```bash
   pip install -r requirements.txt
   ```

### Bước 3: Chạy ứng dụng vẽ đồ thị chuyển động
1. Đóng Arduino IDE (để giải phóng cổng COM / Serial port).
2. Chạy file Python xử lý dữ liệu:
   ```bash
   python processor.py
   ```
3. Nhập tên cổng COM tương ứng của ESP32 (ví dụ: `COM3` trên Windows hoặc `/dev/ttyUSB0` trên Linux).
4. Đồ thị sẽ hiển thị thời gian thực. Hãy thử vẫy tay hoặc di chuyển xung quanh anten ESP32 để xem biên độ đồ thị dao động cực mạnh.

---

## 📂 Cấu trúc thư mục
* `esp32_firmware/`: Chứa mã nguồn nạp vào vi điều khiển ESP32.
* `python_processor/`: Chứa mã nguồn Python để đọc dữ liệu qua Serial, lọc nhiễu tín hiệu và hiển thị đồ thị Real-time.
