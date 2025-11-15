from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import cv2
import base64
import threading
import time
import sys
import os
sys.path.append('../capture')
sys.path.append('../deploy')

try:
    from arduino_reader import ArduinoReader
except ImportError:
    from mock_arduino import ArduinoReader
from camera_capture import CameraCapture
from sync_recorder import SyncRecorder

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global objects
camera = None
arduino = None
recorder = None
streaming = False
recording = False

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('status', {'message': 'Connected to server'})

@socketio.on('start_stream')
def handle_start_stream():
    global streaming, camera, arduino
    if not streaming:
        camera = CameraCapture()
        arduino = ArduinoReader()
        streaming = True
        threading.Thread(target=stream_data, daemon=True).start()
        emit('status', {'message': 'Stream started'})

@socketio.on('stop_stream')
def handle_stop_stream():
    global streaming
    streaming = False
    if arduino:
        arduino.close()
    emit('status', {'message': 'Stream stopped'})

@socketio.on('start_recording')
def handle_start_recording(data):
    global recording, recorder
    if not recording:
        label = data.get('label', 'unknown')
        num_frames = data.get('frames', 30)
        
        recorder = SyncRecorder()
        recording = True
        
        threading.Thread(target=record_training_data, args=(label, num_frames), daemon=True).start()
        emit('status', {'message': f'Recording {num_frames} frames for {label}'})

@socketio.on('train_model')
def handle_train_model(data):
    # Trigger model training
    threading.Thread(target=train_models, daemon=True).start()
    emit('status', {'message': 'Training started'})

def stream_data():
    """Stream camera and sensor data to web interface"""
    global streaming, camera, arduino
    
    while streaming:
        try:
            # Capture frame
            frame, timestamp = camera.capture_frame_opencv()
            if frame is not None:
                # Encode frame for web
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                frame_b64 = base64.b64encode(buffer).decode('utf-8')
                
                # Read sensors
                sensor_data = arduino.read_sensors()
                
                # Emit to web
                socketio.emit('frame_data', {
                    'image': frame_b64,
                    'timestamp': timestamp,
                    'sensors': sensor_data
                })
                
                # If models exist, make prediction
                try:
                    if os.path.exists('../models/vision_model.tflite'):
                        sys.path.append('../deploy')
                        from inference import ASLInference
                        
                        if not hasattr(stream_data, 'inference'):
                            stream_data.inference = ASLInference()
                        
                        result = stream_data.inference.predict(frame, sensor_data)
                        socketio.emit('prediction', result)
                except Exception as pred_error:
                    print(f"Prediction error: {pred_error}")
            
            time.sleep(0.1)  # 10 FPS
            
        except Exception as e:
            print(f"Stream error: {e}")
            socketio.emit('error', {'message': f'Stream error: {e}'})
            break

def record_training_data(label, num_frames):
    """Record training sequence"""
    global recording, recorder
    
    try:
        samples = recorder.record_training_sequence(label, num_frames)
        socketio.emit('recording_complete', {
            'label': label,
            'samples': len(samples)
        })
    except Exception as e:
        socketio.emit('error', {'message': f'Recording failed: {e}'})
    finally:
        recording = False
        if recorder:
            recorder.close()

def train_models():
    """Train vision and sensor models"""
    try:
        # Import training module
        from trainer import ModelTrainer
        trainer = ModelTrainer()
        
        socketio.emit('training_status', {'message': 'Training vision model...'})
        trainer.train_vision_model()
        
        socketio.emit('training_status', {'message': 'Training sensor model...'})
        trainer.train_sensor_model()
        
        socketio.emit('training_status', {'message': 'Training fusion model...'})
        trainer.train_fusion_model()
        
        socketio.emit('training_complete', {'message': 'All models trained successfully'})
        
    except Exception as e:
        socketio.emit('error', {'message': f'Training failed: {e}'})

if __name__ == '__main__':
    import socket
    # Find available port
    port = 5000
    while True:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.bind(('localhost', port))
            s.close()
            break
        except OSError:
            port += 1
    
    print(f"Starting server on http://localhost:{port}")
    socketio.run(app, host='0.0.0.0', port=port, debug=True)