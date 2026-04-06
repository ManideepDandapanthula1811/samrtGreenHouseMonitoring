import tensorflow as tf
import numpy as np
import cv2
import base64

def generate_gradcam(model, img_array):
    try:
        base_model = model.layers[0]

        last_conv_layer = None
        for layer in reversed(base_model.layers):
            if isinstance(layer, tf.keras.layers.Conv2D):
                last_conv_layer = layer.name
                break

        if last_conv_layer is None:
            print("❌ No Conv layer found")
            return None

        grad_model = tf.keras.models.Model(
            inputs=model.inputs,   # 🔥 FIX HERE
            outputs=[
                base_model.get_layer(last_conv_layer).output,
                model.output
            ]
        )

        with tf.GradientTape() as tape:
            conv_outputs, predictions = grad_model(img_array)
            pred_index = tf.argmax(predictions[0])
            loss = predictions[:, pred_index]

        grads = tape.gradient(loss, conv_outputs)

        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        conv_outputs = conv_outputs[0]

        heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)

        heatmap = heatmap.numpy()

        if np.max(heatmap) == 0:
            return None

        heatmap = np.maximum(heatmap, 0)
        heatmap /= np.max(heatmap)

        return heatmap

    except Exception as e:
        print("Grad-CAM Error:", e)
        return None