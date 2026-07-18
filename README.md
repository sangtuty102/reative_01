# mmWave Radar Target Tracker & Geofencing Alert System

Dự án này là mã nguồn mẫu (Starter Template) giúp sếp kết nối cảm biến sóng milimét **HLK-LD2450** với vi điều khiển **ESP32** để theo dõi tọa độ di chuyển của tối đa 3 vật thể trong phòng và đưa ra cảnh báo xâm nhập vùng cấm (Geofencing) thời gian thực.

---

## 📌 Nguyên lý hoạt động
1. **ESP32 (Collector):** Giao tiếp UART với cảm biến radar **HLK-LD2450** ở tốc độ cao (Baudrate 256000). Mạch sẽ bắt các gói nhị phân thô gửi về liên tục từ cảm biến, bóc tách theo giao thức Hi-Link để lấy tọa độ X (ngang), Y (khoảng cách), tốc độ của 3 vật thể. Sau đó đẩy lên máy tính qua cổng Serial USB dưới dạng văn bản CSV: `RADAR,id,x,y,speed,res`.
2. **Python Processor (Radar UI):**
   - Đọc cổng Serial từ ESP32.
   - Vẽ giao diện Lưới quét Radar 2D (phong cách quân sự) với phạm vi góc quét rộng phía trước.
   - Vẽ một **Vùng cấm màu đỏ (Restricted Geofence Zone)**.
   - Khi có bất kỳ vật thể nào di chuyển vào vùng cấm này, chương trình sẽ tự động kích hoạt **Báo động nhấp nháy đỏ** và **Phát âm thanh còi hú**.

---

## 🔌 Hướng dẫn kết nối phần cứng (Wiring)

| Chân cảm biến HLK-LD2450 | Chân mạch ESP32 | Mô tả |
| :--- | :--- | :--- |
| **VCC** | **5V (hoặc VIN)** | Cấp nguồn cho Radar |
| **GND** | **GND** | Chân đất chung |
| **TX** | **GPIO 16 (RX2)** | Cảm biến phát dữ liệu -> ESP32 hứng |
| **RX** | **GPIO 17 (TX2)** | ESP32 gửi lệnh điều khiển -> Cảm biến nhận |

> [!WARNING]
> Cảm biến LD2450 mặc định truyền dữ liệu ở tốc độ rất cao (256,000 bps). Sếp bắt buộc phải đấu nối vào cổng **Hardware UART2** của ESP32 (chân GPIO 16 và 17) như sơ đồ trên. Tuyệt đối **không** dùng thư viện SoftwareSerial vì sẽ bị mất mát gói tin hoặc tràn bộ nhớ đệm!

---

## 🚀 Cách cài đặt & Chạy chương trình

### Bước 1: Nạp Code Firmware cho ESP32
1. Kết nối mạch ESP32 với máy tính bằng cáp USB.
2. Mở Arduino IDE, mở file [esp32_radar_collector.ino](file:///E:/reative_01/esp32_firmware/esp32_radar_collector.ino) nằm trong thư mục `esp32_firmware`.
3. Chọn đúng loại Board ESP32 sếp đang có và chọn cổng Port USB tương ứng.
4. Nhấn **Upload** để nạp code.

### Bước 2: Cài đặt thư viện Python trên Máy tính
1. Mở Terminal (PowerShell hoặc CMD), di chuyển vào thư mục `python_processor`:
   ```bash
   cd python_processor
   ```
2. Cài đặt các thư viện phụ thuộc bằng lệnh:
   ```bash
   pip install -r requirements.txt
   ```

### Bước 3: Chạy phần mềm quét Radar
1. Gõ lệnh khởi động:
   ```bash
   python processor.py
   ```
2. Nhập tên cổng COM nối với ESP32 (ví dụ: `COM3`, `COM4`...) rồi nhấn Enter.
3. Nếu không cắm thiết bị, sếp chỉ cần **nhấn Enter trực tiếp** để chạy ở **Chế độ mô phỏng (Simulation Mode)**.

---

## 🎮 Hướng dẫn test nhanh trong Chế độ mô phỏng (Simulation)
Khi lưới Radar 2D màu đen hiện ra:
*   Mặc định sẽ có 1 chấm tròn xanh tự động di chuyển ngẫu nhiên trong phòng làm mẫu.
*   Sếp có thể **Click chuột trái trực tiếp lên các điểm trên màn hình Radar** để tự tạo thêm các vật thể chuyển động ảo khác (Hỗ trợ theo dõi tối đa cùng lúc 3 vật thể).
*   Hãy thử tạo vật thể gần khu vực hình chữ nhật màu đỏ (Vùng cấm). Khi vật thể đi xuyên qua vùng đỏ này:
    *   Thanh trạng thái phía trên sẽ chuyển sang báo động đỏ chói: `🚨 MOTION INTRUSION DETECTED 🚨`.
    *   Máy tính sẽ phát ra tiếng **còi hú bíp bíp** cảnh báo liên tục.
*   Ấn **Dấu cách (Spacebar)** trên bàn phím để xóa sạch toàn bộ các vật thể ảo trên màn hình và đưa hệ thống về trạng thái tĩnh lặng.
