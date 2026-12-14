
import streamlit as st
import tensorflow as tf
import numpy as np
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, datetime
from PIL import Image
import html
import os
from openai import OpenAI

# ============================================================
# ECOSORT AI 6.0 - PREMIUM ENVIRONMENTAL INTELLIGENCE
# Interactive Neon Analytics Edition
# ============================================================

st.set_page_config(
    page_title="EcoSort AI | Environmental Intelligence",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

MODEL_PATH = "ecosort_final.keras"
CATEGORY_PATH = "ecosort_categories.json"
IMAGE_SIZE = (160, 160)

CATEGORIES = [
    "Cardboard", "Glass", "Metal",
    "Paper", "Plastic", "Trash"
]

CHART_COLORS = {
    "Cardboard": "#34D399",
    "Glass": "#60A5FA",
    "Metal": "#A78BFA",
    "Paper": "#FBBF24",
    "Plastic": "#F472B6",
    "Trash": "#94A3B8"
}

CHART_BG = "#101B16"
CHART_TEXT = "#C8DED0"
CHART_GRID = "rgba(143,169,154,0.13)"

# ============================================================
# SESSION STATE
# ============================================================

if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

if "eco_result" not in st.session_state:
    st.session_state.eco_result = None

if "navigation" not in st.session_state:
    st.session_state.navigation = "Overview"
    
if "ecobot_messages" not in st.session_state:
    st.session_state.ecobot_messages = []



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
# PREMIUM DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #080F0D;
    --panel: #101B16;
    --panel2: #13231B;
    --border: #233B2D;
    --green: #34D399;
    --green2: #10B981;
    --text: #E8F5EC;
    --muted: #8FA99A;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 75% 0%, rgba(16,185,129,.09), transparent 36%),
        var(--bg);
    color: var(--text);
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text);
}

p, li {
    color: #B7CDBE;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #0D1712;
    border-right: 1px solid #20372A;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

.sidebar-brand {
    padding: 15px 12px 25px 12px;
    border-bottom: 1px solid #233B2D;
    margin-bottom: 22px;
}

.sidebar-logo {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 800;
    color: #ECFDF5;
    letter-spacing: -1px;
}

.sidebar-logo span {
    color: #34D399;
}

.sidebar-sub {
    font-size: 10px;
    color: #779486;
    letter-spacing: 2px;
    margin-top: 5px;
}

.nav-heading {
    font-size: 10px;
    letter-spacing: 2px;
    font-weight: 800;
    color: #668273;
    margin: 15px 10px 8px 10px;
}

/* Streamlit radio navigation */

section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 7px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 12px;
    transition: .2s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #172A20;
    border-color: #294A36;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: #AFC7B8;
    font-size: 13px;
    font-weight: 600;
}

/* HEADER */

.page-eyebrow {
    color: #34D399;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.page-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(30px, 4vw, 43px);
    font-weight: 800;
    color: #ECFDF5;
    letter-spacing: -1.5px;
    margin-bottom: 5px;
}

.page-subtitle {
    color: #8FA99A;
    font-size: 14px;
    margin-bottom: 25px;
}

/* CARDS */

