import streamlit as st
import tensorflow as tf
import numpy as np
import json
from datetime import date
from PIL import Image
import pandas as pd

# ============================================================
# EcoSort AI 3.0 | Environmental Intelligence Platform
# ============================================================

st.set_page_config(
    page_title="EcoSort AI | Environmental Intelligence",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

MODEL_PATH = "ecosort_final.keras"
CATEGORY_PATH = "ecosort_categories.json"
IMAGE_SIZE = (160, 160)

QUOTES = [
    "Waste is not the end of a resource; it is the beginning of a better system.",
    "The future is not disposable. Neither should our resources be.",
    "A sustainable tomorrow begins with an intelligent decision today.",
    "What we choose to discard determines the world we choose to inhabit.",
    "There is no such thing as waste, only resources waiting for another purpose."
]

DAILY_QUOTE = QUOTES[date.today().toordinal() % len(QUOTES)]

# The recovery fraction is an editable scenario assumption,
# NOT a measured recycling rate.

GUIDES = {
    "cardboard": {
        "title": "Cardboard Waste",
        "icon": "📦",
        "subtitle": "Cellulose-fibre material",
        "stream": "Dry waste",
        "recyclability": "Generally recyclable when clean and dry",
        "potential": "Cardboard fibres can be recovered through repulping and used to manufacture recycled paperboard and packaging.",
        "benefit": "Fibre recovery can reduce demand for virgin pulp and support more efficient use of forest-based raw materials.",
        "risk": "Wet, mouldy, wax-coated or heavily food-contaminated cardboard may be rejected by conventional paper recyclers.",
        "science": "Corrugated cardboard is made mainly from cellulose fibres. Its layered structure commonly includes flat linerboards and a fluted middle layer. During recycling, suitable fibres are dispersed in water, screened and formed into new paper products.",
        "prepare": [
            "Empty the box and remove loose plastic wrapping, tapes and non-paper attachments where practical.",
            "Keep cardboard dry; moisture can weaken fibres and encourage mould.",
            "Flatten boxes to reduce storage and transport volume.",
            "Separate greasy or heavily food-soiled cardboard from clean paper recyclables.",
            "Follow the local collector's instructions for coated or laminated board."
        ],
        "process": [
            "Collection and sorting by grade.",
            "Repulping to disperse cellulose fibres in water.",
            "Screening and cleaning to remove adhesives and contaminants.",
            "Optional de-inking or further cleaning, depending on feedstock.",
            "Sheet formation, pressing and drying into recycled paperboard."
        ],
        "warnings": [
            "Do not burn cardboard.",
            "Do not mix wet or mould-contaminated material with clean recyclables.",
            "Not every coated, waxed or food-soiled board is accepted by paper mills."
        ]
    },

    "glass": {
        "title": "Glass Waste",
        "icon": "🫙",
        "subtitle": "Inorganic silica-based material",
        "stream": "Dry waste",
        "recyclability": "Container glass is often recyclable where accepted",
        "potential": "Suitable container glass can be processed into cullet and remelted to manufacture new glass products.",
        "benefit": "Using recovered cullet can reduce demand for virgin glass-making raw materials and may reduce furnace energy requirements.",
        "risk": "Ceramics, stones, mirrors and heat-resistant glass can contaminate ordinary container-glass batches.",
        "science": "Common container glass is usually soda-lime-silica glass. Its composition and melting behaviour differ from borosilicate laboratory glass, mirrors and ceramic materials. Recycling facilities therefore need appropriate sorting and contaminant removal.",
        "prepare": [
            "Empty containers and remove loose residues where practical.",
            "Separate container glass from ceramics, stones, mirrors and window glass unless the facility accepts them together.",
            "Keep colour-separated glass where required by the collector.",
            "Do not put broken glass loose into bags; use a rigid, clearly labelled container and follow local collection instructions.",
            "Never handle broken glass with bare hands."
        ],
        "process": [
            "Collection and sorting by glass type and, where required, colour.",
            "Removal of caps, labels and foreign materials.",
            "Crushing suitable glass into cullet.",
            "Screening to remove ceramic, stone and metal contaminants.",
            "Melting suitable cullet and forming new glass products."
        ],
        "warnings": [
            "Never handle broken glass with bare hands.",
            "Do not mix ceramics or heat-resistant laboratory glass with ordinary bottle glass.",
            "Follow local instructions for broken glass and non-container glass."
        ]
    },

    "metal": {
        "title": "Metal Waste",
        "icon": "🥫",
        "subtitle": "Ferrous and non-ferrous materials",
        "stream": "Dry waste",
        "recyclability": "Many common metal items are recyclable through suitable facilities",
        "potential": "Recovered metals can be sorted, processed and used as secondary raw materials.",
        "benefit": "Metal recovery can reduce demand for primary ore extraction and energy-intensive production of virgin metals.",
        "risk": "Batteries, electronic assemblies, pressurised containers and chemical residues require separate handling.",
        "science": "Iron and steel are ferrous metals; aluminium and copper are non-ferrous. Sorting methods can include magnets for suitable ferrous metals and eddy-current separators for some non-ferrous metals. The exact process depends on the alloy and item.",
        "prepare": [
            "Empty ordinary food and beverage containers where safe and practical.",
            "Keep metal packaging separate from wet and organic waste.",
            "Separate aluminium and steel if requested by the collection facility.",
            "Do not put batteries, electronic equipment or chemical containers into ordinary scrap-metal collection.",
            "Use designated collection arrangements for large or unusual metal items."
        ],
        "process": [
            "Collection and material identification.",
            "Sorting using manual, magnetic or other mechanical methods.",
            "Cleaning and size reduction at authorised facilities.",
            "Melting and refining appropriate recovered metal.",
            "Casting or processing into secondary metal products."
        ],
        "warnings": [
            "Do not dismantle electrical or electronic equipment.",
            "Batteries and chemical containers need designated collection routes.",
            "Do not place pressurised containers in ordinary scrap-metal batches."
        ]
    },

    "paper": {
        "title": "Paper Waste",
        "icon": "📄",
        "subtitle": "Cellulose-fibre material",
        "stream": "Dry waste",
        "recyclability": "Many clean paper grades are recyclable",
        "potential": "Suitable paper can be repulped and its fibres used in recycled paper products.",
        "benefit": "Fibre recovery can reduce demand for virgin pulp and support more efficient material use.",
        "risk": "Wet, greasy, laminated or chemically contaminated paper may be unsuitable for conventional paper recycling.",
        "science": "Paper is formed from a network of cellulose fibres. Recycling disperses suitable paper in water to form pulp. Screening, cleaning and sometimes de-inking prepare the fibres for reuse. Fibre quality can decline over repeated recycling cycles.",
        "prepare": [
            "Keep newspapers, notebooks and office paper dry.",
            "Remove plastic covers, metal spirals and other non-paper components where practical.",
            "Separate laminated, wax-coated and thermal paper if the local recycler requests it.",
            "Keep greasy or food-soiled paper out of clean paper batches.",
            "Store paper in a dry place."
        ],
        "process": [
            "Collection and sorting by paper grade.",
            "Repulping through agitation in water.",
            "Screening and cleaning to remove contaminants.",
            "De-inking where required by the paper grade.",
            "Sheet formation, pressing and drying."
        ],
        "warnings": [
            "Do not mix wet or mould-contaminated paper with clean recyclables.",
            "Not all coated, laminated or thermal papers are accepted.",
            "Follow the local facility's rules for shredded paper."
        ]
    },

    "plastic": {
        "title": "Plastic Waste",
        "icon": "🧴",
        "subtitle": "Synthetic polymer-based material",
        "stream": "Dry waste",
        "recyclability": "Depends strongly on polymer type and local facility",
        "potential": "Suitable, correctly sorted plastic can be processed into flakes or recycled polymer feedstock.",
        "benefit": "Appropriate recovery can reduce plastic leakage into ecosystems and demand for some virgin polymer feedstocks.",
        "risk": "Mixed polymers, multilayer packaging, additives and contamination can make recycling difficult or unsuitable.",
        "science": "Plastics are polymers made of long molecular chains. Common resin families include PET, HDPE, PVC, LDPE, PP and PS. Their chemistry, additives, colour, form and contamination affect sorting and recycling. A resin code identifies a polymer family; it does not guarantee local recyclability.",
        "prepare": [
            "Check the packaging resin identification mark where available.",
            "Empty containers and remove remaining product residues where practical.",
            "Separate different plastic types if required by the collection system.",
            "Remove detachable non-plastic components where practical.",
            "Keep accepted plastic packaging reasonably clean and dry."
        ],
        "process": [
            "Collection and sorting by polymer type.",
            "Removal of non-plastic contaminants.",
            "Shredding into flakes.",
            "Washing and drying suitable material.",
            "Extrusion and pelletisation where the polymer and process permit."
        ],
        "warnings": [
            "A resin identification code does not guarantee acceptance by a local recycler.",
            "Do not burn plastics; combustion can release harmful pollutants.",
            "Keep chemical containers, batteries and electronic components out of ordinary plastic recycling.",
            "Multilayer and mixed-material packaging may require a specialised route."
        ]
    },

    "trash": {
        "title": "Residual / Other Waste",
        "icon": "🗑️",
        "subtitle": "Requires further identification",
        "stream": "Do not infer stream from this AI label",
        "recyclability": "Unknown until composition and local options are assessed",
        "potential": "Some objects classified as residual may contain recoverable components; others require specialised treatment.",
        "benefit": "Further sorting can recover suitable materials and reduce the amount requiring final disposal.",
        "risk": "Treating unidentified items as ordinary residual waste can mishandle batteries, chemicals, e-waste or sanitary waste.",
        "science": "This is a broad visual model class, not a chemical or legal waste classification. Appearance alone cannot establish composition, contamination, hazard status or the correct treatment route.",
        "prepare": [
            "Inspect the item and packaging for material and hazard information.",
            "Separate clearly identifiable recyclable components only where safe and practical.",
            "Keep food and garden waste in the wet-waste stream.",
            "Identify sanitary and special-care waste separately.",
            "Ask the authorised municipal collector about unidentified or unusual items."
        ],
        "process": [
            "Secondary sorting and material identification.",
            "Recovery of suitable recyclable fractions.",
            "Separate biological treatment for suitable organic fractions.",
            "Authorised treatment for special or hazardous fractions.",
            "Final disposal only through permitted facilities for the remaining residual fraction."
        ],
        "warnings": [
            "Do not assume this label includes batteries, medicines, chemicals, e-waste or sanitary waste.",
            "Do not openly dump or burn unidentified waste.",
            "The model's 'trash' label is not proof that an item is non-recyclable."
        ]
    }
}

# ============================================================
# STYLE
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
# MODEL + CATEGORY LOADING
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

    # Must match the preprocessing used during model training.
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

    # Convert logits to probabilities only when outputs
    # do not already look like probabilities.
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
# HERO
# ============================================================

st.markdown(f"""
<div class="hero">
    <div class="section-label">INTELLIGENT ENVIRONMENTAL TECHNOLOGY</div>
    <div class="hero-title">EcoSort <span>AI.</span></div>
    <div class="hero-subtitle">
        Turning artificial intelligence into intelligent environmental action.
        <br>
        Identify. Understand. Dispose responsibly.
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

for col, value, label in [
    (a, "06", "Waste Categories"),
    (b, "CNN", "Deep Learning Architecture"),
    (c, "3.0", "Environmental Intelligence")
]:
    with col:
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
# UPLOAD + CLASSIFICATION
# ============================================================

st.write("")

st.markdown(
    '<div class="section-label">01 / IMAGE INPUT</div>',
    unsafe_allow_html=True
)

st.markdown("### Upload a waste sample")

st.caption(
    "Upload a clear image of one waste item. "
    "The AI predicts one of the classes in its training dataset."
)

uploaded = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png"]
)

if uploaded is not None:

    image = Image.open(uploaded).convert("RGB")

    left, right = st.columns([1, 1], gap="large")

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

            st.session_state["eco_result"] = {
                "category": category,
                "confidence": confidence,
                "top": top
            }

        except FileNotFoundError as e:
            st.error(
                f"Required model or category file missing: {e}"
            )

        except Exception as e:
            st.error(f"Classification error: {e}")


# ============================================================
# RESULTS + ENVIRONMENTAL INTELLIGENCE
# ============================================================

if "eco_result" in st.session_state:

    result = st.session_state["eco_result"]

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
        st.warning(
            f"Predicted class: {category}. "
            "No guide is configured for this label."
        )

    st.markdown("### Classification confidence")

    st.progress(
        min(max(confidence / 100, 0.0), 1.0)
    )

    st.markdown(
        f"**{confidence:.2f}%** model output score"
    )

    st.caption(
        "This score is not a guarantee of correctness "
        "and is not necessarily a calibrated probability."
    )

    st.markdown("### Top predictions")

    for label, score in result["top"]:

        st.write(
            f"**{label.capitalize()} — {score:.2f}%**"
        )

        st.progress(
            min(max(score / 100, 0.0), 1.0)
        )

    if guide:

        # ----------------------------------------------------
        # ENVIRONMENTAL IMPACT DASHBOARD
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            '<div class="section-label">03 / ENVIRONMENTAL INTELLIGENCE</div>',
            unsafe_allow_html=True
        )

        st.markdown("## 🌍 Environmental Impact Dashboard")

        st.write(
            "Explore the potential resource value and environmental "
            "considerations of this material."
        )

        m1, m2 = st.columns(2)

        with m1:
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

        with m2:
            st.markdown(
                """
                <div class="impact-card">
                    <div class="section-label">RECOVERY POTENTIAL</div>
                    <h3>Facility-dependent</h3>
                    <p>
                        Actual recovery depends on composition,
                        cleanliness and local processing access.
                    </p>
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

        # ----------------------------------------------------
        # OPTIONAL WEIGHT-BASED SCENARIO ESTIMATE
        # ----------------------------------------------------

        st.markdown("### ⚖️ Optional quantity-based estimate")

        st.caption(
            "Enter the approximate mass of the item or batch. "
            "Leave this blank if you do not know its weight."
        )

        weight = st.number_input(
            "Waste weight (kg)",
            min_value=0.0,
            max_value=100000.0,
            value=0.0,
            step=0.1,
            format="%.2f",
            help=(
                "Use the mass of the waste being assessed, "
                "not the weight of its packaging or container."
            )
        )

        if weight > 0:

            recovery_pct = st.slider(
                "Assumed recoverable fraction for this scenario (%)",
                min_value=0,
                max_value=100,
                value=70,
                step=5,
                help=(
                    "This is a user-selected what-if assumption, "
                    "not a measured recycling rate or a guarantee of recovery."
                )
            )

            recoverable = weight * recovery_pct / 100
            remaining = weight - recoverable

            x, y = st.columns(2)

            with x:
                st.markdown(
                    f"""
                    <div class="metric">
                        <div class="metric-value">{recoverable:.2f} kg</div>
                        <div class="metric-label">
                            Illustrative potentially recoverable mass
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with y:
                st.markdown(
                    f"""
                    <div class="metric">
                        <div class="metric-value">{remaining:.2f} kg</div>
                        <div class="metric-label">
                            Mass outside assumed recovery fraction
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.progress(recovery_pct / 100)

            st.caption(
                f"Scenario arithmetic: {weight:.2f} kg × "
                f"{recovery_pct}% = {recoverable:.2f} kg. "
                "This is a planning illustration only. It does not measure "
                "actual recovery, avoided emissions, energy savings or "
                "landfill diversion."
            )

            st.markdown("**Scenario breakdown**")

            chart_data = pd.DataFrame(
                {
                    "Mass (kg)": [recoverable, remaining]
                },
                index=[
                    "Assumed recoverable",
                    "Outside assumed recovery"
                ]
            )

            st.bar_chart(chart_data)

        else:

            st.info(
                "Add a weight above to activate the illustrative "
                "mass-recovery calculator. The rest of the environmental "
                "dashboard works without it."
            )

        st.caption(
            "No CO₂-equivalent savings are calculated because those depend "
            "on exact material subtype, local processing route, transport "
            "and energy mix."
        )

        # ----------------------------------------------------
        # SCIENTIFIC DISPOSAL GUIDANCE
        # ----------------------------------------------------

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
            "sanitary waste and special-care waste. Paper, plastic, glass "
            "and metal are examples of dry waste. Batteries, medicines, "
            "certain bulbs, paint containers and other designated items "
            "require special-care handling. This AI's six visual labels "
            "are not a substitute for those legal waste streams. Follow "
            "instructions from the authorised local collector and "
            "designated facilities."
        )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        padding:35px 10px;
        font-family:Arial,sans-serif;
    ">
        <div style="
            font-size:30px;
            font-weight:800;
            color:#34D399;
        ">
            EcoSort AI
        </div>

        <p style="color:#8BA999;font-size:13px;">
            Intelligent Waste Classification<br>
            Sustainable Resource Management<br>
            Artificial Intelligence
        </p>

        <div style="
            width:60px;
            height:2px;
            background:#34D399;
            margin:22px auto;
        "></div>

        <p style="
            color:#8BA999;
            font-size:12px;
            letter-spacing:2px;
        ">
            DESIGNED &amp; DEVELOPED BY
        </p>

        <div style="
            font-size:24px;
            font-weight:700;
            color:#ECFDF5;
            margin:8px 0;
        ">
            Aryan Mohanty
        </div>

        <p style="color:#557362;font-size:11px;">
            A student-led environmental technology project.
            <br>
            AI-assisted identification. Responsible human decision-making.
        </p>

        <p style="
            color:#34D399;
            font-size:11px;
            letter-spacing:1.5px;
            margin-top:20px;
        ">
            THINK GREEN. ACT INTELLIGENTLY.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
