
import streamlit as st
import tensorflow as tf
import numpy as np
import json
from PIL import Image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

st.set_page_config(
    page_title="EcoSort AI",
    page_icon="♻️",
    layout="centered"
)

st.title("♻️ EcoSort AI")
st.subheader("AI-powered waste classification")
st.write("Upload a waste image to identify its predicted category.")

@st.cache_resource
def load_model():
    return tf.keras.models.load_model("ecosort_final.keras")

model = load_model()

with open("ecosort_categories.json", "r") as f:
    categories = json.load(f)

guidance = {
    "cardboard": "Keep dry and clean. Flatten before placing in paper/cardboard recycling.",
    "glass": "Separate carefully. Follow local glass collection rules.",
    "metal": "Keep separate and use an appropriate metal recycling collection point.",
    "paper": "Keep clean and dry. Place in paper recycling where accepted.",
    "plastic": "Check the resin type and local recycling rules before disposal.",
    "trash": "This is a broad residual-waste category. Check local waste guidance."
}

uploaded_file = st.file_uploader(
    "Choose a waste image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Uploaded image", use_container_width=True)

    resized = image.resize((160, 160))
    array = np.array(resized, dtype=np.float32)
    array = preprocess_input(array)
    array = np.expand_dims(array, axis=0)

    if st.button("Classify Waste", type="primary"):
        with st.spinner("Analysing image..."):
            predictions = model.predict(array, verbose=0)[0]

        index = int(np.argmax(predictions))
        category = categories[index]
        confidence = float(predictions[index]) * 100

        st.success(f"Predicted category: {category.upper()}")
        st.metric("Model confidence", f"{confidence:.2f}%")

        st.subheader("Disposal guidance")
        st.write(guidance[category])

        st.caption(
            "Predictions are estimates, not guarantees of material "
            "composition or recyclability. Follow local waste rules."
        )

        st.subheader("Other possible categories")
        top_indices = np.argsort(predictions)[::-1][:3]

        for i in top_indices:
            st.write(
                f"{categories[i].capitalize()}: "
                f"{predictions[i] * 100:.2f}%"
            )

st.divider()
st.caption("EcoSort AI | Built with TensorFlow and MobileNetV2")
