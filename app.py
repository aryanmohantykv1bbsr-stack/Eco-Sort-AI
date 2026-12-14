
import streamlit as st
import tensorflow as tf
import numpy as np
import json
import os
import random
from datetime import date
from PIL import Image

# ============================================================
# ECOSORT AI | ADVANCED WASTE CLASSIFICATION SYSTEM
# ============================================================

st.set_page_config(
    page_title="EcoSort AI | Intelligent Waste Classification",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

MODEL_PATH = "ecosort_final.keras"
CATEGORY_PATH = "ecosort_categories.json"

IMAGE_SIZE = (160, 160)

# ============================================================
# 1. ENVIRONMENTAL QUOTES
# ============================================================

QUOTES = [
    "Waste is not the end of a resource; it is the beginning of a better system.",
    "The future is not disposable. Neither should our resources be.",
    "A sustainable tomorrow begins with an intelligent decision today.",
    "What we choose to discard determines the world we choose to inhabit.",
    "There is no such thing as waste, only resources waiting for another purpose."
]

# One consistent quote per day
DAILY_QUOTE = QUOTES[
    date.today().toordinal() % len(QUOTES)
]

# ============================================================
# 2. CATEGORY-SPECIFIC SCIENTIFIC GUIDELINES
# ============================================================

DISPOSAL_GUIDES = {

    "cardboard": {
        "title": "Cardboard Waste",
        "subtitle": "Cellulose-based recyclable material",
        "icon": "📦",
        "type": "Dry recyclable waste",

        "science": """
Cardboard consists primarily of cellulose fibres obtained
from lignocellulosic plant material. Corrugated cardboard
typically contains multiple paperboard layers, including
a fluted inner layer.

Its fibrous structure allows it to be processed into
secondary paper products through repulping.
""",

        "preparation": [
            "Remove adhesive tapes, plastic wrapping, staples and other non-paper attachments where practical.",
            "Empty all contents and ensure the cardboard is completely dry.",
            "Flatten boxes to reduce storage volume and transportation requirements.",
            "Separate heavily contaminated cardboard from clean recyclable material.",
            "Keep the material in a dry, ventilated storage area."
        ],

        "processing": [
            "Collection and sorting at a dry-waste collection facility.",
            "Mechanical pulping to separate cellulose fibres in water.",
            "Screening and cleaning to remove adhesives, plastics and other contaminants.",
            "Fibre recovery and formation of recycled paperboard.",
            "Manufacture of secondary packaging and paper products."
        ],

        "avoid": [
            "Do not mix wet cardboard with clean recyclable cardboard.",
            "Do not assume grease-soaked or heavily food-contaminated cardboard is suitable for ordinary paper recycling.",
            "Do not burn cardboard as a disposal method."
        ],

        "environment": "Recovering cardboard fibres reduces demand for virgin paper-making raw materials and helps conserve resources."
    },

    "glass": {
        "title": "Glass Waste",
        "subtitle": "Inorganic, predominantly silica-based material",
        "icon": "🫙",
        "type": "Dry recyclable waste",

        "science": """
Most common container glass is a soda-lime-silica material.
Its principal components include silica, sodium oxide and
calcium oxide.

Glass is non-biodegradable under ordinary environmental
conditions but can be recycled by remelting suitable
recovered glass into new products.
""",

        "preparation": [
            "Separate glass containers from ceramics, stones and other incompatible materials.",
            "Empty containers and remove food residues where practical.",
            "Keep different glass types separate when required by the recycling facility.",
            "Do not mix borosilicate laboratory glass, mirrors, ceramics or window glass with ordinary container glass unless specifically accepted.",
            "Place broken glass in a rigid, clearly labelled container and follow the local collector's safety instructions."
        ],

        "processing": [
            "Collection and sorting by glass type and colour where applicable.",
            "Removal of labels, closures and other foreign materials.",
            "Crushing into glass cullet.",
            "Screening and removal of ceramic, stone and metal contaminants.",
            "Melting suitable cullet in a glass furnace and forming new glass products."
        ],

        "avoid": [
            "Never handle broken glass with bare hands.",
            "Do not place broken glass loosely in collection bags.",
            "Do not mix heat-resistant laboratory glass or ceramics with ordinary bottle glass.",
            "Do not assume every glass-containing product is accepted by container-glass recyclers."
        ],

        "environment": "Recycled glass cullet can reduce the demand for virgin raw materials and lower the energy needed for suitable glass manufacturing processes."
    },

    "metal": {
        "title": "Metal Waste",
        "subtitle": "Recoverable ferrous and non-ferrous materials",
        "icon": "🥫",
        "type": "Dry recyclable waste",

        "science": """
Metals possess metallic bonding and characteristic
electrical and thermal conductivity.

Common recyclable metals include ferrous metals
such as iron and steel, and non-ferrous metals
such as aluminium and copper.

Metal recovery is particularly valuable because
many metals can be recycled repeatedly without
losing their fundamental material identity.
""",

        "preparation": [
            "Separate ordinary metal packaging from mixed-material products.",
            "Empty food and beverage containers and remove loose residues where practical.",
            "Keep aluminium and steel separate if the collection facility requests it.",
            "Keep clean, dry metal packaging separate from wet and organic waste.",
            "Hand over large or unusual metal items through designated collection arrangements."
        ],

        "processing": [
            "Collection and material identification.",
            "Magnetic separation for suitable ferrous materials.",
            "Eddy-current separation for suitable non-ferrous metals.",
            "Mechanical sorting, cleaning and shredding at authorised facilities.",
            "Melting, refining and casting recovered metal into new products."
        ],

        "avoid": [
            "Do not place batteries, electronic circuit boards or chemical containers in ordinary scrap-metal collections.",
            "Do not attempt to dismantle electrical equipment.",
            "Do not mix pressurised containers or containers with hazardous residues into ordinary metal waste."
        ],

        "environment": "Metal recycling can substantially reduce the need for primary ore extraction and the energy-intensive processing of virgin metals."
    },

    "paper": {
        "title": "Paper Waste",
        "subtitle": "Recoverable cellulose fibre material",
        "icon": "📄",
        "type": "Dry recyclable waste",

        "science": """
Paper is manufactured mainly from interconnected
cellulose fibres.

During recycling, recovered paper is dispersed in water
to create pulp. The fibres can then be screened,
cleaned and processed into new paper products.

However, fibre quality gradually decreases with
repeated recycling cycles.
""",

        "preparation": [
            "Keep newspapers, notebooks, office paper and other clean paper products dry.",
            "Remove plastic covers, metal spirals and other non-paper components where practical.",
            "Separate heavily laminated or wax-coated paper from conventional paper.",
            "Keep food-soiled tissues, greasy paper and contaminated paper out of clean paper-recycling batches.",
            "Bundle or store paper without exposing it to moisture."
        ],

        "processing": [
            "Collection and sorting according to paper grade.",
            "Repulping through mechanical agitation in water.",
            "Screening and cleaning to remove unwanted contaminants.",
            "De-inking where required to remove printing inks.",
            "Formation, pressing and drying of recycled paper sheets."
        ],

        "avoid": [
            "Do not mix wet or mould-contaminated paper with clean recyclable paper.",
            "Do not assume all coated, laminated or thermal papers are accepted.",
            "Avoid unnecessary shredding if the local recycling facility accepts intact paper."
        ],

        "environment": "Paper recycling supports fibre recovery, reduces demand for virgin pulp and can decrease pressure on forest resources."
    },

    "plastic": {
        "title": "Plastic Waste",
        "subtitle": "Synthetic polymer-based material",
        "icon": "🧴",
        "type": "Dry recyclable waste",

        "science": """
Plastics are polymeric materials composed of long
molecular chains.

Common polymer types include PET, HDPE, PVC,
LDPE, PP and PS.

Their chemical composition, additives, melting
behaviour and contamination levels influence
their recyclability.

Different polymer types generally require separate
sorting and processing.
""",

        "preparation": [
            "Identify the polymer type using the packaging identification mark where available.",
            "Empty containers and remove remaining product residues.",
            "Separate different plastic types where required by the local collection system.",
            "Remove detachable non-plastic components where practical.",
            "Keep recyclable plastics reasonably clean and dry before handing them over."
        ],

        "processing": [
            "Collection and sorting according to polymer type.",
            "Removal of contaminants and non-plastic materials.",
            "Shredding into smaller flakes.",
            "Washing and drying of suitable material.",
            "Extrusion and pelletisation to produce recycled polymer feedstock."
        ],

        "avoid": [
            "Do not assume every plastic resin or multilayer package is mechanically recyclable.",
            "Do not mix plastic packaging containing chemical or hazardous residues into ordinary recyclable plastic.",
            "Do not burn plastics because combustion can release harmful pollutants.",
            "Do not place batteries, electronic components or medical waste in plastic recycling."
        ],

        "environment": "Appropriate plastic recovery reduces leakage into natural ecosystems and can conserve petroleum-derived raw materials."
    },

    "trash": {
        "title": "Residual / Non-Recyclable Waste",
        "subtitle": "Material requiring further identification and assessment",
        "icon": "🗑️",
        "type": "Residual waste classification",

        "science": """
Residual waste refers to material that cannot be
recovered through the available reuse, recycling
or biological processing systems.

However, the visual classification of an object as
trash does not prove that it is inherently
non-recyclable or non-recoverable.

Material composition, contamination and local
processing infrastructure must be considered.
""",

        "preparation": [
            "Inspect the material composition before deciding its final disposal route.",
            "Separate recoverable paper, metal, glass and plastic components where practical.",
            "Keep biodegradable food and garden waste in the designated wet-waste stream.",
            "Identify sanitary and household special-care waste separately.",
            "Hand over the remaining material through the authorised municipal collection system."
        ],

        "processing": [
            "Material identification and secondary sorting.",
            "Recovery of any recyclable fractions.",
            "Biological treatment of suitable biodegradable material.",
            "Appropriate authorised treatment or energy recovery where permitted and technically suitable.",
            "Sanitary landfilling only for appropriate residual fractions that cannot be further recovered or treated."
        ],

        "avoid": [
            "Never assume this category includes batteries, medicines, chemicals, e-waste or sanitary waste.",
            "Do not mix household hazardous waste with ordinary residual waste.",
            "Do not openly dump or burn unidentified waste.",
            "Do not assume that an object is non-recyclable simply because the model classified it as trash."
        ],

        "environment": "The objective of residual-waste management is to maximise resource recovery while minimising the quantity requiring final disposal."
    }
}

# ============================================================
# 3. CUSTOM DARK ECO-TECH DESIGN
# ============================================================

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap'
);

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            ellipse at 15% 0%,
            rgba(16,185,129,0.12),
            transparent 38%
        ),
        radial-gradient(
            ellipse at 90% 40%,
            rgba(5,150,105,0.07),
            transparent 35%
        ),
        #080F0D;

    color: #E6F4EC;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
}

