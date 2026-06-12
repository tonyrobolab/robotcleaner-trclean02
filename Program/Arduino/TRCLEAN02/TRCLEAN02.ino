//--------------------------------------------------------------------------------
//  File      TRCLEAN02.ino
//
//  Version
//            v0.1  2026.06.10  Tony Kwon
//                Based on MotorControl_PCA9685_Arduino_v0.1_260608
//--------------------------------------------------------------------------------

//--------------------------------------------------------------------------------
//  Configuration
//  
//  Board 
//    1. Arduino AVR Boards - Arduino Uno
//    2. esp8266 - LONIN(WeMos) D1 R1 / LONIN(WEMOS) D1 mini (clone)
//    3. esp32 - ESP32C3 Dev Module
//
//  Communication
//    1. Serial
//    2. Wifi
//    3. BLE
//--------------------------------------------------------------------------------

// Board
#define BOARD_ARDUINO_UNO 1
#define BOARD_WEMOS_D1    2
#define BOARD_ESP32_C3    3
#define BOARD_TYPE        BOARD_ESP32_C3

// Communication
#define COMM_SERIAL       1
#define COMM_WIFI         2
#define COMM_BLE          3
#define COMM_TYPE         COMM_BLE

// - Note -
// BOARD_ESP32_C3 
//   - USB CDC On Boot: "Enabled"
//   - Flash Mode: "DIO"

//--------------------------------------------------------------------------------
//  Debug
//--------------------------------------------------------------------------------
//#define DEBUG

//--------------------------------------------------------------------------------
//  PWM
//--------------------------------------------------------------------------------
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

#define PWM_FREQ 50   
#define PWM_CH_MAX 16

#define PWM_PIN_SDA 8
#define PWM_PIN_SCL 9

#define PWM_SERVOMIN  200 
#define PWM_SERVOMAX  400 

Adafruit_PWMServoDriver pwmDriver = Adafruit_PWMServoDriver(0x40);

void setupPWM() {
#if BOARD_TYPE == BOARD_ESP32_C3
  Wire.begin(PWM_PIN_SDA, PWM_PIN_SCL);
#else
  Wire.begin();
#endif
  
  pwmDriver.begin();
  pwmDriver.setPWMFreq(PWM_FREQ);
  for(int i = 0; i < 16; i++) {
    pwmDriver.setPWM(i, 0, 0);
  }
}

//--------------------------------------------------------------------------------
//  Serial communication
//--------------------------------------------------------------------------------
#define SERIAL_BAUD 115200

void setupSerial() {
  Serial.begin(SERIAL_BAUD);
  //while(!Serial);
  delay(1000);
}

//--------------------------------------------------------------------------------
//  Wifi communication
//--------------------------------------------------------------------------------
#if COMM_TYPE == COMM_WIFI

#if BOARD_TYPE == BOARD_WEMOS_D1
#include <ESP8266WiFi.h>
#elif BOARD_TYPE == BOARD_ESP32_C3
#include <WiFi.h>
#endif

const char* WIFI_SSID = "DLive_F7D6";
const char* WIFI_PASSWORD = "E001C1F7D5";
const int WIFI_PORT = 20000;

IPAddress local_ip(192, 168, 200, 100);
IPAddress gateway(192, 168, 200, 1);
IPAddress subnet(255, 255, 255, 0);
IPAddress dns(8, 8, 8, 8); 

WiFiServer wifiServer(WIFI_PORT);

void setupWifi() {
#if BOARD_TYPE == BOARD_ESP32_C3  
  WiFi.mode(WIFI_STA);
  WiFi.setTxPower(WIFI_POWER_11dBm);
#endif

  if(!WiFi.config(local_ip, gateway, subnet, dns)) {
    Serial.println("STA Failed to configure");
  }

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while(WiFi.status() != WL_CONNECTED){
    delay(500);
    Serial.print(".");
  }  
  Serial.println("");
  Serial.println("WiFi connected");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  wifiServer.begin();
}
#endif

//--------------------------------------------------------------------------------
//  BLE communication
//--------------------------------------------------------------------------------
#if COMM_TYPE == COMM_BLE

#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>
#include <queue>
std::queue<uint8_t> dataQueue;

#define DEVICE_NAME         "TRCLEAN02"
#define SERVICE_UUID        "9f637e1b-959a-4a52-96c1-cb858aa47d0c"
#define CHARACTERISTIC_UUID "dafbefbf-374b-45df-b829-1bea143c453b"