.panel {
    background: linear-gradient(145deg, #12221A, #0F1B15);
    border: 1px solid #233E2E;
    border-radius: 17px;
    padding: 21px;
    margin-bottom: 15px;
}

.panel-label {
    color: #7E9F8B;
    font-size: 10px;
    letter-spacing: 1.8px;
    font-weight: 800;
    text-transform: uppercase;
}

.metric-card {
    background: linear-gradient(145deg, #14271D, #101B16);
    border: 1px solid #284532;
    border-radius: 15px;
    padding: 19px;
    min-height: 112px;
    margin-bottom: 12px;
}

.metric-number {
    font-family: 'Space Grotesk', sans-serif;
    color: #6EE7B7;
    font-size: 29px;
    font-weight: 800;
    line-height: 1.2;
    margin-top: 10px;
    overflow-wrap: anywhere;
}

.metric-caption {
    color: #8FA99A;
    font-size: 11px;
    margin-top: 6px;
}

.hero-panel {
    background:
        radial-gradient(circle at 90% 10%, rgba(52,211,153,.13), transparent 35%),
        linear-gradient(125deg, #142C20, #0F1B15 75%);
    border: 1px solid #2A593B;
    border-radius: 21px;
    padding: 32px;
    margin-bottom: 23px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(37px, 5vw, 59px);
    font-weight: 800;
    letter-spacing: -2.5px;
    line-height: 1.05;
    color: #ECFDF5;
}

.hero-title span {
    color: #34D399;
}

.hero-description {
    color: #A8C3B2;
    font-size: 14px;
    line-height: 1.8;
    max-width: 650px;
    margin-top: 13px;
}

.quote-panel {
    border-left: 3px solid #34D399;
    background: rgba(16,185,129,.07);
    padding: 14px 17px;
    border-radius: 5px 11px 11px 5px;
    color: #D1FAE5;
    font-style: italic;
    margin-top: 22px;
    font-size: 13px;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(110deg, #047857, #10B981);
    color: #F0FDF4;
    border: 1px solid #239B70;
    border-radius: 10px;
    min-height: 43px;
    font-weight: 700;
    transition: .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #34D399;
    color: #07130D;
    border-color: #34D399;
}

/* INPUTS */

div[data-testid="stFileUploader"] {
    background: #101D17;
    border: 1px dashed #34754D;
    border-radius: 14px;
    padding: 15px;
}

div[data-testid="stFileUploader"] label,
.stTextInput label,
.stNumberInput label,
.stSlider label {
    color: #B9D1C1 !important;
}

.stProgress > div > div {
    background-color: #34D399;
}

/* DATAFRAME */

div[data-testid="stDataFrame"] {
    border: 1px solid #294333;
    border-radius: 12px;
    overflow: hidden;
}

/* SECTION LABELS */

.section-label {
    color: #34D399;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 9px;
}

.stAlert {
    border-radius: 12px;
}

hr {
    border-color: #233B2D;
}

/* FOOTER */

.app-footer {
    text-align: center;
    padding: 35px 10px 10px 10px;
    border-top: 1px solid #20372A;
    margin-top: 40px;
}

.footer-brand {
    font-family: 'Space Grotesk';
    font-size: 26px;
    font-weight: 800;
    color: #34D399;
}

.footer-muted {
    color: #718C7C;
    font-size: 11px;
    line-height: 1.9;
}

@media(max-width: 700px) {
    .hero-panel {
        padding: 23px;
    }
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
# REUSABLE UI FUNCTIONS
# ============================================================

def metric_card(value, label, icon=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="panel-label">{icon} {label}</div>
            <div class="metric-number">{html.escape(str(value))}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def page_header(eyebrow, title, subtitle):
    st.markdown(
        f"""
        <div class="page-eyebrow">{eyebrow}</div>
        <div class="page-title">{title}</div>
        <div class="page-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True
    )


def section_label(label):
    st.markdown(
        f'<div class="section-label">{label}</div>',
        unsafe_allow_html=True
    )


def render_footer():
    st.markdown("""
    <div class="app-footer">
        <div class="footer-brand">EcoSort AI</div>
        <div class="footer-muted">
            Intelligent Waste Classification<br>
            Sustainable Resource Management<br>
            Artificial Intelligence
        </div>
        <br>
        <div class="footer-muted" style="letter-spacing:2px;">
            DESIGNED &amp; DEVELOPED BY
        </div>
        <div style="
            color:#ECFDF5;
            font-size:21px;
            font-weight:700;
            margin:8px 0;
        ">
            Aryan Mohanty
        </div>
        <div class="footer-muted">
            A student-led environmental technology project.<br>
            AI-assisted identification. Responsible human decision-making.
        </div>
        <br>
        <div style="
            color:#34D399;
            font-size:10px;
            letter-spacing:2px;
        ">
            THINK GREEN. ACT INTELLIGENTLY.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
def get_openai_settings():
    api_key = ""
    model_name = "gpt-6.3-astra"

    try:
        api_key = st.secrets.get("OPENAI_API_KEY", "")
        model_name = st.secrets.get(
            "OPENAI_MODEL",
            "gpt-6.3-astra"
        )
    except Exception:
        pass

    if not api_key:
        api_key = os.environ.get("OPENAI_API_KEY", "")

    model_name = os.environ.get("OPENAI_MODEL", model_name)

    return api_key, model_name


def generate_ecobot_reply(user_message):
    api_key, model_name = get_openai_settings()

    if not api_key:
        return (
            "My AI connection hasn't been configured yet! 🤖 "
            "Please ask the app administrator to configure "
            "my secure AI connection."
        )

    client = OpenAI(api_key=api_key)

    system_instructions = """
    You are EcoBot, the friendly AI environmental companion
    of EcoSort AI, a student-led waste management project.

    PERSONALITY:
    Cute, friendly, intelligent, encouraging and concise.
    Use accessible language and occasional emojis.

    EXPERTISE:
    Waste segregation, recycling, environmental science,
    sustainability and EcoSort AI app guidance.

    RULES:
    - Never claim that an AI classification is guaranteed.
    - Local recycling rules may differ.
    - Never invent environmental statistics or savings.
    - The six visual categories are not the same as legal
      waste disposal streams.
    - Recommend authorised collectors for hazardous waste.
    - Never claim to physically inspect or recycle waste.
    - Politely redirect unrelated questions.
    """

    recent_messages = st.session_state.ecobot_messages[-10:]

    conversation = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in recent_messages
    ]

    conversation.append({
        "role": "user",
        "content": user_message
    })

    response = client.responses.create(
        model=model_name,
        instructions=system_instructions,
        input=conversation,
        max_output_tokens=450
    )

    return response.output_text.strip()



# ============================================================
# PLOTLY CHART LAYOUT
# ============================================================

def apply_chart_layout(fig, height=390):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="DM Sans",
            color=CHART_TEXT,
            size=12
        ),
        margin=dict(l=20, r=20, t=65, b=35),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=CHART_TEXT),
            orientation="h",
            yanchor="bottom",
            y=-0.22,
            xanchor="center",
            x=0.5
        ),
        hoverlabel=dict(
            bgcolor="#13231B",
            bordercolor="#34D399",
            font=dict(color="#ECFDF5", family="DM Sans")
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        color="#8FA99A",
        linecolor="#294333"
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        zeroline=False,
        color="#8FA99A",
        linecolor="#294333"
    )

    return fig


# ============================================================
# INTERACTIVE NEON DONUT CHART
# ============================================================

def render_donut(data):

    chart_data = (
        data[data > 0]
        .rename_axis("Category")
        .reset_index(name="Scans")
    )

    total = int(data.sum())

    if chart_data.empty:
        st.info("No category data available yet.")
        return

    fig = go.Figure(
        data=[
            go.Pie(
                labels=chart_data["Category"],
                values=chart_data["Scans"],
                hole=0.66,
                sort=False,
                direction="clockwise",
                marker=dict(
                    colors=[
                        CHART_COLORS.get(category, "#34D399")
                        for category in chart_data["Category"]
                    ],
                    line=dict(
                        color="#101B16",
                        width=4
                    )
                ),
                textinfo="percent",
                textposition="inside",
                textfont=dict(
                    color="#FFFFFF",
                    size=13,
                    family="DM Sans"
                ),
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Scans: %{value}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                )
            )
        ]
    )

    fig.update_layout(
        title=dict(
            text="WASTE CATEGORY DISTRIBUTION",
            x=0.02,
            font=dict(
                size=13,
                color="#6EE7B7",
                family="Space Grotesk"
            )
        ),
        annotations=[
            dict(
                text=(
                    f"<b>{total}</b>"
                    "<br><span style='font-size:10px;"
                    "color:#8FA99A'>TOTAL SCANS</span>"
                ),
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(
                    size=25,
                    color="#ECFDF5",
                    family="Space Grotesk"
                )
            )
        ],
        showlegend=True,
        height=390,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color=CHART_TEXT,
            family="DM Sans"
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color=CHART_TEXT)
        ),
        margin=dict(l=10, r=10, t=65, b=55),
        hoverlabel=dict(
            bgcolor="#13231B",
            bordercolor="#34D399",
            font=dict(color="#ECFDF5")
        )
    )

    st.markdown('<div class="panel">', unsafe_allow_html=True)

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        config={
            "displayModeBar": False,
            "responsive": True
        },
        key="neon_donut_chart"
    )

    st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# INTERACTIVE NEON DOT GRAPH
