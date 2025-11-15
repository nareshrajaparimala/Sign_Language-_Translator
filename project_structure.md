# ASL Recognition Project Structure

```
project/
├── capture/
│   ├── arduino_reader.py      # Read flex+MPU from Arduino via USB
│   ├── camera_capture.py      # Pi Camera V2 capture
│   └── sync_recorder.py       # Synchronized data collection
├── data/
│   ├── images/               # Captured frames
│   ├── sensors/              # CSV sensor data
│   └── labels/               # Training labels
├── models/
│   ├── vision_model.tflite   # CNN for video frames
│   ├── sensor_model.tflite   # MLP for flex+MPU
│   └── fusion_model.tflite   # Combined model
├── web/
│   ├── server.py             # Flask + SocketIO backend
│   ├── trainer.py            # Model training
│   └── templates/
│       └── index.html        # Web UI
├── deploy/
│   ├── inference.py          # Real-time prediction
│   └── tts_output.py         # Text-to-speech
└── requirements.txt
```

## Hardware Setup
- Arduino Nano: 5 flex sensors + MPU6050 → USB serial to Pi
- Pi Camera V2 → CSI port
- Pi 4 → Web server + ML inference