class MyServerCallbacks: public BLEServerCallbacks {
    void onConnect(BLEServer* pServer) {
      Serial.println("Client connected");
    };

    void onDisconnect(BLEServer* pServer) {
      Serial.println("Client disconnected");
      pServer->startAdvertising(); 
    }
};

class MyCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *pCharacteristic) {
    String value = pCharacteristic->getValue();
    for(int i = 0; i < value.length(); i++) {
        dataQueue.push((uint8_t)value[i]);
    }    
  }
};

void setupBLE() {
  BLEDevice::init(DEVICE_NAME); 
  BLEDevice::setMTU(512);

  // Set Server and Callbacks
  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new MyServerCallbacks()); 

  // Set Service adn Characteristic
  BLEService *pService = pServer->createService(SERVICE_UUID);
  BLECharacteristic *pCharacteristic = pService->createCharacteristic(
    CHARACTERISTIC_UUID,
    BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_WRITE);
  pCharacteristic->setCallbacks(new MyCallbacks());
  pService->start();

  // Set Advertising
  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);

  BLEDevice::startAdvertising();
  Serial.println(DEVICE_NAME);
  Serial.println("Wait...");
}
#endif

//--------------------------------------------------------------------------------
//  RX state process
//--------------------------------------------------------------------------------
#define RX_STATE_START  0
#define RX_STATE_COUNT  1
#define RX_STATE_DATA   2

int rxState = RX_STATE_START;
int rxMotorCnt;
int rxDataCnt;
byte rxData[256];
byte rxDataPre = 0x00;
bool rxDataDone = false;

void processRxState(byte data) {
#ifdef DEBUG
  Serial.println(data);
#endif

  // 'Start' state  
  if(rxState == RX_STATE_START) {
    if(rxDataDone == true) {
      rxDataPre = 0x00;
      rxDataDone = false;
    }
    if(rxDataPre == 0xFF && data == 0xFF) {
      rxState = RX_STATE_COUNT;              
    }

  // 'Count' state
  } else if(rxState == RX_STATE_COUNT) {
    if(data == 0xFF || data == 0x00) {
      rxState = RX_STATE_START;
    } else {
      rxMotorCnt = data;
      rxDataCnt = 0;
      rxState = RX_STATE_DATA;      
    }
 
  // 'Data' state
  } else if(rxState == RX_STATE_DATA) {
    if(rxDataPre == 0xFF && data == 0xFF) {
      rxState = RX_STATE_COUNT;      
    } else {      
      rxData[rxDataCnt] = data;
      rxDataCnt++;
      if((rxMotorCnt * 3) <= rxDataCnt) {
        for(int i = 0; i < rxMotorCnt; i++) {
          int motorIndex = rxData[i * 3];
          int motorTick = (((int)rxData[(i * 3) + 1]) << 8) + rxData[(i * 3) + 2];
          if(0 <= motorIndex && motorIndex < 16) {
            pwmDriver.setPWM(motorIndex, 0, motorTick);
#ifdef DEBUG
        Serial.print("Index:");
        Serial.print(motorIndex);
        Serial.print(", Tick");
        Serial.println(motorTick);
#endif 
          } else {
            // Do nothing
          }
        }
        rxDataDone = true;
        rxState = RX_STATE_START;
      }
    }

  // Else
  } else {
    rxState = RX_STATE_START;
     
  }

  rxDataPre = data;
}

//--------------------------------------------------------------------------------
//  Setup
//--------------------------------------------------------------------------------
void setup() {
  setupSerial();
  setupPWM();

#if COMM_TYPE == COMM_WIFI
  setupWifi();
#endif

#if COMM_TYPE == COMM_BLE
  setupBLE();
#endif
}

//--------------------------------------------------------------------------------
//  Loop
//--------------------------------------------------------------------------------
#if COMM_TYPE == COMM_SERIAL  
void loop() {
  while(0 < Serial.available()) {
    byte data = Serial.read();
    processRxState(data);
  }
}
#endif

#if COMM_TYPE == COMM_WIFI
void loop() {
  WiFiClient client = wifiServer.available();
  if(client) {
    Serial.println("Client connected");
    while(client.connected()) {
      while(0 < client.available()) {
        byte data = client.read();
        processRxState(data);
      }
    }
    client.stop();
    Serial.println("\nClient disconnected");
  }
}
#endif

#if COMM_TYPE == COMM_BLE
void loop() {
  while(!dataQueue.empty()) {
    uint8_t data = dataQueue.front();
    processRxState(data);
    dataQueue.pop();
  }
}
#endif
