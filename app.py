from flask import Flask, request, jsonify
import os
import tensorflow as tf
import numpy as np
import cv2
import base64
from flask_cors import CORS
from tensorflow.keras.utils import load_img, img_to_array

from utils.predict import predict_image
from utils.leaf_check import is_leaf_candidate
from utils.model_loader import load_model_weights

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ✅ Load model (weights-based)
model = load_model_weights("model/tomato_model.h5")

# Force model build
dummy = np.zeros((1, 224, 224, 3))
model.predict(dummy)

print("✅ Model loaded (weights mode)")


# ✅ FIXED Grad-CAM (CORRECT FOR YOUR MODEL)
def generate_gradcam(model, img_array):
    try:
        base_model = model.layers[0]  # MobileNetV2

        # Get last conv layer from base model
        last_conv_layer = None
        for layer in reversed(base_model.layers):
            if isinstance(layer, tf.keras.layers.Conv2D):
                last_conv_layer = layer
                break

        if last_conv_layer is None:
            print("❌ No Conv layer found")
            return None

        # Create grad model using base_model INPUT (IMPORTANT FIX)
        grad_model = tf.keras.models.Model(
            inputs=base_model.input,
            outputs=[
                last_conv_layer.output,
                model.output
            ]
        )

        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)
            pred_index = tf.argmax(predictions[0])
            loss = predictions[:, pred_index]

        grads = tape.gradient(loss, conv_outputs)

        if grads is None:
            print("❌ Gradients None")
            return None

        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        conv_outputs = conv_outputs[0]

        heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)

        heatmap = heatmap.numpy()

        if np.max(heatmap) == 0:
            print("❌ Empty heatmap")
            return None

        heatmap = np.maximum(heatmap, 0)
        heatmap /= np.max(heatmap)

        return heatmap

    except Exception as e:
        print("Grad-CAM Error:", e)
        return None


@app.route("/predict", methods=["POST"])
def predict():
    try:
        file = request.files["image"]
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        # Leaf validation
        is_leaf, message = is_leaf_candidate(filepath)
        if not is_leaf:
            return jsonify({
                "is_leaf": False,
                "message": message
            })

        # Prediction
        predicted_class, confidence, treatment = predict_image(model, filepath)

        gradcam_base64 = None

        try:
            img = load_img(filepath, target_size=(224, 224))
            img_array = img_to_array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)

            heatmap = generate_gradcam(model, img_array)

            if heatmap is not None:
                img_cv = cv2.imread(filepath)
                img_cv = cv2.resize(img_cv, (224, 224))

                heatmap = cv2.resize(heatmap, (224, 224))
                heatmap = np.uint8(255 * heatmap)
                heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

                superimposed = cv2.addWeighted(img_cv, 0.6, heatmap, 0.4, 0)

                _, buffer = cv2.imencode('.jpg', superimposed)
                gradcam_base64 = base64.b64encode(buffer).decode('utf-8')

        except Exception as e:
            print("Grad-CAM Processing Error:", e)

        return jsonify({
            "is_leaf": True,
            "class": predicted_class,
            "confidence": confidence,
            "treatment": treatment,
            "gradcam": gradcam_base64
        })

    except Exception as e:
        print("MAIN ERROR:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)