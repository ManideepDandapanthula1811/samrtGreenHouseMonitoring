import numpy as np
from tensorflow.keras.utils import load_img, img_to_array

IMG_SIZE = 224

class_names = [
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___healthy",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus"
]

treatment = {
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "Control whiteflies.",
    "Tomato___Tomato_mosaic_virus": "Remove infected plants.",
    "Tomato___Leaf_Mold": "Improve air circulation.",
    "Tomato___healthy": "No disease.",
    "Tomato___Bacterial_spot": "Use bactericide.",
    "Tomato___Spider_mites Two-spotted_spider_mite": "Spray neem oil.",
    "Tomato___Target_Spot": "Apply fungicide.",
    "Tomato___Early_blight": "Remove infected leaves.",
    "Tomato___Late_blight": "Use fungicide.",
    "Tomato___Septoria_leaf_spot": "Spray fungicide."
}

def predict_image(model, image_path):
    img = load_img(image_path, target_size=(IMG_SIZE, IMG_SIZE))
    img_array = img_to_array(img) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    pred = model.predict(img_array)
    pred_index = np.argmax(pred)

    predicted_class = class_names[pred_index]
    confidence = float(np.max(pred) * 100)

    return predicted_class, confidence, treatment.get(predicted_class, "No data")