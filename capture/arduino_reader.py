import serial
import json
import time

class ArduinoReader:
    def __init__(self, port='/dev/ttyUSB0', baudrate=115200):
        self.ser = serial.Serial(port, baudrate, timeout=1)
        time.sleep(2)  # Arduino reset delay
        
    def read_sensors(self):
        """Read flex sensors + MPU data from Arduino"""
        try:
            line = self.ser.readline().decode('utf-8').strip()
            if line:
                # Expected format: "flex1,flex2,flex3,flex4,flex5,ax,ay,az,gx,gy,gz"
                values = [float(x) for x in line.split(',')]
                if len(values) == 11:  # 5 flex + 6 MPU
                    return {
                        'flex': values[:5],
                        'accel': values[5:8],
                        'gyro': values[8:11],
                        'timestamp': int(time.time() * 1000)
                    }
        except Exception as e:
            print(f"Arduino read error: {e}")
        return None
    
    def close(self):
        self.ser.close()

if __name__ == "__main__":
    reader = ArduinoReader()
    for i in range(10):
        data = reader.read_sensors()
        if data:
            print(f"Flex: {data['flex']}, Accel: {data['accel']}")
        time.sleep(0.1)
    reader.close()