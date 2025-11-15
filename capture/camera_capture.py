import cv2
import time
import os
import subprocess

class CameraCapture:
    def __init__(self, width=640, height=480):
        self.width = width
        self.height = height
        
    def capture_frame_opencv(self):
        """Capture using OpenCV"""
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            return frame, int(time.time() * 1000)
        return None, None
    
    def capture_frame_rpicam(self, save_path=None):
        """Capture using rpicam-still"""
        timestamp = int(time.time() * 1000)
        if save_path is None:
            save_path = f"/tmp/frame_{timestamp}.jpg"
            
        cmd = f"rpicam-still -o {save_path} --width {self.width} --height {self.height} --timeout 1"
        result = subprocess.run(cmd, shell=True, capture_output=True)
        
        if result.returncode == 0 and os.path.exists(save_path):
            frame = cv2.imread(save_path)
            return frame, timestamp, save_path
        return None, None, None
    
    def start_video_stream(self):
        """Start video stream for web interface"""
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        return cap

if __name__ == "__main__":
    camera = CameraCapture()
    frame, ts = camera.capture_frame_opencv()
    if frame is not None:
        print(f"Captured frame at {ts}, shape: {frame.shape}")
        cv2.imwrite(f"test_frame_{ts}.jpg", frame)