/*
 * Arduino Nano Code for ASL Recognition System
 * Reads 5 flex sensors + MPU6050 IMU
 * Sends data via USB Serial to Raspberry Pi
 */

#include <Wire.h>
#include <MPU6050.h>

// MPU6050 sensor
MPU6050 mpu;

// Flex sensor pins (analog)
const int flexPins[5] = {A0, A1, A2, A3, A6};

// Calibration values (adjust based on your sensors)
const int flexMin[5] = {200, 200, 200, 200, 200};  // Straight position
const int flexMax[5] = {800, 800, 800, 800, 800};  // Bent position

void setup() {
  Serial.begin(115200);
  
  // Initialize I2C and MPU6050
  Wire.begin();
  mpu.initialize();
  
  // Check MPU6050 connection
  if (mpu.testConnection()) {
    Serial.println("MPU6050 connected successfully");
  } else {
    Serial.println("MPU6050 connection failed");
  }
  
  // Set MPU6050 range
  mpu.setFullScaleGyroRange(MPU6050_GYRO_FS_250);
  mpu.setFullScaleAccelRange(MPU6050_ACCEL_FS_2);
  
  delay(1000);
}

void loop() {
  // Read flex sensors
  float flexValues[5];
  for (int i = 0; i < 5; i++) {
    int rawValue = analogRead(flexPins[i]);
    // Normalize to 0-1 range
    flexValues[i] = (float)(rawValue - flexMin[i]) / (flexMax[i] - flexMin[i]);
    flexValues[i] = constrain(flexValues[i], 0.0, 1.0);
  }
  
  // Read MPU6050
  int16_t ax, ay, az;
  int16_t gx, gy, gz;
  
  mpu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);
  
  // Convert to g's and degrees/sec
  float accelX = ax / 16384.0;  // ±2g range
  float accelY = ay / 16384.0;
  float accelZ = az / 16384.0;
  
  float gyroX = gx / 131.0;     // ±250°/s range
  float gyroY = gy / 131.0;
  float gyroZ = gz / 131.0;
  
  // Send data as CSV: flex1,flex2,flex3,flex4,flex5,ax,ay,az,gx,gy,gz
  Serial.print(flexValues[0], 3); Serial.print(",");
  Serial.print(flexValues[1], 3); Serial.print(",");
  Serial.print(flexValues[2], 3); Serial.print(",");
  Serial.print(flexValues[3], 3); Serial.print(",");
  Serial.print(flexValues[4], 3); Serial.print(",");
  Serial.print(accelX, 3); Serial.print(",");
  Serial.print(accelY, 3); Serial.print(",");
  Serial.print(accelZ, 3); Serial.print(",");
  Serial.print(gyroX, 3); Serial.print(",");
  Serial.print(gyroY, 3); Serial.print(",");
  Serial.println(gyroZ, 3);
  
  delay(50);  // 20Hz sampling rate
}

/*
 * Wiring:
 * 
 * Flex Sensors:
 * - Flex1 -> A0 (with 10kΩ pull-down resistor)
 * - Flex2 -> A1 (with 10kΩ pull-down resistor)
 * - Flex3 -> A2 (with 10kΩ pull-down resistor)
 * - Flex4 -> A3 (with 10kΩ pull-down resistor)
 * - Flex5 -> A6 (with 10kΩ pull-down resistor)
 * 
 * MPU6050:
 * - VCC -> 3.3V
 * - GND -> GND
 * - SDA -> A4
 * - SCL -> A5
 * 
 * Note: Install MPU6050 library in Arduino IDE
 * Library Manager -> Search "MPU6050" -> Install "MPU6050 by Electronic Cats"
 */