# ============================================================

def render_scan_dot_plot(data):

    if data.empty:
        st.info("No scan data available for the dot graph.")
        return

    plot_df = data.copy().reset_index(drop=True)

    plot_df["Scan Number"] = np.arange(1, len(plot_df) + 1)

    plot_df["Category"] = (
        plot_df["Category"].astype(str)
    )

    plot_df["Confidence (%)"] = pd.to_numeric(
        plot_df["Confidence (%)"],
        errors="coerce"
    ).fillna(0)

    plot_df["Weight (kg)"] = pd.to_numeric(
        plot_df["Weight (kg)"],
        errors="coerce"
    ).fillna(0)

    fig = px.scatter(
        plot_df,
        x="Scan Number",
        y="Confidence (%)",
        color="Category",
        hover_data={
            "Scan Number": True,
            "Category": True,
            "Confidence (%)": ":.2f",
            "Weight (kg)": ":.2f",
            "Date": True,
            "Time": True
        },
        color_discrete_map=CHART_COLORS,
        category_orders={"Category": CATEGORIES}
    )

    fig.update_traces(
        marker=dict(
            size=14,
            opacity=0.95,
            line=dict(
                color="#E8FFF2",
                width=1.2
            )
        ),
        hovertemplate=(
            "<b>Scan #%{x}</b><br>"
            "Category: %{legendgroup}<br>"
            "Model score: %{y:.2f}%"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        title=dict(
            text="SCAN CONFIDENCE DOT MAP",
            x=0.02,
            font=dict(
                size=13,
                color="#6EE7B7",
                family="Space Grotesk"
            )
        ),
        xaxis_title="Scan sequence",
        yaxis_title="Model output score (%)",
        hovermode="closest"
    )

    fig.update_yaxes(
        range=[0, 100],
        dtick=20
    )

    apply_chart_layout(fig, height=430)

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        config={
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": False,
            "responsive": True
        },
        key="scan_dot_graph"
    )

    st.caption(
        "Each point represents one recorded scan. "
        "Colour identifies the predicted category. "
        "Hover over a point for its scan details."
    )


