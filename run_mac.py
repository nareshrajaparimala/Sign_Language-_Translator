#!/usr/bin/env python3
"""
Quick launcher for ASL project on Mac
"""

import os
import sys
import subprocess

def setup_environment():
    """Setup Python environment"""
    if not os.path.exists('venv'):
        print("Creating virtual environment...")
        subprocess.run([sys.executable, '-m', 'venv', 'venv'])
    
    # Activate and install requirements
    pip_path = 'venv/bin/pip' if os.name != 'nt' else 'venv\\Scripts\\pip.exe'
    
    print("Installing requirements...")
    subprocess.run([pip_path, 'install', '-r', 'requirements.txt'])

def create_mock_data():
    """Create sample data for testing"""
    import cv2
    import numpy as np
    import csv
    
    os.makedirs('data/images', exist_ok=True)
    os.makedirs('data/sensors', exist_ok=True)
    os.makedirs('data/labels', exist_ok=True)
    
    print("Creating mock training data...")
    
    # Create sample images
    for i in range(30):
        img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        cv2.imwrite(f'data/images/{i}.jpg', img)
    
    # Create sensor data
    with open('data/sensors/recordings.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'image_path', 'flex1', 'flex2', 'flex3', 'flex4', 'flex5',
                        'accel_x', 'accel_y', 'accel_z', 'gyro_x', 'gyro_y', 'gyro_z'])
        
        for i in range(30):
            row = [i, f'{i}.jpg'] + [np.random.random() for _ in range(11)]
            writer.writerow(row)
    
    # Create labels
    with open('data/labels/labels_hello_test.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'image_path', 'label'])
        for i in range(15):
            writer.writerow([i, f'{i}.jpg', 'hello'])
        for i in range(15, 30):
            writer.writerow([i, f'{i}.jpg', 'A'])
    
    print("Mock data created successfully!")

def run_web_server():
    """Start the web server"""
    python_path = 'venv/bin/python' if os.name != 'nt' else 'venv\\Scripts\\python.exe'
    
    print("Starting web server...")
    print("Open http://localhost:5000 in your browser")
    
    os.chdir('web')
    subprocess.run([python_path, 'server.py'])

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 run_mac.py [setup|mock-data|web|test]")
        return
    
    command = sys.argv[1]
    
    if command == 'setup':
        setup_environment()
    elif command == 'mock-data':
        create_mock_data()
    elif command == 'web':
        run_web_server()
    elif command == 'test':
        # Test mock Arduino
        sys.path.append('capture')
        from mock_arduino import ArduinoReader
        
        reader = ArduinoReader()
        for i in range(5):
            data = reader.read_sensors()
            print(f"Test {i+1}: Flex={data['flex'][:2]}, Accel={data['accel']}")
        reader.close()
        print("Mock hardware test completed!")
    else:
        print("Unknown command. Use: setup, mock-data, web, or test")

if __name__ == "__main__":
    main()