.hero {
    background: linear-gradient(
        135deg,
        #10251C,
        #0C1712 65%,
        #10271C
    );

    border: 1px solid rgba(52,211,153,0.22);
    border-radius: 24px;
    padding: 35px;
    margin-bottom: 25px;
}

.hero-title {
    font-size: clamp(38px, 6vw, 65px);
    font-weight: 800;
    letter-spacing: -2.5px;
    color: #ECFDF5;
    line-height: 1.05;
}

.hero-title span {
    color: #34D399;
}

.hero-subtitle {
    color: #9BB9A8;
    font-size: 16px;
    margin-top: 14px;
}

.quote-box {
    background: rgba(16,185,129,0.08);
    border-left: 3px solid #34D399;
    padding: 18px 22px;
    border-radius: 8px;
    margin-top: 25px;
    color: #D1FAE5;
    font-size: 16px;
    font-style: italic;
}

.quote-author {
    color: #6EE7B7;
    font-size: 12px;
    margin-top: 8px;
    letter-spacing: 1px;
    text-transform: uppercase;
}

.section-label {
    color: #34D399;
    text-transform: uppercase;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 800;
}

.info-card {
    background: #101D17;
    border: 1px solid #1F3B2C;
    border-radius: 17px;
    padding: 22px;
    margin: 12px 0;
}

