#include <Wire.h>
#include <esp_now.h>
#include <WiFi.h>
#include <ArduinoJson.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>
#include <Adafruit_MPU6050.h>

// MAC del ESP32 receptor — cámbiala por la real
// Para obtenerla: sube un sketch que haga Serial.println(WiFi.macAddress())
uint8_t MAC_RECEPTOR[] = {0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF};

#define SEALEVELPRESSURE_HPA (1013.25)
#define INTERVALO_MS 50

Adafruit_BME280 bme;
Adafruit_MPU6050 mpu;

// Struct que se envía por ESP-NOW (más eficiente que JSON)
typedef struct {
  uint32_t ts;
  float temp, pres, hum, alt;
  float ax, ay, az;
  float gx, gy, gz;
} Paquete;

Paquete pkt;
esp_now_peer_info_t receptor;
unsigned long ultimoEnvio = 0;

void onSent(const wifi_tx_info_t *info, esp_now_send_status_t status) {
  if (status == ESP_NOW_SEND_SUCCESS) {
    Serial.println("Enviado");
  } else {
    Serial.println("Error de envio");
  }
}

void setup() {
  Serial.begin(115200);
  Wire.begin();

  if (!bme.begin(0x76)) { Serial.println("BME280 no encontrado"); while(1); }
  if (!mpu.begin())      { Serial.println("MPU6050 no encontrado"); while(1); }

  mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
  mpu.setGyroRange(MPU6050_RANGE_500_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  WiFi.mode(WIFI_STA);
  esp_now_init();
  esp_now_register_send_cb(onSent);

  memcpy(receptor.peer_addr, MAC_RECEPTOR, 6);
  receptor.channel = 0;
  receptor.encrypt = false;
  esp_now_add_peer(&receptor);
}

void loop() {
  if (millis() - ultimoEnvio < INTERVALO_MS) return;
  ultimoEnvio = millis();

  // Leer BME280
  pkt.ts   = millis();
  pkt.temp = bme.readTemperature();
  pkt.pres = bme.readPressure() / 100.0F;
  pkt.hum  = bme.readHumidity();
  pkt.alt  = bme.readAltitude(SEALEVELPRESSURE_HPA);

  // Leer MPU6050
  sensors_event_t a, g, t;
  mpu.getEvent(&a, &g, &t);
  pkt.ax = a.acceleration.x;  pkt.ay = a.acceleration.y;  pkt.az = a.acceleration.z;
  pkt.gx = g.gyro.x;          pkt.gy = g.gyro.y;          pkt.gz = g.gyro.z;

  esp_now_send(MAC_RECEPTOR, (uint8_t*)&pkt, sizeof(pkt));
}