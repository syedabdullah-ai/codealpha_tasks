import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="Iris Flower Classifier",
    page_icon="🌸",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
FEATURE_COLUMNS = [
    "SepalLengthCm",
    "SepalWidthCm",
    "PetalLengthCm",
    "PetalWidthCm",
]

# ---------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------

st.markdown("""
<style>

    .main {
        background: linear-gradient(135deg, #f7fbf9 0%, #eef5f8 100%);
    }

    .title {
        text-align: center;
        font-size: 45px;
        font-weight: 800;
        color: #2c3e50;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        font-size: 18px;
        color: #64748b;
        margin-bottom: 35px;
    }

    .prediction-box {
        padding: 25px;
        border-radius: 20px;
        background: white;
        box-shadow: 0 8px 25px rgba(0,0,0,0.08);
        text-align: center;
        margin-top: 25px;
    }

    .section-note {
        color: #64748b;
        margin-top: -10px;
        margin-bottom: 18px;
    }

    .flower-name {
        font-size: 32px;
        font-weight: 800;
        margin-top: 10px;
    }

    .info-card {
    padding: 20px;
    border-radius: 15px;
    background: white;
    color: #111827 !important;
    box-shadow: 0 5px 20px rgba(0,0,0,0.12);
    text-align: center;
    }

    .info-card h3 {
    color: #111827 !important;
    font-size: 30px;
    margin: 0;
    }

    .info-card p {
    color: #4b5563 !important;
    font-size: 16px;
    margin-top: 8px;
    }

    .stButton > button {
        width: 100%;
        border-radius: 12px;
        padding: 12px;
        font-size: 18px;
        font-weight: 700;
    }

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------
# LOAD MODEL
# ---------------------------------------------------

@st.cache_resource
def load_models():

    model = joblib.load(BASE_DIR / "best_model.pkl")
    scaler = joblib.load(BASE_DIR / "scaler.pkl")
    encoder = joblib.load(BASE_DIR / "label_encoder.pkl")

    return model, scaler, encoder


@st.cache_data
def load_dataset():
    return pd.read_csv(BASE_DIR / "Iris.csv")


model, scaler, encoder = load_models()
dataset = load_dataset()


# ---------------------------------------------------
# HEADER
# ---------------------------------------------------

st.markdown(
    '<div class="title">🌸 Iris Flower Classification</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Machine Learning based Iris Flower Species Prediction'
    '</div>',
    unsafe_allow_html=True
)


# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

with st.sidebar:

    st.header("🌸 About")

    st.write(
        """
        This application uses a **Logistic Regression**
        machine learning model to classify Iris flowers.

        Enter the flower measurements and click
        **Predict Flower**.
        """
    )

    st.divider()

    st.subheader("🤖 Model")

    st.info("Logistic Regression")

    st.subheader("🌺 Classes")

    st.write("• Iris-setosa")
    st.write("• Iris-versicolor")
    st.write("• Iris-virginica")


# ---------------------------------------------------
# INPUT SECTION
# ---------------------------------------------------

st.subheader("🌱 Enter Flower Measurements")

st.markdown(
    "Provide the measurements of the flower in centimeters."
    " Use a known sample or adjust each value below.",
    unsafe_allow_html=True
)

sample_options = {
    "Custom measurements": None,
    "Iris-setosa example": [5.1, 3.5, 1.4, 0.2],
    "Iris-versicolor example": [6.0, 2.9, 4.5, 1.5],
    "Iris-virginica example": [6.5, 3.0, 5.2, 2.0],
}

if "measurement_values" not in st.session_state:
    st.session_state.measurement_values = sample_options["Custom measurements"] or [5.1, 3.5, 1.4, 0.2]


def apply_sample():
    values = sample_options[st.session_state.sample_choice]
    if values:
        st.session_state.measurement_values = values
        for key, value in zip(
            ["sepal_length", "sepal_width", "petal_length", "petal_width"],
            values,
        ):
            st.session_state[key] = value

selected_sample = st.selectbox(
    "Quick sample",
    list(sample_options),
    key="sample_choice",
    on_change=apply_sample,
    help="Load a representative Iris measurement set."
)
sample_values = st.session_state.measurement_values

col1, col2 = st.columns(2)

with col1:

    sepal_length = st.number_input(
        "Sepal Length (cm)",
        min_value=0.0,
        max_value=10.0,
        value=sample_values[0],
        key="sepal_length",
        step=0.1
    )

    sepal_width = st.number_input(
        "Sepal Width (cm)",
        min_value=0.0,
        max_value=10.0,
        value=sample_values[1],
        key="sepal_width",
        step=0.1
    )


with col2:

    petal_length = st.number_input(
        "Petal Length (cm)",
        min_value=0.0,
        max_value=10.0,
        value=sample_values[2],
        key="petal_length",
        step=0.1
    )

    petal_width = st.number_input(
        "Petal Width (cm)",
        min_value=0.0,
        max_value=10.0,
        value=sample_values[3],
        key="petal_width",
        step=0.1
    )


# ---------------------------------------------------
# INPUT DATAFRAME
# ---------------------------------------------------

input_data = pd.DataFrame(
    [[
        sepal_length,
        sepal_width,
        petal_length,
        petal_width
    ]],
    columns=FEATURE_COLUMNS
)


# ---------------------------------------------------
# SHOW INPUT
# ---------------------------------------------------

with st.expander("🔍 View Input Data"):

    st.dataframe(
        input_data,
        use_container_width=True,
        hide_index=True
    )


# ---------------------------------------------------
# PREDICTION BUTTON
# ---------------------------------------------------

st.write("")

if st.button("🔮 Predict Flower", type="primary"):

    # Scale input
    scaled_data = scaler.transform(input_data)

    # Prediction
    prediction = model.predict(scaled_data)

    # Convert encoded value back to species name
    predicted_species = encoder.inverse_transform(prediction)[0]

    # Probability
    probabilities = model.predict_proba(scaled_data)[0]

    classes = encoder.classes_

    confidence = max(probabilities) * 100


    # ---------------------------------------------------
    # RESULT
    # ---------------------------------------------------

    st.markdown(
        '<div class="prediction-box">',
        unsafe_allow_html=True
    )

    st.success("Prediction Completed Successfully!")

    st.markdown(
        f'<div class="flower-name">🌸 {predicted_species}</div>',
        unsafe_allow_html=True
    )

    st.metric(
        "Prediction Confidence",
        f"{confidence:.2f}%"
    )

    st.markdown("</div>", unsafe_allow_html=True)


    # ---------------------------------------------------
    # PROBABILITY
    # ---------------------------------------------------

    st.write("")

    st.subheader("📊 Prediction Probabilities")

    probability_data = pd.DataFrame(
        {
            "Flower Species": classes,
            "Probability": probabilities
        }
    )

    probability_data["Probability"] = (
        probability_data["Probability"] * 100
    )

    st.dataframe(
        probability_data.style.format({"Probability": "{:.2f}%"}),
        use_container_width=True,
        hide_index=True,
    )

    st.bar_chart(probability_data.set_index("Flower Species"))


# ---------------------------------------------------
# DATASET INFORMATION
# ---------------------------------------------------

st.divider()

st.subheader("📚 Iris Dataset")

info1, info2, info3, info4 = st.columns(4)

with info1:
    st.markdown(
        f'<div class="info-card">'
        f'<h3>🌿 {len(dataset)}</h3>'
        '<p>Total Samples</p>'
        '</div>',
        unsafe_allow_html=True
    )

with info2:
    st.markdown(
        '<div class="info-card">'
        '<h3>📏 4</h3>'
        '<p>Features</p>'
        '</div>',
        unsafe_allow_html=True
    )

with info3:
    st.markdown(
        f'<div class="info-card">'
        f'<h3>🌸 {dataset["Species"].nunique()}</h3>'
        '<p>Flower Classes</p>'
        '</div>',
        unsafe_allow_html=True
    )

with info4:
    st.markdown(
        '<div class="info-card">'
        '<h3>🤖 ML</h3>'
        '<p>Logistic Regression</p>'
        '</div>',
        unsafe_allow_html=True
    )


# ---------------------------------------------------
# FOOTER
# ---------------------------------------------------

st.write("")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#64748b;
        padding:25px;
        font-size:14px;
    ">
        🌸 Iris Flower Classification |
        Built with Python & Streamlit
    </div>
    """,
    unsafe_allow_html=True
)