# ============================================================
# INTERACTIVE NEON LINE GRAPH
# ============================================================

def render_scan_line_chart(data):

    if data.empty:
        st.info("No scan activity available for the line graph.")
        return

    timeline = (
        data.groupby("Date")
        .size()
        .reset_index(name="Scans")
    )

    timeline["Date"] = pd.to_datetime(
        timeline["Date"],
        errors="coerce"
    )

    timeline = (
        timeline.dropna(subset=["Date"])
        .sort_values("Date")
    )

    if timeline.empty:
        st.info("No valid dates available for the timeline.")
        return

    fig = go.Figure()

    # Subtle wider line underneath for a neon-like glow effect.
    fig.add_trace(
        go.Scatter(
            x=timeline["Date"],
            y=timeline["Scans"],
            mode="lines",
            line=dict(
                color="rgba(52,211,153,0.18)",
                width=12
            ),
            hoverinfo="skip",
            showlegend=False
        )
    )

    # Main interactive line.
    fig.add_trace(
        go.Scatter(
            x=timeline["Date"],
            y=timeline["Scans"],
            mode="lines+markers",
            name="Daily scans",
            line=dict(
                color="#34D399",
                width=3,
                shape="spline"
            ),
            marker=dict(
                color="#6EE7B7",
                size=10,
                line=dict(
                    color="#ECFDF5",
                    width=1.5
                )
            ),
            fill="tozeroy",
            fillcolor="rgba(52,211,153,0.07)",
            hovertemplate=(
                "<b>%{x|%d %b %Y}</b><br>"
                "Total scans: %{y}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        title=dict(
            text="DAILY SCAN ACTIVITY",
            x=0.02,
            font=dict(
                size=13,
                color="#6EE7B7",
                family="Space Grotesk"
            )
        ),
        xaxis_title="Date",
        yaxis_title="Number of scans",
        hovermode="x unified",
        showlegend=False
    )

    apply_chart_layout(fig, height=410)

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        config={
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": False,
            "responsive": True
        },
        key="scan_activity_line"
    )

    st.caption(
        "The line represents the number of recorded scans per day. "
        "Only dates with recorded scans appear."
    )


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">EcoSort <span>AI.</span></div>
        <div class="sidebar-sub">ENVIRONMENTAL INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="nav-heading">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    navigation = st.radio(
        "Navigation",
        [
            "Overview",
            "AI Scanner",
            "Environmental Intelligence",
            "Waste Audit"
        ],
        format_func=lambda x: {
            "Overview": "▦   Overview",
            "AI Scanner": "⌕   AI Scanner",
            "Environmental Intelligence": "◈   Environmental Intelligence",
            "Waste Audit": "▤   Waste Audit"
        }[x],
        label_visibility="collapsed",
        key="navigation"
    )

    st.markdown("---")

    st.markdown(
        '<div class="nav-heading">SYSTEM STATUS</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="
            background:#13251B;
            border:1px solid #294633;
            border-radius:10px;
            padding:13px;
            font-size:12px;
            color:#B7CDBE;
        ">
            <span style="color:#34D399;">●</span>
            Application interface active
            <br><br>
            <span style="color:#34D399;">●</span>
            AI model loaded on demand
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.caption("EcoSort AI 6.0")
    st.caption("Designed & Developed by Aryan Mohanty")
    
    st.markdown("---")

    with st.expander("🤖 MEET ECOBOT", expanded=False):

        st.markdown("""
        <div style="
            text-align:center;
            padding:15px;
            background:linear-gradient(135deg,#10251b,#173b2b);
            border-radius:15px;
            margin-bottom:15px;
        ">
            <div style="font-size:48px;">🤖</div>
            <h3 style="color:#34D399;margin:5px;">EcoBot</h3>
            <p style="color:#b5c9bd;font-size:12px;">
                Your Smart Environmental Companion
            </p>
            <span style="color:#34D399;">● ONLINE</span>
        </div>
        """, unsafe_allow_html=True)

        for message in st.session_state.ecobot_messages[-8:]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        with st.form("ecobot_chat_form", clear_on_submit=True):

            user_prompt = st.text_input(
                "Ask EcoBot anything...",
                max_chars=800,
                placeholder="How do I recycle plastic?"
            )

            send_message = st.form_submit_button(
                "SEND MESSAGE  ➤",
                use_container_width=True
            )

        if send_message:
            if not user_prompt.strip():
                st.warning("Please enter a message first.")

            else:
                st.session_state.ecobot_messages.append({
                    "role": "user",
                    "content": user_prompt.strip()
                })

                
                with st.spinner("EcoBot is thinking... 🤖"):
                    try:
                        reply = generate_ecobot_reply(
                            user_prompt.strip()
                        )
                    except Exception as e:
                        st.error(
                            f"EcoBot diagnostic: {type(e).__name__}: {str(e)[:300]}"
                        )

                        reply = (
                            "Oops! I couldn't connect to my AI "
                            "service just now. Please try again. 💚"
                        )

                    st.session_state.ecobot_messages.append({
                        "role": "assistant",
                        "content": reply
                    })

                    
except Exception as e:
    st.error(
        f"EcoBot diagnostic: {type(e).__name__}: {str(e)[:300]}"
    )

    reply = (
        "Oops! I couldn't connect to my AI "
        "service just now. Please try again. 💚"
    )


                    st.session_state.ecobot_messages.append({
                        "role": "assistant",
                        "content": reply
                    })

                st.rerun()

        if st.button(
            "CLEAR CONVERSATION",
            use_container_width=True,
            key="clear_ecobot_chat"
        ):
            st.session_state.ecobot_messages = []
            st.rerun()



# ============================================================
# SHARED DATA
# ============================================================

history = st.session_state.scan_history
df = pd.DataFrame(history) if history else pd.DataFrame()

total_scans = len(history)

total_weight = (
    float(df["Weight (kg)"].sum())
    if total_scans else 0.0
)

average_confidence = (
    float(df["Confidence (%)"].mean())
    if total_scans else 0.0
)

most_common = (
    df["Category"].value_counts().index[0]
    if total_scans else "—"
)


# ============================================================
# PAGE 1 - OVERVIEW
# ============================================================

if navigation == "Overview":

    page_header(
        "ENVIRONMENTAL TECHNOLOGY / OVERVIEW",
        "Environmental Intelligence.",
        "A central workspace for intelligent waste identification and resource awareness."
    )

    st.markdown(f"""
    <div class="hero-panel">
        <div class="page-eyebrow">INTELLIGENT WASTE MANAGEMENT</div>
        <div class="hero-title">Think smarter.<br>Waste less<span>.</span></div>
        <div class="hero-description">
            EcoSort AI combines deep learning with environmental knowledge
            to help identify waste materials, understand their recovery
            potential and monitor waste audit activity.
        </div>
        <div class="quote-panel">
            "{DAILY_QUOTE}"
        </div>
    </div>
    """, unsafe_allow_html=True)

    section_label("LIVE AUDIT OVERVIEW")

    a, b, c, d = st.columns(4)

    with a:
        metric_card(total_scans, "TOTAL SCANS", "◉")

    with b:
        metric_card(f"{total_weight:.2f} kg", "RECORDED WEIGHT", "⚖")

    with c:
        metric_card(most_common, "MOST DETECTED", "◈")

    with d:
        metric_card(
            f"{average_confidence:.1f}%" if total_scans else "—",
            "AVERAGE MODEL SCORE",
            "◎"
        )

    st.write("")

    left, right = st.columns([1.2, 1], gap="large")

    with left:

        if total_scans:

            category_data = (
                df["Category"]
                .value_counts()
                .reindex(CATEGORIES, fill_value=0)
            )

            render_donut(category_data)

        else:

            st.markdown("""
            <div class="panel">
                <div class="panel-label">CATEGORY DISTRIBUTION</div>
                <h3>No scan data yet</h3>
                <p>Your category analytics will appear here
                after your first classification.</p>
            </div>
            """, unsafe_allow_html=True)

    with right:

        st.markdown("""
        <div class="panel">
            <div class="panel-label">SYSTEM CAPABILITIES</div>
            <h3>Built for intelligent waste management</h3>
            <p>♻️ Six visual waste categories</p>
            <p>🧠 CNN-based image classification</p>
            <p>🌍 Material-specific environmental insights</p>
            <p>📊 Waste audit and activity analytics</p>
            <p>📁 Downloadable CSV audit reports</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="panel">
            <div class="panel-label">PROJECT IDENTITY</div>
            <h3>EcoSort AI 6.0</h3>
            <p>Intelligent identification. Responsible decisions.
            Better resource management.</p>
            <div style="color:#34D399;font-size:11px;
            letter-spacing:1.5px;font-weight:700;">
                THINK GREEN. ACT INTELLIGENTLY.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Recent scan activity")

    if total_scans:

        recent = df.tail(5).iloc[::-1]

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

    
    else:
        st.info(
            "Your recent scans will appear here. "
            "Open AI Scanner to classify your first sample."
        )

    def open_ai_scanner():
        st.session_state.navigation = "AI Scanner"

    st.button(
        "OPEN AI SCANNER  →",
        use_container_width=True,
        on_click=open_ai_scanner
    )


# ============================================================
# PAGE 2 - AI SCANNER
# ============================================================

elif navigation == "AI Scanner":

    page_header(
        "INTELLIGENT CLASSIFICATION / IMAGE INPUT",
        "AI Waste Scanner.",

        "Upload an image and let the EcoSort classification model analyse it."
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-label">HOW IT WORKS</div>
        <h3>From image to identification</h3>
        <p>Upload a clear image of one waste item.
        The trained neural network will generate a classification
        and display its top predictions.</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload waste image",
        type=["jpg", "jpeg", "png"],
        key="scanner_upload"
    )

    weight = st.number_input(
        "Optional waste weight (kg)",
        min_value=0.0,
        max_value=100000.0,
        value=0.0,
        step=0.1,
        format="%.2f",
        help="Enter the approximate mass of the item or batch.",
        key="scanner_weight"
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

            st.markdown("""
            <div class="panel">
                <div class="panel-label">IMAGE INFORMATION</div>
                <h3>Sample received</h3>
                <p>Image is ready for the classification pipeline.</p>
            </div>
            """, unsafe_allow_html=True)

            metric_card(
                f"{image.width} × {image.height}",
                "IMAGE DIMENSIONS",
                "▧"
            )

            metric_card(
                f"{weight:.2f} kg",
                "ENTERED WEIGHT",
                "⚖"
            )

        if st.button(
            "♻️  ANALYSE WASTE IMAGE",
            use_container_width=True,
            key="analyse_button"
        ):

            try:

                with st.spinner("EcoSort AI is analysing your sample..."):

                    model = load_model()
                    categories = load_categories()

                    category, confidence, top = classify_image(
                        image,
                        model,
                        categories
                    )

                    timestamp = datetime.now()

                    scan_record = {
                        "Scan ID": len(st.session_state.scan_history) + 1,
                        "Date": timestamp.strftime("%Y-%m-%d"),
                        "Time": timestamp.strftime("%H:%M:%S"),
                        "Category": category.capitalize(),
                        "Confidence (%)": round(confidence, 2),
                        "Weight (kg)": round(float(weight), 2)
                    }

                    st.session_state.scan_history.append(scan_record)

                    st.session_state.eco_result = {
                        "category": category,
                        "confidence": confidence,
                        "top": top,
                        "weight": float(weight),
                        "timestamp": timestamp
                    }

                st.success("Image classification completed.")

            except FileNotFoundError as e:
                st.error(f"Required model or category file missing: {e}")

            except Exception as e:
                st.error(f"Classification error: {e}")

    # Display latest classification

    if st.session_state.eco_result is not None:

        result = st.session_state.eco_result
        category = result["category"]
        confidence = result["confidence"]
        guide = GUIDES.get(category)

        st.divider()

        section_label("CLASSIFICATION OUTPUT")

        if guide:

            st.markdown(f"""
            <div class="hero-panel">
                <div class="page-eyebrow">PRIMARY PREDICTION</div>
                <div style="font-size:46px;">{guide['icon']}</div>
                <div class="page-title">{guide['title']}</div>
                <div class="page-subtitle">{guide['subtitle']}</div>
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

        metric_card(
            f"{confidence:.2f}%",
            "MODEL OUTPUT SCORE",
            "◎"
        )

        st.progress(
            min(max(confidence / 100, 0.0), 1.0)
        )

        st.caption(
            "This score is not a guarantee of correctness "
            "and may not be a calibrated probability."
        )

        st.markdown("### Top predictions")

        for label, score in result["top"]:

            st.write(f"**{label.capitalize()} — {score:.2f}%**")

            st.progress(
                min(max(score / 100, 0.0), 1.0)
            )

        st.info(
            "For material-specific science, disposal instructions "
            "and environmental insights, open Environmental Intelligence."
        )


# ============================================================
# PAGE 3 - ENVIRONMENTAL INTELLIGENCE
# ============================================================

elif navigation == "Environmental Intelligence":

    page_header(
        "MATERIAL SCIENCE / RESOURCE RECOVERY",
        "Environmental Intelligence.",
        "Understand the science, recovery potential and responsible handling of identified materials."
    )

    if st.session_state.eco_result is None:

        st.info(
            "No classification result is available yet. "
            "Visit AI Scanner and analyse an image first."
        )

    else:

        result = st.session_state.eco_result
        category = result["category"]
        guide = GUIDES.get(category)

        if guide:

            st.markdown(f"""
            <div class="hero-panel">
                <div class="page-eyebrow">CURRENTLY SELECTED MATERIAL</div>
                <div style="font-size:42px;">{guide['icon']}</div>
                <div class="page-title">{guide['title']}</div>
                <div class="page-subtitle">{guide['subtitle']}</div>
            </div>
            """, unsafe_allow_html=True)

            left, right = st.columns(2)

            with left:

                st.markdown(f"""
                <div class="panel">
                    <div class="panel-label">MATERIAL STREAM</div>
                    <h3>{guide['stream']}</h3>
                    <p>{guide['recyclability']}</p>
                </div>
                """, unsafe_allow_html=True)

            with right:

                st.markdown("""
                <div class="panel">
                    <div class="panel-label">RECOVERY POTENTIAL</div>
                    <h3>Facility-dependent</h3>
                    <p>Actual recovery depends on composition,
                    cleanliness and local processing access.</p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("### Resource recovery insight")
            st.info(guide["potential"])

            st.markdown("### Environmental significance")
            st.success(guide["benefit"])

            st.markdown("### Improper disposal considerations")
            st.warning(guide["risk"])

            st.divider()

            st.markdown("## Quantity-based estimate")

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

                a, b = st.columns(2)

                with a:
                    metric_card(
                        f"{recoverable:.2f} kg",
                        "ILLUSTRATIVE POTENTIALLY RECOVERABLE MASS"
                    )

                with b:
                    metric_card(
                        f"{remaining:.2f} kg",
                        "OUTSIDE ASSUMED RECOVERY FRACTION"
                    )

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
                "No CO₂-equivalent savings are calculated because those "
                "depend on material subtype, local processing route, "
                "transport and energy mix."
            )

            st.divider()

            st.markdown("## Material science")

            st.markdown(
                f"""
                <div class="panel">
                    {html.escape(guide['science'])}
                </div>
                """,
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
# PAGE 4 - WASTE AUDIT
# ============================================================

elif navigation == "Waste Audit":

    page_header(
        "DATA ANALYTICS / WASTE MONITORING",
        "Waste Audit.",
        "Explore recorded waste samples, classification trends and recorded material quantities."
    )

    if total_scans == 0:

        st.info(
            "No scan records available. Analyse your first waste image "
            "to begin building your waste audit."
        )

    else:

        section_label("AUDIT PERFORMANCE")

        a, b, c, d = st.columns(4)

        with a:
            metric_card(total_scans, "TOTAL SCANS", "◉")

        with b:
            metric_card(f"{total_weight:.2f} kg", "TOTAL WEIGHT", "⚖")

        with c:
            metric_card(most_common, "MOST DETECTED", "◈")

        with d:
            metric_card(
                f"{average_confidence:.2f}%",
                "AVERAGE MODEL SCORE",
                "◎"
            )

        st.divider()

        # ----------------------------------------
        # GRAPH 1: INTERACTIVE NEON DONUT
        # ----------------------------------------

        category_data = (
            df["Category"]
            .value_counts()
            .reindex(CATEGORIES, fill_value=0)
        )

        st.markdown("## 01 / Category distribution")

        render_donut(category_data)

        st.divider()

        # ----------------------------------------
        # GRAPH 2: INTERACTIVE NEON DOT GRAPH
        # ----------------------------------------

        st.markdown("## 02 / Scan confidence dot graph")

        st.markdown("""
        <div class="panel">
            <div class="panel-label">SCAN-LEVEL ANALYTICS</div>
            <h3>Every scan. One data point.</h3>
            <p>Compare model output scores across your recorded
            classification activity. Different colours represent
            different predicted categories.</p>
        </div>
        """, unsafe_allow_html=True)

        render_scan_dot_plot(df)

        st.divider()

        # ----------------------------------------
        # GRAPH 3: INTERACTIVE NEON LINE GRAPH
        # ----------------------------------------

        st.markdown("## 03 / Scan activity timeline")

        st.markdown("""
        <div class="panel">
            <div class="panel-label">TEMPORAL ANALYTICS</div>
            <h3>Track your scanning activity.</h3>
            <p>Observe how your recorded scan volume changes
            across different dates.</p>
        </div>
        """, unsafe_allow_html=True)

        render_scan_line_chart(df)

        st.divider()

        # ----------------------------------------
        # CATEGORY COUNT CHART
        # ----------------------------------------

        st.markdown("### Category counts")

        count_fig = px.bar(
            category_data.reset_index(),
            x="Category",
            y="count",
            color="Category",
            color_discrete_map=CHART_COLORS,
            text="count"
        )

        count_fig.update_traces(
            marker_line_width=0,
            textposition="outside",
            textfont=dict(color="#ECFDF5")
        )

        count_fig.update_layout(
            title="SCAN COUNT BY CATEGORY",
            xaxis_title="Waste category",
            yaxis_title="Number of scans",
            showlegend=False
        )

        apply_chart_layout(count_fig, height=350)

        st.plotly_chart(
            count_fig,
            use_container_width=True,
            theme=None,
            config={"displayModeBar": False, "responsive": True},
            key="category_count_chart"
        )

        st.divider()

        # ----------------------------------------
        # RECORDED WEIGHT BY CATEGORY
        # ----------------------------------------

        st.markdown("### Recorded weight by category")

        weight_data = (
            df.groupby("Category")["Weight (kg)"]
            .sum()
            .reindex(CATEGORIES, fill_value=0)
            .reset_index()
        )

        weight_fig = px.bar(
            weight_data,
            x="Category",
            y="Weight (kg)",
            color="Category",
            color_discrete_map=CHART_COLORS,
            text="Weight (kg)"
        )

        weight_fig.update_traces(
            marker_line_width=0,
            texttemplate="%{y:.2f} kg",
            textposition="outside",
            textfont=dict(color="#ECFDF5")
        )

        weight_fig.update_layout(
            title="RECORDED MATERIAL WEIGHT",
            xaxis_title="Waste category",
            yaxis_title="Recorded weight (kg)",
            showlegend=False
        )

        apply_chart_layout(weight_fig, height=350)

        st.plotly_chart(
            weight_fig,
            use_container_width=True,
            theme=None,
            config={"displayModeBar": False, "responsive": True},
            key="weight_category_chart"
        )

        st.caption(
            "Only weights entered by the user are included. "
            "Zero-weight scans are still included in item counts."
        )

        st.divider()

        # ----------------------------------------
        # COMPLETE SCAN HISTORY
        # ----------------------------------------

        st.markdown("### Complete scan history")

        st.dataframe(
            df.iloc[::-1],
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------
        # CSV EXPORT
        # ----------------------------------------

        st.markdown("### Export audit report")

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇️ DOWNLOAD WASTE AUDIT (CSV)",
            data=csv_data,
            file_name="EcoSort_AI_Waste_Audit.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.divider()

        # ----------------------------------------
        # HISTORY MANAGEMENT
        # ----------------------------------------

        st.markdown("### History management")

        confirm_clear = st.checkbox(
            "I understand that clearing history will remove all current session records.",
            key="confirm_clear_history"
        )

        if st.button(
            "CLEAR SCAN HISTORY",
            use_container_width=True,
            disabled=not confirm_clear
        ):

            st.session_state.scan_history = []
            st.session_state.eco_result = None

            st.rerun()

    st.caption(
        "Scan history is session-based. Download your CSV report "
        "to preserve records outside the current app session."
    )


# ============================================================
# FOOTER
# ============================================================

render_footer()
