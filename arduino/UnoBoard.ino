#include <stdio.h>
#include <string.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 display(128, 64, &Wire, -1);
int REG;
uint8_t* buf;
const int BUF_SIZE = 1024;
const unsigned long BAUD_RATE = 1000000;

int searchReg(){
  Serial.begin(BAUD_RATE);
  Wire.begin();
  Serial.println("scan start.");
  for(byte addr = 1; addr <127; addr++){
    Wire.beginTransmission(addr);
    if(Wire.endTransmission() == 0){
      Serial.print("found: 0x");
      Serial.println(addr, HEX);
      return addr;
    }
  }
  Serial.println("registry not found.");
  return -1;
}

void setup() {
  const int REG = searchReg();
  if(REG == -1){
    Serial.print("faild to set the registry.");
    while(true);
  }
  if(!display.begin(SSD1306_SWITCHCAPVCC, REG)){
    Serial.print("failed to set.");
    while(true);
  }
  Serial.print("Success to set");
  
  buf = display.getBuffer();

  display.clearDisplay();
  /*display.drawRect(0, 0, 128, 64, SSD1306_WHITE);

  display.setTextSize(3);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print("Hi!");
  display.display();*/
}

void loop() {
  //Serial.write('R');
  Serial.print("Th");
  Serial.println(analogRead(A0)/4);
  size_t r = Serial.readBytes(buf, BUF_SIZE);
  Serial.print("read: ");
  Serial.println(r);
  if(r == 1024)
    display.display();
}
