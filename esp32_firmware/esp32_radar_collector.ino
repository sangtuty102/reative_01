#include <Arduino.h>

// Định nghĩa chân UART2 cho ESP32 kết nối với LD2450
// LD2450 TX -> ESP32 RXD2 (GPIO 16)
// LD2450 RX -> ESP32 TXD2 (GPIO 17)
#define RXD2 16
#define TXD2 17

void setup() {
    // Khởi động Serial kết nối với PC
    Serial.begin(115200);
    
    // Khởi động Serial2 kết nối với cảm biến LD2450 (Baudrate mặc định của hãng là 256000)
    Serial2.begin(256000, SERIAL_8N1, RXD2, TXD2);
    
    delay(1000);
    Serial.println("=================================================");
    Serial.println("      ESP32 HLK-LD2450 Radar Parser Started     ");
    Serial.println("=================================================");
    Serial.println("Ready to receive target coordinates from radar...");
}

// Hàm phân tích và xuất dữ liệu thô dạng nhị phân thành chuỗi CSV
void parse_and_print_targets(uint8_t *buf) {
    Serial.print("RADAR"); // Tiền tố dòng dữ liệu cho Python nhận diện
    
    // LD2450 hỗ trợ theo dõi tối đa 3 vật thể (Target 1, 2, 3)
    for (int t = 0; t < 3; t++) {
        int offset = 4 + t * 8; // Mỗi target chiếm 8 bytes, bắt đầu từ byte thứ 4
        
        // Đọc giá trị 16-bit (Little-Endian)
        uint16_t x_raw = buf[offset] | (buf[offset + 1] << 8);
        uint16_t y_raw = buf[offset + 2] | (buf[offset + 3] << 8);
        uint16_t speed_raw = buf[offset + 4] | (buf[offset + 5] << 8);
        uint16_t resolution = buf[offset + 6] | (buf[offset + 7] << 8);
        
        // Phân tích bit dấu (Bit 15 là bit dấu)
        int16_t x = x_raw & 0x7FFF;
        if (x_raw & 0x8000) x = -x;
        
        int16_t y = y_raw & 0x7FFF;
        if (y_raw & 0x8000) y = -y;
        
        int16_t speed = speed_raw & 0x7FFF;
        if (speed_raw & 0x8000) speed = -speed;
        
        // Kiểm tra xem target có hợp lệ không (Y > 0)
        if (y > 0) {
            // Định dạng: x (mm), y (mm), speed (cm/s), resolution
            Serial.printf(",%d,%d,%d,%d,%d", t + 1, x, y, speed, resolution);
        } else {
            // Điền 0 nếu không có vật thể thứ t
            Serial.print(",0,0,0,0,0");
        }
    }
    Serial.println();
}

void loop() {
    static uint8_t buf[30]; // Khung dữ liệu của LD2450 dài đúng 30 bytes
    static int idx = 0;
    
    while (Serial2.available()) {
        uint8_t b = Serial2.read();
        
        // Kiểm tra Header của gói tin nhị phân (0xAA 0xFF 0x03 0x00)
        if (idx == 0 && b != 0xAA) continue;
        if (idx == 1 && b != 0xFF) { idx = 0; continue; }
        if (idx == 2 && b != 0x03) { idx = 0; continue; }
        if (idx == 3 && b != 0x00) { idx = 0; continue; }
        
        buf[idx++] = b;
        
        // Khi đã nhận đủ 30 bytes
        if (idx == 30) {
            // Kiểm tra Footer (0x55 0xCC)
            if (buf[28] == 0x55 && buf[29] == 0xCC) {
                parse_and_print_targets(buf);
            }
            idx = 0; // Reset index cho gói tiếp theo
        }
    }
}
