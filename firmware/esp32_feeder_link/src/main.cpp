// Kibbly feeder link for the ESP32-CAM (AI Thinker board): the camera half of the feeder.
//
// When the STM32 sees an animal at the bowl it sends PHOTO,<meal dog>. This program takes a
// photo, sends it to the AI server (POST /recognize) and answers with one line, for example
// DOG,biscuit,81,serve. The full message list is in README.md.
//
// Commands arrive on two ports, and the answer goes back to the port that asked:
//   Serial2 (IO14 RX, IO15 TX)  the STM32, circuit 5
//   Serial  (U0R, U0T)          the DevKit USB port, to test from a laptop without the STM32
//
// HTTP on port 80:
//   /status, /capture       same as the camera test program, so the ai_v2 tools keep working
//   /check?meal=biscuit     runs one full check and shows the line the STM32 would get
//   /server?addr=IP:8000    sets the AI server address, remembered after a restart

#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <HTTPClient.h>
#include <Preferences.h>
#include "esp_camera.h"
#include "secrets.h"

// AI Thinker ESP32-CAM pin map
#define PWDN_GPIO_NUM 32
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 0
#define SIOD_GPIO_NUM 26
#define SIOC_GPIO_NUM 27
#define Y9_GPIO_NUM 35
#define Y8_GPIO_NUM 34
#define Y7_GPIO_NUM 39
#define Y6_GPIO_NUM 36
#define Y5_GPIO_NUM 21
#define Y4_GPIO_NUM 19
#define Y3_GPIO_NUM 18
#define Y2_GPIO_NUM 5
#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM 23
#define PCLK_GPIO_NUM 22
#define FLASH_LED_PIN 4

#define LINK_RX_PIN 14   // from STM32 PC6 (TX), through 1 kohm
#define LINK_TX_PIN 15   // to STM32 PC7 (RX)
#define LINK_BAUD 115200
#define RED_LED_PIN 33   // small red LED on the back, lit while a check runs (on when LOW)

WebServer server(80);
Preferences prefs;
bool cameraOk = false;
String aiServer = AI_SERVER;  // host:port of the AI server
String usbBuffer, linkBuffer;

struct CheckResult {
  String line;     // what the STM32 gets
  String aiJson;   // the AI server reply, or empty
  int http = 0;    // HTTP status, 0 if never sent
  unsigned long ms = 0;
};

// tiny JSON readers (the AI reply has a fixed shape, see docs/esp32_server_protocol.md)

int valueStart(const String &json, const char *key) {
  String pattern = String("\"") + key + "\":";
  int at = json.indexOf(pattern);
  if (at < 0) return -1;
  at += pattern.length();
  while (at < (int)json.length() && json[at] == ' ') at++;
  return at;
}

String jsonText(const String &json, const char *key) {  // empty when missing or null
  int at = valueStart(json, key);
  if (at < 0 || json[at] != '"') return "";
  int end = json.indexOf('"', at + 1);
  return end < 0 ? "" : json.substring(at + 1, end);
}

float jsonNumber(const String &json, const char *key) {  // 0 when missing or null
  int at = valueStart(json, key);
  if (at < 0 || json[at] == 'n') return 0;
  return json.substring(at, at + 24).toFloat();
}

// camera

bool startCamera() {
  camera_config_t config = {};
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  config.frame_size = FRAMESIZE_VGA;     // 640 x 480, the size used in the AI evaluation
  config.jpeg_quality = 12;
  config.fb_count = psramFound() ? 2 : 1;
  config.fb_location = psramFound() ? CAMERA_FB_IN_PSRAM : CAMERA_FB_IN_DRAM;
  config.grab_mode = CAMERA_GRAB_LATEST;

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("# Camera start failed, error 0x%x. Check the camera ribbon cable.\n", err);
    return false;
  }
  return true;
}

// one recognition check

