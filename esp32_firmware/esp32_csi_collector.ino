#include "esp_wifi.h"
#include "esp_wifi_types.h"
#include "esp_system.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

// Kênh WiFi để bắt sóng (Nên trùng với kênh của router phát sóng xung quanh)
#define CHANNEL 1

// Callback xử lý khi nhận được gói dữ liệu CSI
void csi_rx_cb(void *ctx, wifi_csi_info_t *info) {
    if (!info || !info->len) {
        return;
    }
    
    // Header nhận diện dòng dữ liệu CSI
    Serial.print("CSI_DATA,");
    
    // In MAC của thiết bị phát gói tin
    for (int i = 0; i < 6; i++) {
        Serial.printf("%02X", info->rx_control.source_addr[i]);
        if (i < 5) Serial.print(":");
    }
    
    // In các thông số truyền tải: RSSI, Noise Floor, Rate, Sig Mode, MCS, Độ dài CSI
    Serial.printf(",%d,%d,%d,%d,%d,%d", 
                  info->rx_control.rssi, 
                  info->rx_control.noise_floor,
                  info->rx_control.rate, 
                  info->rx_control.sig_mode, 
                  info->rx_control.mcs, 
                  info->len);
                  
    // Trích xuất biên độ thực/ảo (I/Q) từ buffer dữ liệu CSI
    int8_t *my_buf = (int8_t *)info->buf;
    for (int i = 0; i < info->len; i++) {
        Serial.printf(",%d", my_buf[i]);
    }
    Serial.println();
}

void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println("=================================================");
    Serial.println("        Starting WiFi CSI Collector...           ");
    Serial.println("=================================================");

    // Khởi tạo card mạng WiFi ở chế độ NULL (Không kết nối)
    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    esp_wifi_init(&cfg);
    esp_wifi_set_storage(WIFI_STORAGE_RAM);
    esp_wifi_set_mode(WIFI_MODE_NULL);
    esp_wifi_start();

    // Bật chế độ lắng nghe gói tin tự do (Promiscuous Mode)
    esp_wifi_set_promiscuous(true);
    esp_wifi_set_channel(CHANNEL, WIFI_SECOND_CHAN_NONE);

    // Kích hoạt tính năng trích xuất CSI
    wifi_csi_config_t csi_config = {
        .enable = true,
        .filter_mask = WIFI_CSI_FILTER_MASK_ALL
    };
    esp_wifi_set_csi(true);
    esp_wifi_set_csi_config(&csi_config);
    
    // Đăng ký hàm callback nhận dữ liệu
    esp_wifi_set_csi_rx_cb(csi_rx_cb, NULL);
    
    Serial.println("[SUCCESS] CSI Collector initialized successfully.");
    Serial.print("Listening on WiFi Channel: ");
    Serial.println(CHANNEL);
}

void loop() {
    // Không xử lý gì trong vòng lặp chính, dữ liệu được kích hoạt nhờ ngắt callback
    delay(1000);
}
