# Iris Flower Classification

The original CodeAlpha machine-learning notebook trained a Logistic Regression
classifier for Iris-setosa, Iris-versicolor and Iris-virginica, using four flower
measurements. The companion Streamlit app loads the existing model, StandardScaler
and LabelEncoder artifacts; it does not retrain them or invent a performance score.

## Run

```bash
cd CodeAlpha_Iris_Flower_Classification
python -m pip install -r requirements.txt
streamlit run App.py
```

Choose one of the three example flowers or input the four measurements in
centimeters. Predict to see the model's estimated species and class probabilities.
A warning appears if measurements fall outside the observed dataset ranges.
Model probabilities are not a validation accuracy or guarantee.

The dataset tab includes a species filter, petal-measurement scatter plot, and
source CSV preview. Keep the three original .pkl files next to App.py. They are
trusted repository artifacts; never replace them with an untrusted pickle.

The artifact metadata records scikit-learn 1.9.0, so requirements use that exact
version to preserve serialization compatibility.

## Tests

```bash
python -m unittest discover -v
```

Includes tests of the original artifacts on all three examples, invalid
measurement handling and Streamlit sample switching.

Author: Syed Muhammad Abdullah. Original notebook and data retained.
