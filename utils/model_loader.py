import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras import layers, models

IMG_SIZE = 224
NUM_CLASSES = 10

def build_model():
    base_model = MobileNetV2(
        weights=None,  # IMPORTANT
        include_top=False,
        input_shape=(IMG_SIZE, IMG_SIZE, 3)
    )
    base_model.trainable = False

    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dense(128, activation="relu"),
        layers.Dense(NUM_CLASSES, activation="softmax")
    ])

    return model


def load_model_weights(model_path):
    model = build_model()
    model.load_weights(model_path)
    return model