CheckResult runCheck(const String &mealDog) {
  CheckResult r;
  unsigned long start = millis();
  r.line = "DOG,error,0,error";
  if (!cameraOk) { r.aiJson = "{\"error\":\"camera not started\"}"; return r; }
  if (WiFi.status() != WL_CONNECTED) { r.aiJson = "{\"error\":\"no WiFi\"}"; return r; }

  camera_fb_t *fb = esp_camera_fb_get();  // drop one frame so the photo is from now
  if (fb) esp_camera_fb_return(fb);
  fb = esp_camera_fb_get();
  if (!fb) { r.aiJson = "{\"error\":\"camera gave no frame\"}"; return r; }

  String url = "http://" + aiServer + "/recognize";
  if (mealDog.length()) url += "?meal_dog=" + mealDog;
  HTTPClient http;
  http.setConnectTimeout(3000);
  http.setTimeout(10000);
  http.begin(url);
  http.addHeader("Content-Type", "image/jpeg");
  http.addHeader("X-Kibbly-Key", FEEDER_KEY);
  r.http = http.POST(fb->buf, fb->len);
  esp_camera_fb_return(fb);
  r.aiJson = r.http > 0 ? http.getString() : "";
  http.end();
  r.ms = millis() - start;
  if (r.http != 200) return r;  // 401 wrong key, 503 no dogs enrolled, below 0 server not reachable

  String classification = jsonText(r.aiJson, "classification");
  String action = jsonText(r.aiJson, "action");
  int percent = (int)roundf(jsonNumber(r.aiJson, "confidence") * 100);
  String who;
  if (classification == "known_dog") who = jsonText(r.aiJson, "dog_id");
  else if (classification == "unknown_dog") who = "unknown";
  else { who = "none"; percent = 0; }
  if (!who.length()) who = "unknown";
  if (!action.length()) action = "nothing";
  r.line = "DOG," + who + "," + String(percent) + "," + action;
  return r;
}

void setServer(const String &addr) {
  aiServer = addr;
  prefs.putString("server", addr);
  Serial.printf("# AI server set to %s\n", addr.c_str());
}

// text commands (STM32 or USB)

void handleLine(String line, Stream &port) {
  line.trim();
  if (!line.length()) return;
  String command = line, argument = "";
  int comma = line.indexOf(',');
  if (comma >= 0) {
    command = line.substring(0, comma);
    argument = line.substring(comma + 1);
    argument.trim();
  }
  command.toUpperCase();
  bool fromUsb = (&port == &Serial);

  if (command == "OK" || command == "ERR") return;  // the STM32 confirming our answer
  if (command == "PING") { port.println("OK"); return; }
  if (command == "PHOTO") {
    port.println("OK");
    digitalWrite(RED_LED_PIN, LOW);
    CheckResult r = runCheck(argument);
    digitalWrite(RED_LED_PIN, HIGH);
    port.println(r.line);
    Serial.printf("# %s PHOTO,%s -> %s in %lu ms (AI server %s, http %d)\n", fromUsb ? "usb" : "stm32",
                  argument.c_str(), r.line.c_str(), r.ms, aiServer.c_str(), r.http);
    if (r.http != 200) Serial.printf("# AI reply: %s\n", r.aiJson.c_str());
    return;
  }
  if (command == "SERVER" && argument.length()) { setServer(argument); port.println("OK"); return; }
  if (command == "STATUS") {
    port.printf("INFO,ip %s,server %s,signal %d dBm,camera %s\n", WiFi.localIP().toString().c_str(),
                aiServer.c_str(), WiFi.RSSI(), cameraOk ? "ok" : "failed");
    return;
  }
  port.println("ERR");
}

void pollPort(Stream &port, String &buffer) {
  while (port.available()) {
    char c = (char)port.read();
    if (c == '\n' || c == '\r') {
      if (buffer.length()) {
        String line = buffer;
        buffer = "";
        handleLine(line, port);
      }
    } else if (buffer.length() < 120) {
      buffer += c;
    }
  }
}

// HTTP

void handleRoot() {
  server.send(200, "text/plain",
              "Kibbly feeder link\n"
              "/status               board status as JSON\n"
              "/capture              a JPEG photo (add ?flash=1 for the LED)\n"
              "/check?meal=biscuit   one full check: photo, AI, and the line the STM32 gets\n"
              "/server?addr=IP:8000  set the AI server address\n");
}

void handleStatus() {
  sensor_t *sensor = esp_camera_sensor_get();
  String json = "{";
  json += "\"ip\":\"" + WiFi.localIP().toString() + "\",";
  json += "\"rssi_dbm\":" + String(WiFi.RSSI()) + ",";
  json += "\"frame_size\":\"" + String(sensor && sensor->status.framesize == FRAMESIZE_VGA ? "640x480" : "other") + "\",";
  json += "\"psram\":" + String(psramFound() ? "true" : "false") + ",";
  json += "\"free_heap\":" + String(ESP.getFreeHeap()) + ",";
  json += "\"uptime_s\":" + String(millis() / 1000) + ",";
  json += "\"program\":\"feeder_link\",";
  json += "\"ai_server\":\"" + aiServer + "\"";
  json += "}";
  server.send(200, "application/json", json);
}

