
import streamlit as st
import tensorflow as tf
import numpy as np
import json
from PIL import Image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="EcoSort AI | Smart Waste Intelligence",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- ECO TECH DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #07110e;
    color: #e8f5ee;
    font-family: 'Inter', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(7,17,14,0.95);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1050px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

.hero {
    background: linear-gradient(135deg, #10291e, #0b1712 65%, #123c28);
    border: 1px solid #24583b;
    border-radius: 24px;
    padding: 38px 32px;
    margin-bottom: 28px;
}

.hero-tag {
    color: #65e6a0;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero h1 {
    color: #f0fff5;
    font-size: clamp(38px, 6vw, 58px);
    font-weight: 800;
    margin: 12px 0;
}

.hero p {
    color: #b5cfc0;
    font-size: 17px;
    line-height: 1.7;
    max-width: 650px;
}

.section-title {
    color: #eafff1;
    font-size: 23px;
    font-weight: 700;
    margin: 25px 0 12px;
}

.info-card {
    background: #102019;
    border: 1px solid #254c37;
    border-radius: 18px;
    padding: 22px;
    margin: 12px 0;
}

.result-card {
    background: linear-gradient(135deg, #103d29, #10251b);
    border: 1px solid #2b9560;
    border-radius: 20px;
    padding: 25px;
    margin: 18px 0;
}

.result-label {
    color: #8cebb4;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.result-name {
    color: #effff4;
    font-size: 34px;
    font-weight: 800;
    margin-top: 8px;
}

.confidence {
    color: #69e6a0;
    font-size: 42px;
    font-weight: 800;
}

.small-muted {
    color: #9bb5a5;
    font-size: 14px;
}

div.stButton > button {
    background: linear-gradient(90deg, #20a45b, #37c978);
    color: #04140b;
    border: none;
    border-radius: 12px;
    font-weight: 800;
    padding: 12px 25px;
    min-height: 48px;
    transition: 0.2s;
}

div.stButton > button:hover {
    background: #65e6a0;
    color: #04140b;
    border: none;
    transform: translateY(-2px);
}

[data-testid="stFileUploader"] {
    background: #102019;
    border: 1px dashed #39865a;
    border-radius: 18px;
    padding: 15px;
}

[data-testid="stFileUploader"] section {
    background: transparent;
}

hr {
    border-color: #254334;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

.eco-footer {
    text-align: center;
    color: #779584;
    font-size: 13px;
    padding-top: 30px;
    border-top: 1px solid #254334;
    margin-top: 50px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- MODEL AND LABELS ----------------

@st.cache_resource
def load_model():
    return tf.keras.models.load_model("ecosort_final.keras")

@st.cache_data
def load_categories():
    with open("ecosort_categories.json", "r") as f:
        data = json.load(f)

    if isinstance(data, dict):
        return data.get("categories", list(data.keys()))

    return data

model = load_model()
categories = load_categories()

# ---------------- WASTE INFORMATION ----------------

guidance = {
    "cardboard": {
        "icon": "📦",
        "advice": "Keep cardboard clean and dry. Flatten boxes before placing them in an appropriate paper or cardboard recycling collection."
    },
    "glass": {
        "icon": "🫙",
        "advice": "Keep glass separate and handle it carefully. Follow local rules for glass collection and recycling."
    },
    "metal": {
        "icon": "🥫",
        "advice": "Separate metal items for an appropriate metal recycling collection point. Check local acceptance rules."
    },
    "paper": {
        "icon": "📄",
        "advice": "Keep paper clean and dry. Place it in a paper recycling stream where accepted."
    },
    "plastic": {
        "icon": "♻️",
        "advice": "Check the plastic resin identification code and local recycling rules before disposal."
    },
    "trash": {
        "icon": "🗑️",
        "advice": "This item may belong in residual waste. Check whether a suitable local recovery or disposal option exists."
    }
}

# ---------------- HERO SECTION ----------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">SMART WASTE INTELLIGENCE · AI POWERED</div>
    <h1>♻️ EcoSort AI</h1>
    <p>
        Turning waste into better decisions.
        Upload an image and let artificial intelligence
        identify its waste category and suggest responsible disposal.
    </p>
</div>
""", unsafe_allow_html=True)
# ---------------- UPLOAD SECTION ----------------

# ---------------- UPLOAD SECTION ----------------

st.markdown('<div class="section-title">01 / Upload your waste image</div>',
            unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png"],
    help="Upload a clear image of the waste item."
)

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")

    st.image(image, caption="Uploaded image", use_container_width=True)

    if st.button("♻️  CLASSIFY WASTE", use_container_width=True):

        with st.spinner("EcoSort AI is analysing your image..."):

            resized = image.resize((160, 160))
            image_array = np.array(resized, dtype=np.float32)
            image_array = preprocess_input(image_array)
            image_array = np.expand_dims(image_array, axis=0)

            predictions = model.predict(image_array, verbose=0)[0]

            predicted_index = int(np.argmax(predictions))
            predicted_category = categories[predicted_index]
            confidence = float(predictions[predicted_index]) * 100

            st.session_state["eco_result"] = {
                "category": predicted_category,
                "confidence": confidence,
                "predictions": predictions.tolist()
            }

# ---------------- RESULTS SECTION ----------------

if "eco_result" in st.session_state:

    result = st.session_state["eco_result"]
    category = result["category"]
    confidence = result["confidence"]
    predictions = np.array(result["predictions"])

    info = guidance.get(
        category.lower(),
        {"icon": "♻️", "advice": "Follow your local waste disposal guidelines."}
    )

    st.markdown("---")
    st.markdown('<div class="section-title">02 / AI Classification Results</div>',
                unsafe_allow_html=True)

    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Predicted waste category</div>
        <div class="result-name">{info['icon']} {category.upper()}</div>
        <br>
        <div class="result-label">Model confidence</div>
        <div class="confidence">{confidence:.2f}%</div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(min(confidence / 100, 1.0))

    # TOP THREE PREDICTIONS

    st.markdown('<div class="section-title">03 / Prediction breakdown</div>',
                unsafe_allow_html=True)

    top_indices = np.argsort(predictions)[::-1][:3]

    for index in top_indices:
        label = categories[int(index)]
        score = float(predictions[index])

        col1, col2 = st.columns([2, 1])

        with col1:
            st.write(f"**{label.capitalize()}**")

        with col2:
            st.write(f"{score * 100:.2f}%")

        st.progress(float(score))

    # DISPOSAL GUIDANCE

    st.markdown('<div class="section-title">04 / Smart disposal guidance</div>',
                unsafe_allow_html=True)

    st.markdown(f"""
    <div class="info-card">
        <h3 style="color:#72e5a4;">{info['icon']} Responsible disposal</h3>
        <p style="color:#c3d9cb; line-height:1.8; font-size:16px;">
            {info['advice']}
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.caption(
        "AI predictions are estimates, not guarantees of material composition "
        "or recyclability. Always follow local waste-management guidelines."
    )

# ---------------- FOOTER ----------------

st.markdown("""
<div class="eco-footer">
    <p><b>EcoSort AI</b> · Built with TensorFlow & MobileNetV2</p>
    <p>Technology for a cleaner, smarter and more sustainable future 🌱</p>
</div>
""", unsafe_allow_html=True)
