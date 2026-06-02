#include <esp_now.h>
#include <WiFi.h>
#include <ArduinoJson.h>

typedef struct {
  uint32_t ts;
  float temp, pres, hum, alt;
  float ax, ay, az;
  float gx, gy, gz;
} Paquete;

void onRecibido(const esp_now_recv_info_t *info, const uint8_t *data, int len) {
  if (len != sizeof(Paquete)) return;

  Paquete pkt;
  memcpy(&pkt, data, sizeof(pkt));

  StaticJsonDocument<256> doc;
  doc["ts"]   = pkt.ts;
  doc["temp"] = serialized(String(pkt.temp, 2));
  doc["pres"] = serialized(String(pkt.pres, 2));
  doc["hum"]  = serialized(String(pkt.hum,  2));
  doc["alt"]  = serialized(String(pkt.alt,  2));
  doc["ax"]   = serialized(String(pkt.ax,   3));
  doc["ay"]   = serialized(String(pkt.ay,   3));
  doc["az"]   = serialized(String(pkt.az,   3));
  doc["gx"]   = serialized(String(pkt.gx,   3));
  doc["gy"]   = serialized(String(pkt.gy,   3));
  doc["gz"]   = serialized(String(pkt.gz,   3));

  // Una línea JSON por paquete — el listener de Python la parsea fácil
  serializeJson(doc, Serial);
  Serial.println();
}

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
  esp_now_init();
  esp_now_register_recv_cb(onRecibido);

  // Imprime tu MAC para configurar el transmisor
  Serial.print("MAC receptor: ");
  Serial.println(WiFi.macAddress());
}

void loop() {}