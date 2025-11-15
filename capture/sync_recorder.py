import cv2
import csv
import os
import time
from arduino_reader import ArduinoReader
from camera_capture import CameraCapture

class SyncRecorder:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.arduino = ArduinoReader()
        self.camera = CameraCapture()
        
        # Create directories
        os.makedirs(f"{data_dir}/images", exist_ok=True)
        os.makedirs(f"{data_dir}/sensors", exist_ok=True)
        
        # CSV file for sensor data
        self.csv_file = f"{data_dir}/sensors/recordings.csv"
        self.init_csv()
        
    def init_csv(self):
        """Initialize CSV with headers"""
        headers = ['timestamp', 'image_path', 'flex1', 'flex2', 'flex3', 'flex4', 'flex5',
                  'accel_x', 'accel_y', 'accel_z', 'gyro_x', 'gyro_y', 'gyro_z']
        
        if not os.path.exists(self.csv_file):
            with open(self.csv_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
    
    def record_sample(self, label=None):
        """Record synchronized frame + sensor data"""
        # Capture frame
        frame, timestamp = self.camera.capture_frame_opencv()
        if frame is None:
            return None
            
        # Read sensors immediately after
        sensor_data = self.arduino.read_sensors()
        if sensor_data is None:
            return None
        
        # Save image
        img_filename = f"{timestamp}.jpg"
        img_path = f"{self.data_dir}/images/{img_filename}"
        cv2.imwrite(img_path, frame)
        
        # Save to CSV
        row = [timestamp, img_filename] + sensor_data['flex'] + sensor_data['accel'] + sensor_data['gyro']
        
        with open(self.csv_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(row)
        
        return {
            'timestamp': timestamp,
            'image_path': img_path,
            'sensor_data': sensor_data,
            'label': label
        }
    
    def record_training_sequence(self, label, num_frames=30, fps=10):
        """Record 30 frames for training a specific sign"""
        print(f"Recording {num_frames} frames for label: {label}")
        print("Starting in 3 seconds...")
        time.sleep(3)
        
        samples = []
        interval = 1.0 / fps
        
        for i in range(num_frames):
            print(f"Frame {i+1}/{num_frames}")
            sample = self.record_sample(label)
            if sample:
                samples.append(sample)
            time.sleep(interval)
        
        # Save labels
        labels_file = f"{self.data_dir}/labels/labels_{label}_{int(time.time())}.csv"
        os.makedirs(f"{self.data_dir}/labels", exist_ok=True)
        
        with open(labels_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'image_path', 'label'])
            for sample in samples:
                writer.writerow([sample['timestamp'], sample['image_path'], label])
        
        print(f"Recorded {len(samples)} samples for {label}")
        return samples
    
    def close(self):
        self.arduino.close()

if __name__ == "__main__":
    recorder = SyncRecorder()
    
    # Record training data for ASL signs
    signs = ['hello', 'A', 'B', 'C']  # Add more letters as needed
    
    for sign in signs:
        input(f"Press Enter to record '{sign}' (30 frames)...")
        recorder.record_training_sequence(sign, num_frames=30)
        print(f"Completed recording for '{sign}'\n")
    
    recorder.close()