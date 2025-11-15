# ASL Recognition System Setup Instructions

## Hardware Setup

### 1. Arduino Nano Wiring
```
Flex Sensors (with 10kΩ pull-down resistors):
- Flex1 -> A0
- Flex2 -> A1  
- Flex3 -> A2
- Flex4 -> A3
- Flex5 -> A6

MPU6050 IMU:
- VCC -> 3.3V
- GND -> GND
- SDA -> A4
- SCL -> A5

USB -> Connect to Raspberry Pi
```

### 2. Raspberry Pi 4 Setup
```
Pi Camera V2 -> CSI port
Arduino Nano -> USB port
Optional: I2C LCD display
Optional: Speaker via 3.5mm jack
```

## Software Installation

### 1. On Raspberry Pi
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3-pip python3-venv git build-essential ffmpeg -y

# Create project directory
cd /home/pi
git clone <your-repo> asl_project
cd asl_project

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt

# Enable camera
sudo raspi-config
# -> Interface Options -> Camera -> Enable
```

### 2. Arduino IDE Setup
```
1. Install Arduino IDE
2. Install MPU6050 library:
   - Library Manager -> Search "MPU6050" -> Install "MPU6050 by Electronic Cats"
3. Upload arduino_code.ino to Arduino Nano
4. Check serial output (Tools -> Serial Monitor)
```

## Usage Instructions

### 1. Data Collection & Training
```bash
# Activate environment
source venv/bin/activate

# Test hardware connections
cd capture
python3 arduino_reader.py  # Test sensor readings
python3 camera_capture.py  # Test camera

# Record training data
python3 sync_recorder.py
# Follow prompts to record 30 frames per sign

# Train models (can be done on Pi or PC)
cd ../web
python3 trainer.py
```

### 2. Web Interface
```bash
# Start web server
cd web
python3 server.py

# Open browser to: http://192.168.1.XXX:5000
# (Replace XXX with your Pi's IP address)
```

### 3. Real-time Inference
```bash
# Run standalone inference
cd deploy
python3 inference.py

# Or use web interface for real-time streaming
```

## Web Interface Features

1. **Live Stream**: Real-time camera feed with sensor data
2. **Training Mode**: 
   - Enter sign label (hello, A, B, C, etc.)
   - Set number of frames (default 30)
   - Click "Record Training Data"
3. **Model Training**: Click "Train Models" after collecting data
4. **Real-time Prediction**: Shows predicted sign with confidence
5. **Text-to-Speech**: Automatically speaks high-confidence predictions

## File Structure
```
project/
├── capture/           # Data collection scripts
├── data/             # Training data (images, sensors, labels)
├── models/           # Trained models (.h5 and .tflite)
├── web/              # Flask server and web interface
├── deploy/           # Real-time inference
└── arduino_code.ino  # Arduino firmware
```

## Troubleshooting

### Arduino Issues
- Check USB connection: `ls /dev/ttyUSB*` or `ls /dev/ttyACM*`
- Verify baud rate (115200)
- Test with Arduino Serial Monitor first

### Camera Issues
- Enable camera: `sudo raspi-config`
- Test: `rpicam-still -o test.jpg`
- Check permissions: `sudo usermod -a -G video $USER`

### Python Issues
- Activate venv: `source venv/bin/activate`
- Install missing packages: `pip install <package>`
- Check Python path in imports

### Model Training
- Ensure sufficient training data (30+ samples per class)
- Check data format in CSV files
- Monitor training progress in web interface

## Performance Tips

1. **Training**: Use PC/GPU for faster training, copy models to Pi
2. **Inference**: TFLite models are optimized for Pi
3. **Camera**: Lower resolution (640x480) for better performance
4. **Sensors**: 20Hz sampling rate balances accuracy and performance

## Next Steps

1. Collect more training data for better accuracy
2. Add more ASL signs/letters
3. Implement gesture sequences for words
4. Add confidence thresholds and filtering
5. Create mobile app interface