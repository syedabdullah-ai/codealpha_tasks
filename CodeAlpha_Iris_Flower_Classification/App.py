import streamlit as st
import pandas as pd
from pathlib import Path

from prediction import FEATURE_COLUMNS, SAMPLES, load_models, predict

BASE_DIR = Path(__file__).resolve().parent
st.set_page_config(page_title="Iris Flower Classifier", page_icon="🌸", layout="wide")

st.markdown("""
<style>
.iris-hero {background:linear-gradient(125deg,#183e32,#387458);color:white;padding:1.8rem;
    border-radius:22px;margin-bottom:1rem;}
.iris-kicker {font-size:.78rem;letter-spacing:.13em;text-transform:uppercase;opacity:.9}
.iris-title {font-size:clamp(1.65rem,4vw,2.8rem);font-weight:800;line-height:1.15;margin:.35rem 0}
.iris-copy {font-size:1rem;max-width:62ch;opacity:.95}
[data-testid="stMetric"] {border:1px solid #327453;border-radius:16px;padding:1rem;min-width:0}
</style>
<div class="iris-hero"><div class="iris-kicker">Machine learning / species classification</div>
<div class="iris-title">Iris flower classifier</div>
<div class="iris-copy">Four measurements in centimeters help the original Logistic Regression model estimate which of the three Iris species a flower resembles.</div></div>
""", unsafe_allow_html=True)


@st.cache_resource
def cached_models():
    return load_models(BASE_DIR)


@st.cache_data
def load_dataset():
    return pd.read_csv(BASE_DIR / "Iris.csv")


try:
    models = cached_models()
    dataset = load_dataset()
except (OSError, ImportError, ValueError) as exc:
    st.error("Could not load the original saved model or dataset. Install the version in requirements.txt and keep the three bundled model files next to App.py.")
    st.stop()

with st.sidebar:
    st.header("Model details")
    st.markdown("**Algorithm:** Logistic Regression\n\n**Preprocessing:** StandardScaler\n\n**Output:** Three species")
    st.caption("This uses the original trained artifacts. A predicted probability is not a validation accuracy or a guarantee.")
    st.divider()
    st.write("Classes")
    st.write("• Iris-setosa\n\n• Iris-versicolor\n\n• Iris-virginica")

overview, explore=st.tabs(["Predict a flower", "Explore dataset"])
keys=["sepal_length","sepal_width","petal_length","petal_width"]
labels=["Sepal length","Sepal width","Petal length","Petal width"]
defaults=SAMPLES["Iris-setosa example"]
for key,value in zip(keys,defaults):
    if key not in st.session_state:
        st.session_state[key]=float(value)
if "prediction_result" not in st.session_state:
    st.session_state.prediction_result=None


def apply_sample():
    chosen=st.session_state.sample_choice
    if chosen in SAMPLES:
        for key,value in zip(keys,SAMPLES[chosen]):
            st.session_state[key]=float(value)
        st.session_state.prediction_result=None


def custom_changed():
    st.session_state.sample_choice="Custom measurements"
    st.session_state.prediction_result=None


with overview:
    form_col,result_col=st.columns([1.1,1],gap="large")
    with form_col:
        st.subheader("Flower measurements")
        st.selectbox("Load an example",["Custom measurements",*SAMPLES.keys()],
                     key="sample_choice",on_change=apply_sample)
        input_cols=st.columns(2)
        for i,(key,label,feature) in enumerate(zip(keys,labels,FEATURE_COLUMNS)):
            with input_cols[i%2]:
                st.number_input(label+" (cm)",min_value=0.01,max_value=20.0,step=0.1,format="%.2f",
                                key=key,on_change=custom_changed,
                                help=f"Dataset range: {dataset[feature].min():.1f}–{dataset[feature].max():.1f} cm")
        vals=[st.session_state[key] for key in keys]
        outside=[label for label,value,feature in zip(labels,vals,FEATURE_COLUMNS)
                 if not dataset[feature].min()<=value<=dataset[feature].max()]
        if outside:
            st.warning("Outside the observed dataset range: "+", ".join(outside)+
                       ". The model can extrapolate, but its prediction may be unreliable.")
        if st.button("Predict flower",type="primary",width="stretch"):
            try:
                st.session_state.prediction_result=(vals, predict(models,vals))
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
        with st.expander("View exact model input"):
            st.dataframe(pd.DataFrame([vals],columns=FEATURE_COLUMNS),hide_index=True,width="stretch")
    with result_col:
        st.subheader("Prediction")
        result=st.session_state.prediction_result
        if result is None or result[0]!=vals:
            st.info("Select an example or enter your own measurements, then click Predict flower.")
        else:
            species,dist=result[1]
            st.success(species)
            st.metric("Model-estimated probability",f"{dist[species]*100:.1f}%")
            st.caption("This is the model's probability for the selected species, not measured model accuracy. It may be uncalibrated.")
            probability=pd.DataFrame({"Species":list(dist),"Probability (%)":[v*100 for v in dist.values()]})
            st.bar_chart(probability.set_index("Species")["Probability (%)"],horizontal=True)
            st.dataframe(probability,hide_index=True,width="stretch",
                         column_config={"Probability (%)":st.column_config.NumberColumn(format="%.2f%%")})

with explore:
    st.subheader("Bundled Iris data")
    cols=st.columns(3)
    cols[0].metric("Rows",len(dataset))
    cols[1].metric("Input features",len(FEATURE_COLUMNS))
    cols[2].metric("Species",dataset["Species"].nunique())
    st.caption("Dataset overview only. The original notebook contains the training and evaluation workflow, preserved unchanged.")
    selection=st.multiselect("Filter species",sorted(dataset["Species"].unique()))
    selected=dataset[dataset["Species"].isin(selection)] if selection else dataset
    st.scatter_chart(selected,x="PetalLengthCm",y="PetalWidthCm",color="Species")
    st.dataframe(selected,hide_index=True,width="stretch")
st.divider()
st.caption("Educational project • Original Logistic Regression model • Python & Streamlit")