.result-card {
    background: linear-gradient(
        135deg,
        #102A1E,
        #112019
    );
    border: 1px solid #23734C;
    border-radius: 20px;
    padding: 25px;
    margin: 15px 0;
}

.metric {
    background: #12231A;
    border: 1px solid #234A35;
    padding: 17px;
    border-radius: 14px;
}

.metric-value {
    font-size: 27px;
    font-weight: 800;
    color: #6EE7B7;
    font-family: 'Space Grotesk';
}

.metric-label {
    color: #8BA999;
    font-size: 12px;
}

.stButton > button {
    background: linear-gradient(
        110deg,
        #059669,
        #10B981
    );
    color: white;
    border: none;
    border-radius: 11px;
    padding: 12px 25px;
    font-weight: 700;
    width: 100%;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #34D399;
    color: #07130D;
    transform: translateY(-2px);
}

div[data-testid="stFileUploader"] {
    background: #101D17;
    border: 1px dashed #287B50;
    border-radius: 16px;
    padding: 18px;
}

.stProgress > div > div {
    background-color: #34D399;
}

hr {
    border-color: #203B2C;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# 4. LOAD MODEL AND CATEGORY FILE
# ============================================================

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(
        MODEL_PATH,
        compile=False
    )


@st.cache_data
def load_categories():

    with open(CATEGORY_PATH, "r") as file:
        data = json.load(file)

    # Support common category JSON formats

    if isinstance(data, list):
        return [str(x) for x in data]

    if isinstance(data, dict):

        for key in [
            "class_names",
            "categories",
            "labels",
            "classes"
        ]:
            if key in data:
                return list(data[key])

        # Handle class-to-index dictionaries
        if all(
            isinstance(v, int)
            for v in data.values()
        ):
            return [
                k for k, v in
                sorted(data.items(), key=lambda x: x[1])
            ]

    raise ValueError(
        "Unrecognised category JSON structure."
    )


# ============================================================
# 5. IMAGE PREPROCESSING
# ============================================================

def preprocess_image(image):

    image = image.convert("RGB")

    image = image.resize(
        IMAGE_SIZE,
        Image.Resampling.BILINEAR
    )

    image_array = np.array(
        image,
        dtype=np.float32
    )

    image_array = tf.keras.applications.mobilenet_v2.preprocess_input(
        image_array
    )

    image_array = np.expand_dims(
        image_array,
        axis=0
    )

    return image_array


# ============================================================
# 6. PREDICTION ENGINE
# ============================================================

def classify_image(image, model, categories):

    processed = preprocess_image(image)

    predictions = model.predict(
        processed,
        verbose=0
    )[0]

    if len(predictions) != len(categories):
        raise ValueError(
            "Model output count does not match category count."
        )

    # Handle probability outputs and logits
    if (
        np.any(predictions < 0)
        or not np.isclose(
            np.sum(predictions),
            1.0,
            atol=0.02
        )
    ):
        predictions = tf.nn.softmax(
            predictions
        ).numpy()

    predictions = np.clip(
        predictions,
        0,
        1
    )

    predictions = predictions / np.sum(
        predictions
    )

    predicted_index = int(
        np.argmax(predictions)
    )

    predicted_category = str(
        categories[predicted_index]
    ).lower().strip()

    confidence = float(
        predictions[predicted_index]
    ) * 100

    top_indices = np.argsort(
        predictions
    )[::-1][:3]

    top_predictions = [
        (
            str(categories[i]),
            float(predictions[i]) * 100
        )
        for i in top_indices
    ]

    return (
        predicted_category,
        confidence,
        top_predictions
    )


# ============================================================
# 7. HERO SECTION
# ============================================================

st.markdown("""
<div class="hero">

    <div class="section-label">
        INTELLIGENT ENVIRONMENTAL TECHNOLOGY
    </div>

    <div class="hero-title">
        EcoSort <span>AI.</span>
    </div>

    <div class="hero-subtitle">
        Turning artificial intelligence into
        intelligent environmental action.
        <br>
        Identify. Understand. Dispose responsibly.
    </div>

    <div class="quote-box">
        " """ + DAILY_QUOTE + """ "

        <div class="quote-author">
            — The EcoSort Principle
        </div>
    </div>

</div>
""", unsafe_allow_html=True)

# ============================================================
# 8. SYSTEM OVERVIEW
# ============================================================

st.markdown(
    '<div class="section-label">SYSTEM OVERVIEW</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="metric">
        <div class="metric-value">06</div>
        <div class="metric-label">Waste Categories</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="metric">
        <div class="metric-value">CNN</div>
        <div class="metric-label">Deep Learning Architecture</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="metric">
        <div class="metric-value">AI</div>
        <div class="metric-label">Image-Based Classification</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# ============================================================
# 9. IMAGE UPLOAD INTERFACE
# ============================================================

st.markdown(
    '<div class="section-label">01 / IMAGE INPUT</div>',
    unsafe_allow_html=True
)

st.markdown(
    "### Upload a waste sample"
)

st.caption(
    "Submit a clear image of a single waste item "
    "for AI-based classification."
)

uploaded_file = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png"],
    help="Supported formats: JPG, JPEG and PNG."
)

if uploaded_file is not None:

    image = Image.open(uploaded_file).convert("RGB")

    left, right = st.columns(
        [1, 1],
        gap="large"
    )

    with left:

        st.image(
            image,
            caption="Uploaded waste sample",
            use_container_width=True
        )

    with right:

        st.markdown("""
        <div class="info-card">
            <div class="section-label">
                IMAGE ANALYSIS
            </div>
            <h3>Sample received</h3>
            Your image is ready for processing
            through the EcoSort AI classification
            pipeline.
            <br><br>
            <b>Input dimensions:</b>
        </div>
        """, unsafe_allow_html=True)

        st.write(
            f"{image.width} × {image.height} pixels"
        )

    st.write("")

    if st.button(
        "♻️  ANALYSE WASTE IMAGE",
        use_container_width=True
    ):

        try:

            with st.spinner(
                "Processing image through EcoSort AI..."
            ):

                model = load_model()

                categories = load_categories()

                category, confidence, top_predictions = (
                    classify_image(
                        image,
                        model,
                        categories
                    )
                )

            st.session_state["eco_result"] = {
                "category": category,
                "confidence": confidence,
                "top": top_predictions
            }

        except FileNotFoundError as e:

            st.error(
                f"Required model or category file missing: {e}"
            )

        except Exception as e:

            st.error(
                f"Classification error: {e}"
            )


# ============================================================
# 10. CLASSIFICATION RESULTS
# ============================================================

if "eco_result" in st.session_state:

    result = st.session_state["eco_result"]

    category = result["category"]

    confidence = result["confidence"]

    top_predictions = result["top"]

    guide = DISPOSAL_GUIDES.get(category)

    st.write("")
    st.divider()

    st.markdown(
        '<div class="section-label">02 / AI CLASSIFICATION RESULT</div>',
        unsafe_allow_html=True
    )

    if guide is not None:

        st.markdown(f"""
        <div class="result-card">

            <div class="section-label">
                PRIMARY PREDICTION
            </div>

            <h1 style="font-size:38px; margin-bottom:5px;">
                {guide['icon']} {guide['title']}
            </h1>

            <p style="color:#A7C9B5;">
                {guide['subtitle']}
            </p>

            <div style="
                display:inline-block;
                padding:7px 13px;
                border-radius:20px;
                background:#19432D;
                color:#6EE7B7;
                font-size:12px;
                font-weight:700;
            ">
                {guide['type']}
            </div>

        </div>
        """, unsafe_allow_html=True)

    else:

        st.warning(
            f"Predicted class: {category}. "
            "No disposal guide is configured for this label."
        )

    # Confidence indicator

    st.markdown("### Classification confidence")

    st.progress(
        min(max(confidence / 100, 0.0), 1.0)
    )

    st.markdown(
        f"**{confidence:.2f}%** model confidence"
    )

    st.caption(
        "Confidence is the model's output score, "
        "not a guarantee that the classification is correct."
    )

    # Top 3 predictions

    st.markdown("### Prediction distribution")

    for label, score in top_predictions:

        st.write(
            f"**{label.capitalize()}** — {score:.2f}%"
        )

        st.progress(
            min(max(score / 100, 0.0), 1.0)
        )

    # ========================================================
    # 11. SCIENTIFIC DISPOSAL GUIDANCE
    # ========================================================

    if guide is not None:

        st.divider()

        st.markdown(
            '<div class="section-label">03 / SCIENTIFIC DISPOSAL INTELLIGENCE</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            f"## {guide['icon']} {guide['title']}"
        )

        st.markdown("### Material science")

        st.markdown(
            f'<div class="info-card">{guide["science"]}</div>',
            unsafe_allow_html=True
        )

        # Preparation

        st.markdown("### 1. Preparation before disposal")

        for item in guide["preparation"]:

            st.markdown(
                f"- {item}"
            )

        # Processing

        st.markdown("### 2. Scientific recycling / treatment pathway")

        for index, item in enumerate(
            guide["processing"],
            start=1
        ):

            st.markdown(
                f"**Stage {index}:** {item}"
            )

        # Avoid

        st.markdown("### 3. Contamination prevention and safety")

        for item in guide["avoid"]:

            st.warning(item)

        # Environmental impact

        st.markdown("### 4. Environmental significance")

        st.markdown(
            f'<div class="info-card">{guide["environment"]}</div>',
            unsafe_allow_html=True
        )

        # ====================================================
        # 12. IMPORTANT SEGREGATION NOTE
        # ====================================================

        st.markdown("### 5. Correct waste segregation")

        st.info("""
        **Important:** EcoSort AI identifies the visual
        material category. It does not determine the
        complete chemical composition, contamination
        level or legal disposal status of an item.

        Under India's Solid Waste Management Rules, 2026,
        household waste is segregated into four streams:

        - Wet waste
        - Dry waste
        - Sanitary waste
        - Special-care waste

        Batteries, medicines, electronic waste, chemicals
        and sanitary products must not be treated as
        ordinary recyclable or residual waste.

        Follow the instructions of your authorised
        municipal waste collector and designated
        collection facilities.
        """)

# ============================================================
# 13. FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:25px 10px;
">

    <div style="
        font-family:'Space Grotesk';
        font-size:25px;
        font-weight:800;
        color:#34D399;
    ">
        EcoSort AI
    </div>

    <p style="
        color:#8BA999;
        font-size:13px;
    ">
        Intelligent Waste Classification
        · Sustainable Resource Management
        · Artificial Intelligence
    </p>

    <p style="
        color:#557362;
        font-size:11px;
    ">
        A student-led environmental technology project.
        <br>
        AI-assisted identification. Responsible human decision-making.
    </p>

</div>
""", unsafe_allow_html=True)
