# Running ASL Project on Mac (Development Mode)

## Quick Setup for Mac Testing

### 1. Install Dependencies
```bash
# Install Python dependencies
cd /Users/nareshraja/Desktop/code/P2
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install additional Mac-specific packages
pip install opencv-python  # Full version for Mac
```

### 2. Create Mock Hardware for Testing
```bash
# Create mock data directories
mkdir -p data/images data/sensors data/labels models
```

### 3. Test Components

#### Test Web Interface (without hardware)
```bash
cd web
python3 server.py
# Open: http://localhost:5000
```

#### Test with Mock Data
```bash
# Create sample training data
cd capture
python3 -c "
import cv2, numpy as np, csv, os
os.makedirs('../data/images', exist_ok=True)
os.makedirs('../data/sensors', exist_ok=True)

# Create mock images
for i in range(10):
    img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    cv2.imwrite(f'../data/images/{i}.jpg', img)

# Create mock sensor data
with open('../data/sensors/recordings.csv', 'w') as f:
    writer = csv.writer(f)
    writer.writerow(['timestamp', 'image_path', 'flex1', 'flex2', 'flex3', 'flex4', 'flex5', 'accel_x', 'accel_y', 'accel_z', 'gyro_x', 'gyro_y', 'gyro_z'])
    for i in range(10):
        writer.writerow([i, f'{i}.jpg'] + [np.random.random() for _ in range(11)])
print('Mock data created')
"
```

### 4. Run Training (CPU only)
```bash
cd web
python3 trainer.py
```

## Mac-Specific Modifications

### 1. Update camera_capture.py for Mac webcam
```python
# In capture/camera_capture.py, modify for Mac webcam:
def capture_frame_opencv(self):
    cap = cv2.VideoCapture(0)  # Mac built-in camera
    # Rest remains same
```

### 2. Update arduino_reader.py for Mac serial
```python
# In capture/arduino_reader.py:
def __init__(self, port='/dev/cu.usbserial-*', baudrate=115200):
    # Mac uses /dev/cu.* instead of /dev/ttyUSB*
```

### 3. Mock Arduino Data (for testing without hardware)
```bash
# Create mock_arduino.py for testing
cat > capture/mock_arduino.py << 'EOF'
import time
import random

class ArduinoReader:
    def read_sensors(self):
        return {
            'flex': [random.random() for _ in range(5)],
            'accel': [random.uniform(-1, 1) for _ in range(3)],
            'gyro': [random.uniform(-250, 250) for _ in range(3)],
            'timestamp': int(time.time() * 1000)
        }
    def close(self): pass
EOF
```

## Quick Test Commands

```bash
# 1. Test web server
cd web && python3 server.py

# 2. Test camera (Mac webcam)
cd capture && python3 camera_capture.py

# 3. Test training with mock data
cd web && python3 trainer.py

# 4. Test TTS
cd deploy && python3 -c "
from tts_output import ASLOutput
output = ASLOutput()
output.output_prediction({'label': 'hello', 'confidence': 0.9})
"
```

## Development Workflow

1. **Develop on Mac** - Test web interface, training, models
2. **Deploy to Pi** - Transfer trained models and run real hardware
3. **Iterate** - Collect real data on Pi, retrain on Mac if needed