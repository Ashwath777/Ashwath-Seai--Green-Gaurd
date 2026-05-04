import os
import sys
import json
import random
import warnings
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Core ML libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# TensorFlow and Keras
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, Model, optimizers, callbacks
from tensorflow.keras.applications import EfficientNetV2B0, EfficientNetV2B1
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# Image processing
import cv2
from PIL import Image
import albumentations as A

# Sklearn utilities
from sklearn.metrics import classification_report, confusion_matrix, roc_curve, auc
from sklearn.model_selection import train_test_split

# Suppress warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# Configuration
DATASET_DIR = Path('./dataset/PlantVillage')
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
NUM_CLASSES = 38
SEED = 42

# Configure TensorFlow
print(f"TensorFlow version: {tf.__version__}")
print(f"GPU Available: {tf.config.list_physical_devices('GPU')}")

# Enable mixed precision
from tensorflow.keras.mixed_precision import Policy
policy = Policy('mixed_float16')
tf.keras.mixed_precision.set_global_policy(policy)
print("✅ Mixed precision enabled")

random.seed(SEED)
np.random.seed(SEED)
tf.random.set_seed(SEED)

class AdvancedDataGenerator:
    def __init__(self, dataset_dir, img_size=(224, 224), batch_size=32):
        self.dataset_dir = Path(dataset_dir)
        self.img_size = img_size
        self.batch_size = batch_size
        self.class_names = sorted([d.name for d in self.dataset_dir.iterdir() if d.is_dir()])
        self.num_classes = len(self.class_names)
        self.class_to_idx = {cls_name: idx for idx, cls_name in enumerate(self.class_names)}
        self.class_weights = self._calculate_class_weights()
        
        self.train_augmentation = A.Compose([
            A.Resize(height=img_size[0], width=img_size[1]),
            A.HorizontalFlip(p=0.5),
            A.VerticalFlip(p=0.2),
            A.RandomRotate90(p=0.3),
            A.Rotate(limit=15, p=0.3),
            A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.3),
            A.HueSaturationValue(hue_shift_limit=10, sat_shift_limit=20, val_shift_limit=10, p=0.3),
            A.GaussNoise(var_limit=(10.0, 50.0), p=0.2),
            A.GaussianBlur(blur_limit=3, p=0.1),
            A.OneOf([A.GridDistortion(p=0.5), A.ElasticTransform(p=0.5)], p=0.2),
            A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        self.val_augmentation = A.Compose([
            A.Resize(height=img_size[0], width=img_size[1]),
            A.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def _calculate_class_weights(self):
        class_counts = {}
        for class_dir in self.dataset_dir.iterdir():
            if class_dir.is_dir():
                # Count images recursively to handle nested folders like 'PlantVillage/PlantVillage'
                count = len(list(class_dir.rglob('*.jpg')) + list(class_dir.rglob('*.JPG')))
                if count > 0:
                    class_counts[class_dir.name] = count
        
        # Update class names to only include those with images
        self.class_names = sorted(class_counts.keys())
        self.num_classes = len(self.class_names)
        self.class_to_idx = {cls_name: idx for idx, cls_name in enumerate(self.class_names)}
        
        total_samples = sum(class_counts.values())
        weights = {self.class_to_idx[name]: total_samples / (self.num_classes * count) for name, count in class_counts.items()}
        print(f"📊 Found {self.num_classes} classes with images.")
        return weights

    def create_dataset_split(self, train_split=0.8, val_split=0.15, test_split=0.05):
        all_files, all_labels = [], []
        for class_name in self.class_names:
            class_dir = self.dataset_dir / class_name
            idx = self.class_to_idx[class_name]
            files = list(class_dir.rglob('*.jpg')) + list(class_dir.rglob('*.JPG'))
            all_files.extend([str(f) for f in files])
            all_labels.extend([idx] * len(files))
        
        X_temp, X_test, y_temp, y_test = train_test_split(all_files, all_labels, test_size=test_split, stratify=all_labels, random_state=SEED)
        X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=val_split/(train_split + val_split), stratify=y_temp, random_state=SEED)
        return (X_train, y_train), (X_val, y_val), (X_test, y_test)
    
    def load_and_preprocess_image(self, image_path, augmentation):
        try:
            image = cv2.imread(str(image_path))
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image = augmentation(image=image)['image']
            return image.astype(np.float32)
        except Exception as e:
            return np.zeros((*self.img_size, 3), dtype=np.float32)
    
    def create_tf_dataset(self, files, labels, augmentation, shuffle=True):
        def load_image_fn(image_path, label):
            image = tf.py_function(lambda path: self.load_and_preprocess_image(path.numpy().decode('utf-8'), augmentation), [image_path], tf.float32)
            image.set_shape([*self.img_size, 3])
            return image, tf.one_hot(label, self.num_classes)
        
        ds = tf.data.Dataset.from_tensor_slices((files, labels))
        if shuffle: ds = ds.shuffle(1000, seed=SEED)
        ds = ds.map(load_image_fn, num_parallel_calls=tf.data.AUTOTUNE).batch(self.batch_size).prefetch(tf.data.AUTOTUNE)
        return ds

class PlantDiseaseModel:
    def __init__(self, num_classes, img_size=(224, 224), model_name='efficientnetv2-b0'):
        self.num_classes, self.img_size, self.model_name = num_classes, img_size, model_name
        self.model = None

    def build_model(self, dropout_rate=0.3, l2_reg=1e-4):
        inputs = layers.Input(shape=(*self.img_size, 3), name='input')
        base_model = EfficientNetV2B0(weights='imagenet', include_top=False, input_tensor=inputs, pooling='avg')
        base_model.trainable = False
        x = layers.BatchNormalization()(base_model.output)
        x = layers.Dropout(dropout_rate)(x)
        x = layers.Dense(512, activation='relu', kernel_regularizer=tf.keras.regularizers.l2(l2_reg))(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(dropout_rate/2)(x)
        x = layers.Dense(256, activation='relu', kernel_regularizer=tf.keras.regularizers.l2(l2_reg))(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(dropout_rate/2)(x)
        outputs = layers.Dense(self.num_classes, activation='softmax', kernel_regularizer=tf.keras.regularizers.l2(l2_reg), name='output')(x)
        self.model = Model(inputs=inputs, outputs=outputs, name='PlantDiseaseDetector')
        return self.model

    def unfreeze_base_model(self, unfreeze_layers=-30):
        base_model = next(l for l in self.model.layers if 'efficientnet' in l.name.lower())
        base_model.trainable = True
        for layer in base_model.layers[:unfreeze_layers]: layer.trainable = False
        print(f"✅ Unfroze top {abs(unfreeze_layers)} layers")

    def compile_model(self, lr=1e-3):
        self.model.compile(optimizer=optimizers.Adam(learning_rate=lr, clipnorm=1.0),
                          loss=tf.keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
                          metrics=['accuracy', tf.keras.metrics.TopKCategoricalAccuracy(k=3, name='top3_accuracy')])

class TrainingManager:
    def __init__(self, model, builder, weights):
        self.model, self.builder, self.weights = model, builder, weights

    def get_callbacks(self, patience=7):
        os.makedirs('./backend/models', exist_ok=True)
        return [
            callbacks.ModelCheckpoint('./backend/models/best_model.h5', monitor='val_accuracy', save_best_only=True, mode='max', verbose=1),
            callbacks.EarlyStopping(monitor='val_accuracy', patience=patience, restore_best_weights=True, mode='max', verbose=1),
            callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=patience//2, min_lr=1e-7, mode='min', verbose=1),
            callbacks.CSVLogger('./backend/models/training_log.csv')
        ]

    def train(self, train_ds, val_ds):
        print("🚀 Phase 1: Training with frozen base model...")
        self.model.fit(train_ds, epochs=15, validation_data=val_ds, callbacks=self.get_callbacks(5), class_weight=self.weights)
        
        print("🔧 Phase 2: Fine-tuning...")
        self.builder.unfreeze_base_model(-30)
        self.builder.compile_model(1e-5)
        self.model.fit(train_ds, epochs=25, validation_data=val_ds, callbacks=self.get_callbacks(10), class_weight=self.weights)

if __name__ == "__main__":
    data_gen = AdvancedDataGenerator(DATASET_DIR, IMG_SIZE, BATCH_SIZE)
    (X_train, y_train), (X_val, y_val), (X_test, y_test) = data_gen.create_dataset_split()
    train_ds = data_gen.create_tf_dataset(X_train, y_train, data_gen.train_augmentation)
    val_ds = data_gen.create_tf_dataset(X_val, y_val, data_gen.val_augmentation, shuffle=False)
    
    builder = PlantDiseaseModel(data_gen.num_classes)
    model = builder.build_model()
    builder.compile_model()
    
    manager = TrainingManager(model, builder, data_gen.class_weights)
    manager.train(train_ds, val_ds)
    print("✅ Training completed!")
