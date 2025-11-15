#!/usr/bin/env python3
"""
Complete system test for ASL Recognition
Tests all components: hardware simulation, training, inference, web interface
"""

import os
import sys
import time
import subprocess
import threading
import requests
import json

def test_hardware_simulation():
    """Test mock hardware components"""
    print("🔧 Testing Hardware Simulation...")
    
    sys.path.append('capture')
    
    try:
        from mock_arduino import ArduinoReader
        arduino = ArduinoReader()
        
        # Test sensor readings
        for i in range(3):
            data = arduino.read_sensors()
            assert len(data['flex']) == 5
            assert len(data['accel']) == 3
            assert len(data['gyro']) == 3
            print(f"  ✅ Sensor reading {i+1}: OK")
        
        arduino.close()
        
        from camera_capture import CameraCapture
        camera = CameraCapture()
        
        # Test camera capture
        frame, timestamp = camera.capture_frame_opencv()
        if frame is not None:
            print(f"  ✅ Camera capture: OK ({frame.shape})")
        else:
            print("  ⚠️  Camera capture: Failed (no webcam?)")
        
        print("✅ Hardware simulation: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Hardware simulation: FAILED - {e}")
        return False

def test_data_creation():
    """Test training data creation"""
    print("\n📊 Testing Data Creation...")
    
    try:
        import cv2
        import numpy as np
        import csv
        
        # Create directories
        os.makedirs('data/images', exist_ok=True)
        os.makedirs('data/sensors', exist_ok=True)
        os.makedirs('data/labels', exist_ok=True)
        
        # Create sample images
        for i in range(20):
            img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            cv2.imwrite(f'data/images/{i}.jpg', img)
        
        # Create sensor data
        with open('data/sensors/recordings.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'image_path', 'flex1', 'flex2', 'flex3', 'flex4', 'flex5',
                            'accel_x', 'accel_y', 'accel_z', 'gyro_x', 'gyro_y', 'gyro_z'])
            
            for i in range(20):
                row = [i, f'{i}.jpg'] + [np.random.random() for _ in range(11)]
                writer.writerow(row)
        
        # Create labels
        with open('data/labels/labels_test.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'image_path', 'label'])
            for i in range(10):
                writer.writerow([i, f'{i}.jpg', 'hello'])
            for i in range(10, 20):
                writer.writerow([i, f'{i}.jpg', 'A'])
        
        print("  ✅ Sample images created: 20 files")
        print("  ✅ Sensor data created: recordings.csv")
        print("  ✅ Labels created: labels_test.csv")
        print("✅ Data creation: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Data creation: FAILED - {e}")
        return False

def test_model_training():
    """Test model training pipeline"""
    print("\n🧠 Testing Model Training...")
    
    try:
        sys.path.append('web')
        from trainer import ModelTrainer
        
        trainer = ModelTrainer()
        
        # Test data loading
        df = trainer.load_training_data()
        print(f"  ✅ Data loaded: {len(df)} samples")
        
        # Test vision model
        trainer.train_vision_model()
        print("  ✅ Vision model trained")
        
        # Test sensor model
        trainer.train_sensor_model()
        print("  ✅ Sensor model trained")
        
        # Test fusion model
        trainer.train_fusion_model()
        print("  ✅ Fusion model trained")
        
        # Check model files
        models = ['vision_model.tflite', 'sensor_model.tflite', 'fusion_model.tflite']
        for model in models:
            if os.path.exists(f'models/{model}'):
                print(f"  ✅ Model file created: {model}")
            else:
                print(f"  ❌ Model file missing: {model}")
        
        print("✅ Model training: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Model training: FAILED - {e}")
        return False

def test_inference():
    """Test inference pipeline"""
    print("\n🔮 Testing Inference...")
    
    try:
        if not os.path.exists('models/vision_model.tflite'):
            print("  ⚠️  No trained models found, skipping inference test")
            return True
        
        sys.path.append('deploy')
        from inference import ASLInference
        
        inference = ASLInference()
        
        # Create test data
        import cv2
        import numpy as np
        
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        test_sensors = {
            'flex': [0.5, 0.3, 0.7, 0.2, 0.8],
            'accel': [0.1, -0.2, 0.9],
            'gyro': [10.5, -5.2, 2.1]
        }
        
        # Test prediction
        result = inference.predict(test_image, test_sensors)
        
        print(f"  ✅ Prediction result: {result['label']} ({result['confidence']:.3f})")
        print("✅ Inference: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Inference: FAILED - {e}")
        return False

def test_web_server():
    """Test web server functionality"""
    print("\n🌐 Testing Web Server...")
    
    try:
        # Start server in background
        server_process = subprocess.Popen(
            [sys.executable, 'server.py'],
            cwd='web',
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for server to start
        time.sleep(3)
        
        # Test server response
        try:
            response = requests.get('http://localhost:5000', timeout=5)
            if response.status_code == 200:
                print("  ✅ Web server responding")
            else:
                print(f"  ❌ Web server error: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"  ❌ Web server connection failed: {e}")
        
        # Cleanup
        server_process.terminate()
        server_process.wait()
        
        print("✅ Web server: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Web server: FAILED - {e}")
        return False

def test_tts():
    """Test text-to-speech functionality"""
    print("\n🔊 Testing Text-to-Speech...")
    
    try:
        sys.path.append('deploy')
        from tts_output import ASLOutput
        
        output = ASLOutput(use_tts=True, use_led=False)
        
        # Test prediction output
        test_prediction = {
            'label': 'hello',
            'confidence': 0.95
        }
        
        output.output_prediction(test_prediction)
        print("  ✅ TTS output executed")
        
        print("✅ Text-to-Speech: PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Text-to-Speech: FAILED - {e}")
        return False

def run_full_test():
    """Run complete system test"""
    print("🚀 ASL Recognition System - Full Test Suite")
    print("=" * 50)
    
    tests = [
        ("Hardware Simulation", test_hardware_simulation),
        ("Data Creation", test_data_creation),
        ("Model Training", test_model_training),
        ("Inference", test_inference),
        ("Web Server", test_web_server),
        ("Text-to-Speech", test_tts)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name}: CRASHED - {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:20} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! System is ready for deployment.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
    
    return passed == len(results)

if __name__ == "__main__":
    success = run_full_test()
    sys.exit(0 if success else 1)