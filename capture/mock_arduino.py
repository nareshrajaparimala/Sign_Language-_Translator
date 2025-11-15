import time
import random
import math

class ArduinoReader:
    """Mock Arduino reader for Mac development"""
    
    def __init__(self, port=None, baudrate=None):
        print("Mock Arduino Reader initialized (no hardware needed)")
        self.start_time = time.time()
    
    def read_sensors(self):
        """Generate realistic mock sensor data"""
        # Simulate hand movement patterns
        t = time.time() - self.start_time
        
        # Mock flex sensors (0-1 range, simulate finger bending)
        flex_data = []
        for i in range(5):
            # Add some sine wave variation + noise
            base = 0.3 + 0.4 * math.sin(t * 0.5 + i)
            noise = random.uniform(-0.1, 0.1)
            flex_data.append(max(0, min(1, base + noise)))
        
        # Mock accelerometer (-1 to 1 g)
        accel_data = [
            random.uniform(-0.5, 0.5),  # x
            random.uniform(-0.5, 0.5),  # y  
            random.uniform(0.8, 1.2)    # z (gravity)
        ]
        
        # Mock gyroscope (-250 to 250 deg/s)
        gyro_data = [
            random.uniform(-50, 50),    # x
            random.uniform(-50, 50),    # y
            random.uniform(-50, 50)     # z
        ]
        
        return {
            'flex': flex_data,
            'accel': accel_data,
            'gyro': gyro_data,
            'timestamp': int(time.time() * 1000)
        }
    
    def close(self):
        print("Mock Arduino connection closed")

if __name__ == "__main__":
    reader = ArduinoReader()
    for i in range(10):
        data = reader.read_sensors()
        print(f"Flex: {[f'{x:.2f}' for x in data['flex']]}")
        print(f"Accel: {[f'{x:.2f}' for x in data['accel']]}")
        print(f"Gyro: {[f'{x:.2f}' for x in data['gyro']]}")
        print("---")
        time.sleep(0.5)
    reader.close()