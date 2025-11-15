import tflite_runtime.interpreter as tflite
import numpy as np
import cv2
import sys
import os
sys.path.append('../capture')

from arduino_reader import ArduinoReader
from camera_capture import CameraCapture

class ASLInference:
    def __init__(self, models_dir="../models"):
        self.models_dir = models_dir
        
        # Load TFLite models
        self.vision_interpreter = tflite.Interpreter(f"{models_dir}/vision_model.tflite")
        self.vision_interpreter.allocate_tensors()
        
        self.sensor_interpreter = tflite.Interpreter(f"{models_dir}/sensor_model.tflite")
        self.sensor_interpreter.allocate_tensors()
        
        self.fusion_interpreter = tflite.Interpreter(f"{models_dir}/fusion_model.tflite")
        self.fusion_interpreter.allocate_tensors()
        
        # Load labels
        self.labels = np.load(f"{models_dir}/vision_labels.npy")
        
        # Get input/output details
        self.vision_input_details = self.vision_interpreter.get_input_details()
        self.vision_output_details = self.vision_interpreter.get_output_details()
        
        self.sensor_input_details = self.sensor_interpreter.get_input_details()
        self.sensor_output_details = self.sensor_interpreter.get_output_details()
        
        self.fusion_input_details = self.fusion_interpreter.get_input_details()
        self.fusion_output_details = self.fusion_interpreter.get_output_details()
        
    def preprocess_image(self, image):
        """Preprocess image for vision model"""
        img = cv2.resize(image, (224, 224))
        img = img.astype(np.float32) / 255.0
        img = np.expand_dims(img, axis=0)
        return img
    
    def preprocess_sensors(self, sensor_data):
        """Preprocess sensor data"""
        # Combine flex + accel + gyro
        features = sensor_data['flex'] + sensor_data['accel'] + sensor_data['gyro']
        features = np.array(features, dtype=np.float32).reshape(1, -1)
        return features
    
    def predict_vision(self, image):
        """Get vision model prediction"""
        img_input = self.preprocess_image(image)
        
        self.vision_interpreter.set_tensor(
            self.vision_input_details[0]['index'], img_input
        )
        self.vision_interpreter.invoke()
        
        output = self.vision_interpreter.get_tensor(
            self.vision_output_details[0]['index']
        )
        return output[0]  # Remove batch dimension
    
    def predict_sensor(self, sensor_data):
        """Get sensor model prediction"""
        sensor_input = self.preprocess_sensors(sensor_data)
        
        self.sensor_interpreter.set_tensor(
            self.sensor_input_details[0]['index'], sensor_input
        )
        self.sensor_interpreter.invoke()
        
        output = self.sensor_interpreter.get_tensor(
            self.sensor_output_details[0]['index']
        )
        return output[0]  # Remove batch dimension
    
    def predict_fusion(self, vision_probs, sensor_probs):
        """Get fusion model prediction"""
        fusion_input = np.concatenate([vision_probs, sensor_probs]).reshape(1, -1)
        
        self.fusion_interpreter.set_tensor(
            self.fusion_input_details[0]['index'], fusion_input
        )
        self.fusion_interpreter.invoke()
        
        output = self.fusion_interpreter.get_tensor(
            self.fusion_output_details[0]['index']
        )
        return output[0]  # Remove batch dimension
    
    def predict(self, image, sensor_data):
        """Complete prediction pipeline"""
        # Get individual model predictions
        vision_probs = self.predict_vision(image)
        sensor_probs = self.predict_sensor(sensor_data)
        
        # Fusion prediction
        final_probs = self.predict_fusion(vision_probs, sensor_probs)
        
        # Get final prediction
        pred_idx = np.argmax(final_probs)
        confidence = final_probs[pred_idx]
        label = self.labels[pred_idx]
        
        return {
            'label': label,
            'confidence': float(confidence),
            'vision_probs': vision_probs.tolist(),
            'sensor_probs': sensor_probs.tolist(),
            'final_probs': final_probs.tolist()
        }

class RealTimeASL:
    def __init__(self):
        self.inference = ASLInference()
        self.camera = CameraCapture()
        self.arduino = ArduinoReader()
        
    def run_inference_loop(self, callback=None):
        """Run real-time inference loop"""
        try:
            while True:
                # Capture frame and sensors
                frame, timestamp = self.camera.capture_frame_opencv()
                sensor_data = self.arduino.read_sensors()
                
                if frame is not None and sensor_data is not None:
                    # Make prediction
                    result = self.inference.predict(frame, sensor_data)
                    result['timestamp'] = timestamp
                    
                    # Call callback if provided
                    if callback:
                        callback(result, frame, sensor_data)
                    else:
                        print(f"Prediction: {result['label']} ({result['confidence']:.2f})")
                
        except KeyboardInterrupt:
            print("Stopping inference...")
        finally:
            self.arduino.close()

if __name__ == "__main__":
    # Test inference
    asl = RealTimeASL()
    
    def print_result(result, frame, sensor_data):
        print(f"Sign: {result['label']}, Confidence: {result['confidence']:.3f}")
        if result['confidence'] > 0.8:
            print(f"HIGH CONFIDENCE: {result['label']}")
    
    asl.run_inference_loop(callback=print_result)