# Raspberry Pi Deployment Guide

## 1. Hardware Setup on Pi

### Connect Hardware
```bash
# Arduino Nano -> USB port
# Pi Camera V2 -> CSI port
# Optional: I2C LCD display
```

### Check Connections
```bash
# Check Arduino connection
ls /dev/ttyUSB* /dev/ttyACM*

# Test camera
rpicam-still -o test.jpg

# Check I2C devices (if using LCD)
sudo i2cdetect -y 1
```

## 2. Software Installation on Pi

### System Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3-pip python3-venv git build-essential ffmpeg -y

# Enable camera
sudo raspi-config
# Interface Options -> Camera -> Enable -> Reboot
```

### Project Setup
```bash
# Clone/copy project to Pi
cd /home/pi
# If from Mac: scp -r /Users/nareshraja/Desktop/code/P2 pi@192.168.1.XXX:/home/pi/asl_project
# Or git clone your repository

cd asl_project

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt

# Install Pi-specific packages
pip install tflite-runtime RPi.GPIO
```

## 3. Configuration for Pi

### Update Arduino Port
```bash
# Check Arduino port
ls /dev/ttyUSB* /dev/ttyACM*

# Update capture/arduino_reader.py if needed
# Change port from '/dev/ttyUSB0' to actual port
```

### Test Components
```bash
# Test Arduino sensors
cd capture
python3 arduino_reader.py

# Test camera
python3 camera_capture.py

# Test sync recording
python3 sync_recorder.py
```

## 4. Running on Pi

### Method 1: Web Interface
```bash
cd web
python3 server.py

# Access from any device on network:
# http://PI_IP_ADDRESS:5000
```

### Method 2: Standalone Inference
```bash
cd deploy
python3 inference.py
```

### Method 3: Auto-start Service
```bash
# Create systemd service
sudo nano /etc/systemd/system/asl-recognition.service

# Add content:
[Unit]
Description=ASL Recognition System
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/asl_project/web
Environment=PATH=/home/pi/asl_project/venv/bin
ExecStart=/home/pi/asl_project/venv/bin/python server.py
Restart=always

[Install]
WantedBy=multi-user.target

# Enable service
sudo systemctl daemon-reload
sudo systemctl enable asl-recognition
sudo systemctl start asl-recognition

# Check status
sudo systemctl status asl-recognition
```

## 5. Network Access

### Find Pi IP Address
```bash
hostname -I
# Or: ip addr show wlan0
```

### Access Web Interface
```
# From any device on same network:
http://192.168.1.XXX:5000

# Replace XXX with your Pi's IP
```

### Port Forwarding (Optional)
```bash
# To access from internet, configure router port forwarding:
# External Port: 8080 -> Internal: PI_IP:5000
```

## 6. Performance Optimization

### GPU Memory Split
```bash
sudo raspi-config
# Advanced Options -> Memory Split -> 128
```

### CPU Governor
```bash
# Set performance mode
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

### Reduce Camera Resolution
```python
# In camera_capture.py, use lower resolution for better performance:
def __init__(self, width=320, height=240):  # Instead of 640x480
```

## 7. Troubleshooting on Pi

### Camera Issues
```bash
# Enable camera
sudo raspi-config

# Check camera
vcgencmd get_camera

# Test rpicam
rpicam-still -o test.jpg --width 640 --height 480
```

### Arduino Issues
```bash
# Check USB devices
lsusb

# Check serial ports
ls -la /dev/tty*

# Add user to dialout group
sudo usermod -a -G dialout pi
```

### Memory Issues
```bash
# Check memory usage
free -h

# Increase swap if needed
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
# CONF_SWAPSIZE=1024
sudo dphys-swapfile setup
sudo dphys-swapfile swapon
```

### Network Issues
```bash
# Check network
ping google.com

# Check open ports
sudo netstat -tlnp | grep :5000
```

## 8. Data Collection Workflow

### 1. Record Training Data
```bash
# Use web interface or:
cd capture
python3 sync_recorder.py

# Record 30 frames each for:
# - hello
# - A, B, C, D, E (letters)
# - More signs as needed
```

### 2. Train Models
```bash
# Option A: Train on Pi (slow)
cd web
python3 trainer.py

# Option B: Train on PC, copy models to Pi
# On PC: train models, then:
# scp models/*.tflite pi@PI_IP:/home/pi/asl_project/models/
```

### 3. Test Real-time Recognition
```bash
cd deploy
python3 inference.py
# Or use web interface
```

## 9. Monitoring and Logs

### View Logs
```bash
# Service logs
sudo journalctl -u asl-recognition -f

# Application logs
tail -f /home/pi/asl_project/app.log
```

### System Monitoring
```bash
# CPU/Memory usage
htop

# Temperature
vcgencmd measure_temp

# GPU memory
vcgencmd get_mem gpu
```

## 10. Backup and Updates

### Backup Training Data
```bash
# Backup to external storage
rsync -av /home/pi/asl_project/data/ /media/usb/asl_backup/
```

### Update Code
```bash
cd /home/pi/asl_project
git pull origin main
# Or copy updated files from development machine
```

This deployment guide ensures your ASL recognition system runs smoothly on Raspberry Pi with proper hardware integration and network access.