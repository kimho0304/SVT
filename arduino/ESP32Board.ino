// ESP32 + ILI9341(320x240) : Wi-Fi로 흑백 프레임을 받아 출력
#include <WiFi.h>
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ILI9341.h>
#include "secrets.h"   // WIFI_SSID, WIFI_PASS

// ---------- 설정 ----------
const int PIN_CS  = 5;
const int PIN_DC  = 16;   // 보드 표기 RX2
const int PIN_RST = 17;   // 보드 표기 TX2
const int PIN_LED = 4;    // LED를 3V3에 연결했다면 그대로 둬도 됨
const int PIN_POT = 34;   // B10K를 D34에 연결하면 34로 변경, 없으면 -1

const uint16_t PORT = 5000;
const int W = 320;
const int H = 240;
const int BUF_SIZE = W * H / 8;                // 9600바이트
const unsigned long FRAME_TIMEOUT_MS = 5000;

// ---------- 전역 ----------
Adafruit_ILI9341 tft(PIN_CS, PIN_DC, PIN_RST);
WiFiServer server(PORT);
WiFiClient client;
uint8_t buf[BUF_SIZE];

// 한 프레임을 끝까지 받는다. 연결이 끊기거나 너무 오래 걸리면 false
bool receiveFrame() {
  int got = 0;
  unsigned long start = millis();
  while (got < BUF_SIZE) {
    int n = client.available() > 0 ? client.read(buf + got, BUF_SIZE - got) : 0;
    if (n > 0) {
      got += n;
    } else {
      if (!client.connected()) return false;
      if (millis() - start > FRAME_TIMEOUT_MS) return false;
      delay(1);
    }
  }
  return true;
}

// 1비트 흑백 버퍼를 16비트 색으로 바꿔 한 줄씩 전송
void showFrame() {
  static uint16_t line[W];
  tft.startWrite();
  tft.setAddrWindow(0, 0, W, H);
  for (int y = 0; y < H; y++) {
    const uint8_t* row = buf + y * (W / 8);
    for (int x = 0; x < W; x++) {
      bool on = row[x / 8] & (0x80 >> (x % 8));
      line[x] = on ? ILI9341_WHITE : ILI9341_BLACK;
    }
    tft.writePixels(line, W);
  }
  tft.endWrite();
}

int readThreshold() {
  if (PIN_POT < 0) return 127;
  return analogRead(PIN_POT) / 16;             // 0~4095 -> 0~255
}

void showMessage(const String& msg) {
  tft.fillScreen(ILI9341_BLACK);
  tft.setTextColor(ILI9341_WHITE);
  tft.setTextSize(2);
  tft.setCursor(10, 10);
  tft.print(msg);
}

void setup() {
  Serial.begin(115200);                        // 디버깅 메시지용

  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, HIGH);

  tft.begin(40000000);
  tft.setRotation(1);                          // 가로 320x240
  showMessage("WiFi connecting...");

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  WiFi.setSleep(false);                        // 지연 줄이기

  server.begin();
  Serial.println();
  Serial.print("IP: ");
  Serial.println(WiFi.localIP());
  showMessage("IP: " + WiFi.localIP().toString());
}

void loop() {
  if (!client.connected()) {
    client.stop();
    client = server.accept();
    if (client) {
      client.setNoDelay(true);
      Serial.println("client connected");
    } else {
      delay(10);
    }
    return;
  }

  // 준비 신호와 임계값을 한 줄로 전송. 예: "Th127\n"
  client.print("Th" + String(readThreshold()) + "\n");

  if (receiveFrame()) {
    showFrame();
  } else {
    Serial.println("client disconnected");
    client.stop();
  }
}