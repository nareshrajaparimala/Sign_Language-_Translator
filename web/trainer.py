import tensorflow as tf
import numpy as np
import pandas as pd
import cv2
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

class ModelTrainer:
    def __init__(self, data_dir="../data", models_dir="../models"):
        self.data_dir = data_dir
        self.models_dir = models_dir
        os.makedirs(models_dir, exist_ok=True)
        
    def load_training_data(self):
        """Load and prepare training data"""
        # Load sensor data
        sensor_file = f"{self.data_dir}/sensors/recordings.csv"
        sensor_df = pd.read_csv(sensor_file)
        
        # Load labels
        labels_data = []
        labels_dir = f"{self.data_dir}/labels"
        
        for label_file in os.listdir(labels_dir):
            if label_file.endswith('.csv'):
                df = pd.read_csv(os.path.join(labels_dir, label_file))
                labels_data.append(df)
        
        if not labels_data:
            raise ValueError("No label files found")
            
        labels_df = pd.concat(labels_data, ignore_index=True)
        
        # Merge sensor data with labels
        merged_df = pd.merge(sensor_df, labels_df, on=['timestamp', 'image_path'])
        
        return merged_df
    
    def prepare_vision_data(self, df):
        """Prepare image data for CNN"""
        images = []
        labels = []
        
        for _, row in df.iterrows():
            img_path = f"{self.data_dir}/images/{row['image_path']}"
            if os.path.exists(img_path):
                img = cv2.imread(img_path)
                img = cv2.resize(img, (224, 224))
                img = img.astype(np.float32) / 255.0
                images.append(img)
                labels.append(row['label'])
        
        return np.array(images), np.array(labels)
    
    def prepare_sensor_data(self, df):
        """Prepare sensor data for MLP"""
        sensor_cols = ['flex1', 'flex2', 'flex3', 'flex4', 'flex5',
                      'accel_x', 'accel_y', 'accel_z', 'gyro_x', 'gyro_y', 'gyro_z']
        
        X = df[sensor_cols].values.astype(np.float32)
        y = df['label'].values
        
        return X, y
    
    def build_vision_model(self, num_classes):
        """Build CNN for image classification"""
        base_model = tf.keras.applications.MobileNetV2(
            weights='imagenet',
            include_top=False,
            input_shape=(224, 224, 3)
        )
        base_model.trainable = False
        
        model = tf.keras.Sequential([
            base_model,
            tf.keras.layers.GlobalAveragePooling2D(),
            tf.keras.layers.Dense(128, activation='relu'),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def build_sensor_model(self, input_dim, num_classes):
        """Build MLP for sensor data"""
        model = tf.keras.Sequential([
            tf.keras.layers.Dense(64, activation='relu', input_shape=(input_dim,)),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train_vision_model(self):
        """Train CNN model"""
        df = self.load_training_data()
        X_img, y_img = self.prepare_vision_data(df)
        
        # Encode labels
        le = LabelEncoder()
        y_encoded = le.fit_transform(y_img)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_img, y_encoded, test_size=0.2, random_state=42
        )
        
        # Build and train model
        model = self.build_vision_model(len(le.classes_))
        
        model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=10,
            batch_size=16
        )
        
        # Save model
        model.save(f"{self.models_dir}/vision_model.h5")
        
        # Convert to TFLite
        converter = tf.lite.TFLiteConverter.from_keras_model(model)
        tflite_model = converter.convert()
        
        with open(f"{self.models_dir}/vision_model.tflite", 'wb') as f:
            f.write(tflite_model)
        
        # Save label encoder
        np.save(f"{self.models_dir}/vision_labels.npy", le.classes_)
        
        print("Vision model trained and saved")
    
    def train_sensor_model(self):
        """Train sensor MLP model"""
        df = self.load_training_data()
        X_sensor, y_sensor = self.prepare_sensor_data(df)
        
        # Encode labels
        le = LabelEncoder()
        y_encoded = le.fit_transform(y_sensor)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_sensor, y_encoded, test_size=0.2, random_state=42
        )
        
        # Build and train model
        model = self.build_sensor_model(X_sensor.shape[1], len(le.classes_))
        
        model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=20,
            batch_size=32
        )
        
        # Save model
        model.save(f"{self.models_dir}/sensor_model.h5")
        
        # Convert to TFLite
        converter = tf.lite.TFLiteConverter.from_keras_model(model)
        tflite_model = converter.convert()
        
        with open(f"{self.models_dir}/sensor_model.tflite", 'wb') as f:
            f.write(tflite_model)
        
        # Save label encoder
        np.save(f"{self.models_dir}/sensor_labels.npy", le.classes_)
        
        print("Sensor model trained and saved")
    
    def train_fusion_model(self):
        """Train fusion model that combines vision and sensor predictions"""
        # Load both models
        vision_model = tf.keras.models.load_model(f"{self.models_dir}/vision_model.h5")
        sensor_model = tf.keras.models.load_model(f"{self.models_dir}/sensor_model.h5")
        
        df = self.load_training_data()
        X_img, y_img = self.prepare_vision_data(df)
        X_sensor, y_sensor = self.prepare_sensor_data(df)
        
        # Get predictions from both models
        vision_preds = vision_model.predict(X_img)
        sensor_preds = sensor_model.predict(X_sensor)
        
        # Combine predictions
        X_fusion = np.concatenate([vision_preds, sensor_preds], axis=1)
        
        le = LabelEncoder()
        y_encoded = le.fit_transform(y_img)
        
        # Simple fusion model
        fusion_model = tf.keras.Sequential([
            tf.keras.layers.Dense(32, activation='relu', input_shape=(X_fusion.shape[1],)),
            tf.keras.layers.Dense(len(le.classes_), activation='softmax')
        ])
        
        fusion_model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        fusion_model.fit(X_fusion, y_encoded, epochs=10, validation_split=0.2)
        
        # Convert to TFLite
        converter = tf.lite.TFLiteConverter.from_keras_model(fusion_model)
        tflite_model = converter.convert()
        
        with open(f"{self.models_dir}/fusion_model.tflite", 'wb') as f:
            f.write(tflite_model)
        
        print("Fusion model trained and saved")

if __name__ == "__main__":
    trainer = ModelTrainer()
    trainer.train_vision_model()
    trainer.train_sensor_model()
    trainer.train_fusion_model()