void handleCapture() {
  bool flash = server.hasArg("flash") && server.arg("flash") == "1";
  if (flash) {
    digitalWrite(FLASH_LED_PIN, HIGH);
    delay(150);
  }
  camera_fb_t *fb = cameraOk ? esp_camera_fb_get() : nullptr;
  if (flash) digitalWrite(FLASH_LED_PIN, LOW);
  if (!fb) {
    server.send(503, "text/plain", "camera gave no frame");
    return;
  }
  WiFiClient client = server.client();
  server.sendHeader("Cache-Control", "no-store");
  server.setContentLength(fb->len);
  server.send(200, "image/jpeg", "");
  client.write(fb->buf, fb->len);
  esp_camera_fb_return(fb);
}

void handleCheck() {
  String meal = server.hasArg("meal") ? server.arg("meal") : "";
  digitalWrite(RED_LED_PIN, LOW);
  CheckResult r = runCheck(meal);
  digitalWrite(RED_LED_PIN, HIGH);
  Serial.printf("# web PHOTO,%s -> %s in %lu ms (http %d)\n", meal.c_str(), r.line.c_str(), r.ms, r.http);
  String json = "{";
  json += "\"stm32_gets\":\"" + r.line + "\",";
  json += "\"meal_dog\":\"" + meal + "\",";
  json += "\"ms\":" + String(r.ms) + ",";
  json += "\"ai_server\":\"" + aiServer + "\",";
  json += "\"http\":" + String(r.http) + ",";
  json += "\"ai\":" + (r.aiJson.startsWith("{") ? r.aiJson : String("null"));
  json += "}";
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", json);
}

void handleServer() {
  String addr = server.hasArg("addr") ? server.arg("addr") : "";
  addr.trim();
  if (!addr.length() || addr.indexOf(' ') >= 0 || addr.indexOf('/') >= 0) {
    server.send(400, "text/plain", "give addr=IP:PORT, for example /server?addr=172.20.10.6:8000");
    return;
  }
  setServer(addr);
  server.send(200, "text/plain", "AI server set to " + addr + "\n");
}

// start

void setup() {
  Serial.begin(115200);
  Serial2.begin(LINK_BAUD, SERIAL_8N1, LINK_RX_PIN, LINK_TX_PIN);
  delay(500);
  Serial.println("\nKibbly feeder link starting");
  pinMode(FLASH_LED_PIN, OUTPUT);
  digitalWrite(FLASH_LED_PIN, LOW);
  pinMode(RED_LED_PIN, OUTPUT);
  digitalWrite(RED_LED_PIN, HIGH);

  prefs.begin("kibbly", false);
  aiServer = prefs.getString("server", AI_SERVER);

  cameraOk = startCamera();
  if (cameraOk) Serial.println("Camera ready (640 x 480 JPEG)");

  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  WiFi.setScanMethod(WIFI_ALL_CHANNEL_SCAN);
  WiFi.setSortMethod(WIFI_CONNECT_AP_BY_SIGNAL);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.printf("Joining WiFi \"%s\"", WIFI_SSID);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 20000) {
    delay(500);
    Serial.print(".");
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\nWiFi connected, signal %d dBm\n", WiFi.RSSI());
  } else {
    // Keep running: the STM32 still gets answers (DOG,error) and can feed offline; WiFi retries by itself.
    Serial.println("\nWiFi not connected yet: check the name and password in secrets.h. Retrying in the background.");
  }

  server.on("/", handleRoot);
  server.on("/status", handleStatus);
  server.on("/capture", handleCapture);
  server.on("/check", handleCheck);
  server.on("/server", handleServer);
  server.begin();
  Serial.printf("Ready. Camera %s, AI server %s. Test: http://%s/check?meal=biscuit\n",
                WiFi.localIP().toString().c_str(), aiServer.c_str(), WiFi.localIP().toString().c_str());
}

void loop() {
  server.handleClient();
  pollPort(Serial2, linkBuffer);
  pollPort(Serial, usbBuffer);
}
