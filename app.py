
import streamlit as st
import tensorflow as tf
import numpy as np
import json
import pandas as pd
from datetime import date, datetime
from PIL import Image

# ============================================================
# ECOSORT AI 4.0 - WASTE AUDIT & SCAN HISTORY
# ============================================================

st.set_page_config(
    page_title="EcoSort AI | Waste Intelligence",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

MODEL_PATH = "ecosort_final.keras"
CATEGORY_PATH = "ecosort_categories.json"
IMAGE_SIZE = (160, 160)

# ============================================================
# SESSION HISTORY
# ============================================================

if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

if "eco_result" not in st.session_state:
    st.session_state.eco_result = None

# ============================================================
# QUOTES
# ============================================================

QUOTES = [
    "Waste is not the end of a resource; it is the beginning of a better system.",
    "The future is not disposable. Neither should our resources be.",
    "A sustainable tomorrow begins with an intelligent decision today.",
    "What we choose to discard determines the world we choose to inhabit.",
    "There is no such thing as waste, only resources waiting for another purpose."
]

DAILY_QUOTE = QUOTES[date.today().toordinal() % len(QUOTES)]

# ============================================================
# MATERIAL GUIDES
# ============================================================

GUIDES = {
    "cardboard": {
        "title": "Cardboard Waste",
        "icon": "📦",
        "subtitle": "Cellulose-fibre material",
        "stream": "Dry waste",
        "recyclability": "Generally recyclable when clean and dry.",
        "potential": "Suitable cardboard fibres can be recovered through repulping and used to manufacture recycled paperboard.",
        "benefit": "Fibre recovery can reduce demand for virgin pulp and improve resource efficiency.",
        "risk": "Wet, mouldy, wax-coated or heavily food-contaminated cardboard may be rejected by conventional paper recyclers.",
        "science": "Corrugated cardboard is primarily made from cellulose fibres. Its layered structure commonly includes flat linerboards and a fluted middle layer.",
        "prepare": [
            "Empty the box and remove loose plastic wrapping.",
            "Keep cardboard dry.",
            "Flatten boxes to reduce storage volume.",
            "Separate greasy or heavily food-soiled cardboard.",
            "Follow local instructions for coated or laminated board."
        ],
        "process": [
            "Collection and sorting by grade.",
            "Repulping to disperse cellulose fibres in water.",
            "Screening and cleaning to remove contaminants.",
            "Optional de-inking or further cleaning.",
            "Sheet formation, pressing and drying."
        ],
        "warnings": [
            "Do not burn cardboard.",
            "Do not mix wet or mould-contaminated material with clean recyclables.",
            "Not all coated or waxed board is accepted."
        ]
    },

    "glass": {
        "title": "Glass Waste",
        "icon": "🫙",
        "subtitle": "Inorganic silica-based material",
        "stream": "Dry waste",
        "recyclability": "Container glass is often recyclable where accepted.",
        "potential": "Suitable container glass can be processed into cullet and remelted into new glass products.",
        "benefit": "Recovered cullet can reduce demand for virgin glass-making raw materials.",
        "risk": "Ceramics, stones, mirrors and heat-resistant glass can contaminate ordinary container-glass batches.",
        "science": "Common container glass is usually soda-lime-silica glass. Its composition and melting behaviour differ from borosilicate glass, mirrors and ceramics.",
        "prepare": [
            "Empty containers where practical.",
            "Separate container glass from ceramics and mirrors.",
            "Keep colour-separated glass where required.",
            "Place broken glass in a rigid, labelled container according to local instructions.",
            "Never handle broken glass with bare hands."
        ],
        "process": [
            "Collection and sorting.",
            "Removal of caps, labels and foreign materials.",
            "Crushing suitable glass into cullet.",
            "Screening to remove contaminants.",
            "Melting and forming new glass products."
        ],
        "warnings": [
            "Never handle broken glass with bare hands.",
            "Do not mix ceramics with ordinary bottle glass.",
            "Follow local instructions for broken glass."
        ]
    },

    "metal": {
        "title": "Metal Waste",
        "icon": "🥫",
        "subtitle": "Ferrous and non-ferrous materials",
        "stream": "Dry waste",
        "recyclability": "Many common metal items are recyclable through suitable facilities.",
        "potential": "Recovered metals can be sorted and used as secondary raw materials.",
        "benefit": "Metal recovery can reduce demand for primary ore extraction.",
        "risk": "Batteries, electronic assemblies and chemical containers require separate handling.",
        "science": "Iron and steel are ferrous metals. Aluminium and copper are non-ferrous. Sorting can use magnets and other mechanical separation techniques.",
        "prepare": [
            "Empty ordinary food and beverage containers where safe.",
            "Keep metal packaging separate from wet waste.",
            "Separate aluminium and steel if requested.",
            "Do not mix batteries or electronic equipment with ordinary scrap.",
            "Use designated collection for unusual metal items."
        ],
        "process": [
            "Collection and material identification.",
            "Sorting using magnetic or mechanical methods.",
            "Cleaning and size reduction.",
            "Melting and refining appropriate recovered metal.",
            "Manufacturing secondary metal products."
        ],
        "warnings": [
            "Do not dismantle electrical equipment.",
            "Batteries need designated collection arrangements.",
            "Do not put pressurised containers into ordinary scrap batches."
        ]
    },

    "paper": {
        "title": "Paper Waste",
        "icon": "📄",
        "subtitle": "Cellulose-fibre material",
        "stream": "Dry waste",
        "recyclability": "Many clean paper grades are recyclable.",
        "potential": "Suitable paper can be repulped and used in recycled paper products.",
        "benefit": "Fibre recovery can reduce demand for virgin pulp.",
        "risk": "Wet, greasy, laminated or contaminated paper may be unsuitable for conventional recycling.",
        "science": "Paper is formed from a network of cellulose fibres. Recycling disperses suitable paper in water to form pulp. Fibre quality can decline over repeated recycling cycles.",
        "prepare": [
            "Keep newspapers and office paper dry.",
            "Remove plastic covers and metal spirals where practical.",
            "Separate laminated and coated paper if requested.",
            "Keep greasy paper out of clean paper batches.",
            "Store paper in a dry place."
        ],
        "process": [
            "Collection and sorting by paper grade.",
            "Repulping through agitation in water.",
            "Screening and cleaning.",
            "De-inking where required.",
            "Sheet formation, pressing and drying."
        ],
        "warnings": [
            "Do not mix wet or mould-contaminated paper with clean recyclables.",
            "Not all coated or thermal papers are accepted.",
            "Follow local instructions for shredded paper."
        ]
    },

    "plastic": {
        "title": "Plastic Waste",
        "icon": "🧴",
        "subtitle": "Synthetic polymer-based material",
        "stream": "Dry waste",
        "recyclability": "Depends on polymer type and local facility.",
        "potential": "Suitable, correctly sorted plastic can be processed into flakes or recycled polymer feedstock.",
        "benefit": "Appropriate recovery can reduce plastic leakage into ecosystems and demand for some virgin polymer feedstocks.",
        "risk": "Mixed polymers, multilayer packaging and contamination can make recycling difficult.",
        "science": "Plastics are polymers made of long molecular chains. Common families include PET, HDPE, PVC, LDPE, PP and PS. Their chemistry and additives affect recycling. A resin code does not guarantee local recyclability.",
        "prepare": [
            "Check the resin identification mark where available.",
            "Empty containers where practical.",
            "Separate different plastic types if required.",
            "Remove detachable non-plastic components where practical.",
            "Keep accepted packaging reasonably clean and dry."
        ],
        "process": [
            "Collection and sorting by polymer type.",
            "Removal of contaminants.",
            "Shredding into flakes.",
            "Washing and drying.",
            "Extrusion and pelletisation where suitable."
        ],
        "warnings": [
            "A resin code does not guarantee acceptance by a local recycler.",
            "Do not burn plastics.",
            "Keep chemical containers and batteries out of ordinary plastic recycling.",
            "Multilayer packaging may need specialised treatment."
        ]
    },

    "trash": {
        "title": "Residual / Other Waste",
        "icon": "🗑️",
        "subtitle": "Requires further identification",
        "stream": "Do not infer stream from this AI label",
        "recyclability": "Unknown until composition and local options are assessed.",
        "potential": "Some objects classified as residual may contain recoverable components.",
        "benefit": "Further sorting can recover suitable materials and reduce final disposal.",
        "risk": "Unidentified items may require specialised handling.",
        "science": "This is a broad visual model class, not a chemical or legal waste classification. Appearance alone cannot establish composition or hazard status.",
        "prepare": [
            "Inspect the item and packaging for material information.",
            "Separate identifiable recyclable components only where safe.",
            "Keep food and garden waste in the wet-waste stream.",
            "Identify sanitary and special-care waste separately.",
            "Ask the authorised collector about unusual items."
        ],
        "process": [
            "Secondary sorting and material identification.",
            "Recovery of suitable recyclable fractions.",
            "Separate treatment of suitable organic fractions.",
            "Authorised treatment for special waste.",
            "Permitted disposal of remaining residual waste."
        ],
        "warnings": [
            "Do not assume this label includes batteries, chemicals or e-waste.",
            "Do not openly dump or burn unidentified waste.",
            "The AI label does not prove an item is non-recyclable."
        ]
    }
}

# ============================================================
# STYLING
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, rgba(16,185,129,.12), transparent 38%),
        radial-gradient(ellipse at 90% 40%, rgba(5,150,105,.07), transparent 35%),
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
    background: linear-gradient(135deg, #10251C, #0C1712 65%, #10271C);
    border: 1px solid rgba(52,211,153,.22);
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
    background: rgba(16,185,129,.08);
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

.info-card, .impact-card {
    background: #101D17;
    border: 1px solid #1F3B2C;
    border-radius: 17px;
    padding: 20px;
    margin: 10px 0;
}

.result-card {
    background: linear-gradient(135deg, #102A1E, #112019);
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
    min-height: 95px;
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
    background: linear-gradient(110deg, #059669, #10B981);
    color: white;
    border: 0;
    border-radius: 11px;
    padding: 12px 25px;
    font-weight: 700;
    width: 100%;
}

.stButton > button:hover {
    background: #34D399;
    color: #07130D;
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
# MODEL LOADING
# ============================================================

@st.cache_resource
def load_model():
    return tf.keras.models.load_model(
        MODEL_PATH,
        compile=False
    )


@st.cache_data
def load_categories():
    with open(CATEGORY_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return [str(x) for x in data]

    if isinstance(data, dict):
        for key in ("class_names", "categories", "labels", "classes"):
            if key in data:
                return [str(x) for x in data[key]]

        if data and all(isinstance(v, int) for v in data.values()):
            return [
                k for k, v in sorted(
                    data.items(),
                    key=lambda x: x[1]
                )
            ]

    raise ValueError("Unrecognised category JSON structure.")


def preprocess_image(image):
    image = image.convert("RGB").resize(
        IMAGE_SIZE,
        Image.Resampling.BILINEAR
    )

    arr = np.asarray(image, dtype=np.float32)

    # Must match preprocessing used during model training.
    arr = tf.keras.applications.mobilenet_v2.preprocess_input(arr)

    return np.expand_dims(arr, axis=0)


def classify_image(image, model, categories):
    raw = np.asarray(
        model.predict(preprocess_image(image), verbose=0)[0],
        dtype=np.float64
    )

    if len(raw) != len(categories):
        raise ValueError(
            "Model output count does not match category count."
        )

    if np.any(raw < 0) or not np.isclose(raw.sum(), 1.0, atol=0.02):
        raw = tf.nn.softmax(raw).numpy()

    raw = np.clip(raw, 0, 1)
    raw = raw / raw.sum()

    order = np.argsort(raw)[::-1][:3]

    return (
        str(categories[int(order[0])]).lower().strip(),
        float(raw[order[0]] * 100),
        [
            (str(categories[i]), float(raw[i] * 100))
            for i in order
        ]
    )


# ============================================================
# REUSABLE METRIC CARD
# ============================================================

def metric_card(value, label):
    st.markdown(
        f"""
        <div class="metric">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# HERO
# ============================================================

st.markdown(f"""
<div class="hero">
    <div class="section-label">INTELLIGENT ENVIRONMENTAL TECHNOLOGY</div>
    <div class="hero-title">EcoSort <span>AI.</span></div>
    <div class="hero-subtitle">
        Turning artificial intelligence into intelligent environmental action.
        <br>
        Identify. Understand. Track. Improve.
    </div>
    <div class="quote-box">
        "{DAILY_QUOTE}"
        <div class="quote-author">— The EcoSort Principle</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="section-label">SYSTEM OVERVIEW</div>',
    unsafe_allow_html=True
)

a, b, c = st.columns(3)

with a:
    metric_card("06", "Waste Categories")

with b:
    metric_card("CNN", "Deep Learning Architecture")

with c:
    metric_card("4.0", "Waste Audit & Analytics")


# ============================================================
# IMAGE UPLOAD
# ============================================================

st.write("")

st.markdown(
    '<div class="section-label">01 / IMAGE INPUT</div>',
    unsafe_allow_html=True
)

st.markdown("### Upload a waste sample")

st.caption(
    "Upload a clear image of one waste item for AI classification."
)

uploaded = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png"]
)

weight = st.number_input(
    "Optional waste weight (kg)",
    min_value=0.0,
    max_value=100000.0,
    value=0.0,
    step=0.1,
    format="%.2f",
    help="Enter the approximate mass of the item or batch."
)

if uploaded is not None:

    image = Image.open(uploaded).convert("RGB")

    left, right = st.columns(2, gap="large")

    with left:
        st.image(
            image,
            caption="Uploaded waste sample",
            use_container_width=True
        )

    with right:
        st.markdown(
            """
            <div class="info-card">
                <div class="section-label">IMAGE ANALYSIS</div>
                <h3>Sample received</h3>
                Ready for processing through the EcoSort AI classification pipeline.
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write(
            f"**Image dimensions:** {image.width} × {image.height} pixels"
        )

    if st.button(
        "♻️ ANALYSE WASTE IMAGE",
        use_container_width=True
    ):

        try:
            with st.spinner("Processing image through EcoSort AI..."):

                model = load_model()
                categories = load_categories()

                category, confidence, top = classify_image(
                    image,
                    model,
                    categories
                )

                timestamp = datetime.now()

                guide = GUIDES.get(category)

                scan_record = {
                    "Scan ID": len(st.session_state.scan_history) + 1,
                    "Date": timestamp.strftime("%Y-%m-%d"),
                    "Time": timestamp.strftime("%H:%M:%S"),
                    "Category": category.capitalize(),
                    "Confidence (%)": round(confidence, 2),
                    "Weight (kg)": round(float(weight), 2)
                }

                # Add a record only when the user clicks Analyse.
                st.session_state.scan_history.append(scan_record)

                st.session_state.eco_result = {
                    "category": category,
                    "confidence": confidence,
                    "top": top,
                    "weight": float(weight),
                    "timestamp": timestamp
                }

        except FileNotFoundError as e:
            st.error(f"Required model or category file missing: {e}")

        except Exception as e:
            st.error(f"Classification error: {e}")


# ============================================================
# CLASSIFICATION RESULT
# ============================================================

if st.session_state.eco_result is not None:

    result = st.session_state.eco_result

    category = result["category"]
    confidence = result["confidence"]
    guide = GUIDES.get(category)

    st.divider()

    st.markdown(
        '<div class="section-label">02 / AI CLASSIFICATION RESULT</div>',
        unsafe_allow_html=True
    )

    if guide:

        st.markdown(f"""
        <div class="result-card">
            <div class="section-label">PRIMARY PREDICTION</div>
            <h1 style="font-size:36px;margin-bottom:5px;">
                {guide['icon']} {guide['title']}
            </h1>
            <p style="color:#A7C9B5;">{guide['subtitle']}</p>
            <div style="
                display:inline-block;
                padding:7px 13px;
                border-radius:20px;
                background:#19432D;
                color:#6EE7B7;
                font-size:12px;
                font-weight:700;
            ">
                {guide['stream']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.warning(f"Predicted class: {category}. No guide is configured.")

    st.markdown("### Classification confidence")

    st.progress(
        min(max(confidence / 100, 0.0), 1.0)
    )

    st.markdown(f"**{confidence:.2f}%** model output score")

    st.caption(
        "This score is not a guarantee of correctness "
        "and may not be a calibrated probability."
    )

    st.markdown("### Top predictions")

    for label, score in result["top"]:
        st.write(f"**{label.capitalize()} — {score:.2f}%**")
        st.progress(min(max(score / 100, 0.0), 1.0))


# ============================================================
# ENVIRONMENTAL IMPACT DASHBOARD
# ============================================================

if st.session_state.eco_result is not None:

    result = st.session_state.eco_result
    guide = GUIDES.get(result["category"])

    if guide:

        st.divider()

        st.markdown(
            '<div class="section-label">03 / ENVIRONMENTAL INTELLIGENCE</div>',
            unsafe_allow_html=True
        )

        st.markdown("## 🌍 Environmental Impact Dashboard")

        x, y = st.columns(2)

        with x:
            st.markdown(
                f"""
                <div class="impact-card">
                    <div class="section-label">MATERIAL STREAM</div>
                    <h3>{guide["stream"]}</h3>
                    <p>{guide["recyclability"]}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        with y:
            st.markdown(
                """
                <div class="impact-card">
                    <div class="section-label">RECOVERY POTENTIAL</div>
                    <h3>Facility-dependent</h3>
                    <p>Actual recovery depends on composition, cleanliness and local processing access.</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("### Resource recovery insight")
        st.info(guide["potential"])

        st.markdown("### Environmental significance")
        st.success(guide["benefit"])

        st.markdown("### Improper disposal considerations")
        st.warning(guide["risk"])

        st.markdown("### ⚖️ Quantity-based estimate")

        if result["weight"] > 0:

            recovery_pct = st.slider(
                "Assumed recoverable fraction (%)",
                min_value=0,
                max_value=100,
                value=70,
                step=5,
                key="current_recovery_pct"
            )

            recoverable = result["weight"] * recovery_pct / 100
            remaining = result["weight"] - recoverable

            p, q = st.columns(2)

            with p:
                metric_card(f"{recoverable:.2f} kg", "Illustrative potentially recoverable mass")

            with q:
                metric_card(f"{remaining:.2f} kg", "Outside assumed recovery fraction")

            st.progress(recovery_pct / 100)

            st.caption(
                "This is a user-selected scenario assumption, "
                "not a measured recycling rate or a guarantee of recovery."
            )

        else:
            st.info(
                "No weight was entered for this scan. "
                "The environmental dashboard works without it."
            )

        st.caption(
            "No CO₂-equivalent savings are calculated because those depend "
            "on material subtype, local processing route, transport and energy mix."
        )

        st.divider()

        st.markdown(
            '<div class="section-label">04 / SCIENTIFIC DISPOSAL INTELLIGENCE</div>',
            unsafe_allow_html=True
        )

        st.markdown("## Material science")

        st.markdown(
            f'<div class="info-card">{guide["science"]}</div>',
            unsafe_allow_html=True
        )

        st.markdown("### 1. Preparation before disposal")

        for item in guide["prepare"]:
            st.markdown(f"- {item}")

        st.markdown("### 2. Recycling / treatment pathway")

        for i, item in enumerate(guide["process"], start=1):
            st.markdown(f"**Stage {i}:** {item}")

        st.markdown("### 3. Contamination prevention and safety")

        for item in guide["warnings"]:
            st.warning(item)

        st.markdown("### 4. Correct waste segregation in India")

        st.info(
            "The Solid Waste Management Rules, 2026 provide for "
            "four-stream segregation at source: wet waste, dry waste, "
            "sanitary waste and special-care waste. The six visual labels "
            "used by this AI are not a substitute for those legal waste "
            "streams. Follow instructions from authorised local collectors."
        )


# ============================================================
# 05 / WASTE AUDIT & SCAN HISTORY
# ============================================================

st.divider()

st.markdown(
    '<div class="section-label">05 / WASTE AUDIT & ANALYTICS</div>',
    unsafe_allow_html=True
)

st.markdown("## 📊 Waste Audit Dashboard")

history = st.session_state.scan_history

if len(history) == 0:

    st.info(
        "No scan records yet. Analyse your first waste image "
        "to start building your waste audit."
    )

else:

    df = pd.DataFrame(history)

    total_scans = len(df)
    total_weight = df["Weight (kg)"].sum()

    category_counts = df["Category"].value_counts()

    most_common = (
        category_counts.index[0]
        if len(category_counts) > 0
        else "None"
    )

    average_confidence = df["Confidence (%)"].mean()

    # --------------------------------------------------------
    # SUMMARY METRICS
    # --------------------------------------------------------

    st.markdown("### Audit overview")

    a, b = st.columns(2)
    c, d = st.columns(2)

    with a:
        metric_card(total_scans, "Total items scanned")

    with b:
        metric_card(f"{total_weight:.2f} kg", "Total recorded weight")

    with c:
        metric_card(most_common, "Most detected category")

    with d:
        metric_card(f"{average_confidence:.2f}%", "Average model score")

    # --------------------------------------------------------
    # CATEGORY DISTRIBUTION
    # --------------------------------------------------------

    st.markdown("### Waste category distribution")

    category_data = (
        df["Category"]
        .value_counts()
        .reindex(
            ["Cardboard", "Glass", "Metal", "Paper", "Plastic", "Trash"],
            fill_value=0
        )
    )

    st.bar_chart(category_data)

    st.caption(
        "The chart shows the number of recorded scans in each category."
    )

    # --------------------------------------------------------
    # SCAN ACTIVITY TIMELINE
    # --------------------------------------------------------

    st.markdown("### Scan activity timeline")

    timeline = (
        df.groupby("Date")
        .size()
        .reset_index(name="Scans")
    )

    timeline = timeline.set_index("Date")

    st.line_chart(timeline)

    # --------------------------------------------------------
    # CATEGORY WEIGHT ANALYSIS
    # --------------------------------------------------------

    st.markdown("### Recorded weight by category")

    weight_data = (
        df.groupby("Category")["Weight (kg)"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(weight_data)

    st.caption(
        "Only weights entered by the user are included. "
        "Zero-weight scans are still included in item counts."
    )

    # --------------------------------------------------------
    # SCAN HISTORY TABLE
    # --------------------------------------------------------

    st.markdown("### Complete scan history")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------------
    # CSV EXPORT
    # --------------------------------------------------------

    st.markdown("### Export your audit report")

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ DOWNLOAD SCAN HISTORY (CSV)",
        data=csv_data,
        file_name="EcoSort_AI_Waste_Audit.csv",
        mime="text/csv",
        use_container_width=True
    )

    # --------------------------------------------------------
    # CLEAR HISTORY
    # --------------------------------------------------------

    st.markdown("### History management")

    confirm_clear = st.checkbox(
        "I understand that clearing history will remove all current session records."
    )

    if st.button(
        "🗑️ CLEAR SCAN HISTORY",
        use_container_width=True,
        disabled=not confirm_clear
    ):

        st.session_state.scan_history = []
        st.session_state.eco_result = None

        st.rerun()


# ============================================================
# FOOTER
# ============================================================

st.divider()

footer_html = """
<div style="text-align:center; padding:35px 10px; font-family:Arial,sans-serif;">

<div style="font-size:30px; font-weight:800; color:#34D399;">
EcoSort AI
</div>

<p style="color:#8BA999; font-size:13px;">
Intelligent Waste Classification<br>
Sustainable Resource Management<br>
Artificial Intelligence
</p>

<div style="width:60px; height:2px; background:#34D399; margin:22px auto;"></div>

<p style="color:#8BA999; font-size:12px; letter-spacing:2px;">
DESIGNED &amp; DEVELOPED BY
</p>

<div style="font-size:24px; font-weight:700; color:#ECFDF5; margin:8px 0;">
Aryan Mohanty
</div>

<p style="color:#557362; font-size:11px;">
A student-led environmental technology project.<br>
AI-assisted identification. Responsible human decision-making.
</p>

<p style="color:#34D399; font-size:11px; letter-spacing:1.5px; margin-top:20px;">
THINK GREEN. ACT INTELLIGENTLY.
</p>

</div>
"""

st.markdown(footer_html, unsafe_allow_html=True)
