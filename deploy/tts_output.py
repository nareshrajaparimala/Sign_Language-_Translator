import pyttsx3
import os
import threading
import time
from queue import Queue

class TTSOutput:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)  # Speed
        self.engine.setProperty('volume', 0.9)  # Volume
        
        # Set voice (optional)
        voices = self.engine.getProperty('voices')
        if voices:
            self.engine.setProperty('voice', voices[0].id)  # Use first available voice
        
        self.speech_queue = Queue()
        self.speaking = False
        
        # Start speech thread
        self.speech_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self.speech_thread.start()
    
    def _speech_worker(self):
        """Background thread to handle speech queue"""
        while True:
            try:
                text = self.speech_queue.get(timeout=1)
                if text:
                    self.speaking = True
                    self.engine.say(text)
                    self.engine.runAndWait()
                    self.speaking = False
                    self.speech_queue.task_done()
            except:
                continue
    
    def speak(self, text, force=False):
        """Add text to speech queue"""
        if not self.speaking or force:
            # Clear queue if forcing new speech
            if force:
                while not self.speech_queue.empty():
                    try:
                        self.speech_queue.get_nowait()
                    except:
                        break
            
            self.speech_queue.put(text)
    
    def speak_prediction(self, prediction_result, min_confidence=0.8):
        """Speak prediction if confidence is high enough"""
        if prediction_result['confidence'] >= min_confidence:
            self.speak(prediction_result['label'])
    
    def is_speaking(self):
        """Check if currently speaking"""
        return self.speaking

# Alternative using system commands (if pyttsx3 doesn't work)
class SystemTTS:
    def __init__(self):
        self.last_speech_time = 0
        self.min_interval = 2.0  # Minimum seconds between speeches
    
    def speak(self, text):
        """Use system TTS (macOS/Linux)"""
        current_time = time.time()
        if current_time - self.last_speech_time >= self.min_interval:
            if os.system("which say > /dev/null 2>&1") == 0:  # macOS
                os.system(f'say "{text}"')
            elif os.system("which espeak > /dev/null 2>&1") == 0:  # Linux
                os.system(f'espeak "{text}"')
            elif os.system("which festival > /dev/null 2>&1") == 0:  # Linux
                os.system(f'echo "{text}" | festival --tts')
            
            self.last_speech_time = current_time
    
    def speak_prediction(self, prediction_result, min_confidence=0.8):
        """Speak prediction if confidence is high enough"""
        if prediction_result['confidence'] >= min_confidence:
            self.speak(prediction_result['label'])

# LED Display (optional)
class LEDDisplay:
    def __init__(self, use_i2c=True):
        self.use_i2c = use_i2c
        self.lcd = None
        
        if use_i2c:
            try:
                from RPLCD.i2c import CharLCD
                self.lcd = CharLCD('PCF8574', 0x27)  # Adjust I2C address as needed
            except:
                print("I2C LCD not available, using console output")
                self.lcd = None
    
    def display_text(self, line1, line2=""):
        """Display text on LCD or console"""
        if self.lcd:
            self.lcd.clear()
            self.lcd.write_string(line1[:16])  # 16 char limit
            if line2:
                self.lcd.crlf()
                self.lcd.write_string(line2[:16])
        else:
            print(f"LCD: {line1}")
            if line2:
                print(f"     {line2}")
    
    def display_prediction(self, prediction_result):
        """Display prediction on LCD"""
        label = prediction_result['label']
        confidence = f"{prediction_result['confidence']:.2f}"
        self.display_text(f"Sign: {label}", f"Conf: {confidence}")

# Combined output handler
class ASLOutput:
    def __init__(self, use_tts=True, use_led=False, use_system_tts=False):
        self.tts = None
        self.led = None
        
        if use_tts:
            if use_system_tts:
                self.tts = SystemTTS()
            else:
                try:
                    self.tts = TTSOutput()
                except:
                    print("pyttsx3 not available, falling back to system TTS")
                    self.tts = SystemTTS()
        
        if use_led:
            self.led = LEDDisplay()
    
    def output_prediction(self, prediction_result, min_confidence=0.8):
        """Output prediction via TTS and/or LED"""
        if prediction_result['confidence'] >= min_confidence:
            # Text-to-speech
            if self.tts:
                self.tts.speak_prediction(prediction_result, min_confidence)
            
            # LED display
            if self.led:
                self.led.display_prediction(prediction_result)
            
            # Console output
            print(f"🗣️  Speaking: {prediction_result['label']} ({prediction_result['confidence']:.2f})")

if __name__ == "__main__":
    # Test TTS
    output = ASLOutput(use_tts=True, use_led=False)
    
    # Test predictions
    test_predictions = [
        {'label': 'hello', 'confidence': 0.95},
        {'label': 'A', 'confidence': 0.85},
        {'label': 'B', 'confidence': 0.75},  # Below threshold
    ]
    
    for pred in test_predictions:
        output.output_prediction(pred)
        time.sleep(3)