from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    ConfusionMatrixDisplay,
)

project_folder = Path(__file__).parent
results_folder = project_folder / "results"
figures_folder = project_folder / "figures"

results_folder.mkdir(exist_ok=True)
figures_folder.mkdir(exist_ok=True)

train_data = pd.read_csv(project_folder / "train.csv")
test_data = pd.read_csv(project_folder / "test.csv")

# Confirm that stars do not overlap between training and testing.
assert set(train_data["kepid"]).isdisjoint(test_data["kepid"])

label_mapping = {
    "FALSE POSITIVE": 0,
    "CANDIDATE": 1,
}

y_train = train_data["koi_pdisposition"].map(label_mapping)
y_test = test_data["koi_pdisposition"].map(label_mapping)

assert y_train.notna().all()
assert y_test.notna().all()

signal_features = [
    "koi_period",
    "koi_duration",
    "koi_depth",
]

combined_features = signal_features + [
    "koi_steff",
    "koi_srad",
]

feature_sets = {
    "signal_only": signal_features,
    "signal_and_star": combined_features,
}

results = []

predictions = test_data[
    ["kepoi_name", "kepid", "koi_pdisposition"]
].copy()


def evaluate_model(name, model, features):
    X_train = train_data[features]
    X_test = test_data[features]

    model.fit(X_train, y_train)
    predicted = model.predict(X_test)

    results.append({
        "model": name,
        "accuracy": accuracy_score(y_test, predicted),
        "precision": precision_score(
            y_test, predicted, zero_division=0
        ),
        "recall": recall_score(
            y_test, predicted, zero_division=0
        ),
        "f1": f1_score(
            y_test, predicted, zero_division=0
        ),
    })

    predictions[name] = [
        "CANDIDATE" if value == 1 else "FALSE POSITIVE"
        for value in predicted
    ]

    display = ConfusionMatrixDisplay.from_predictions(
        y_test,
        predicted,
        labels=[0, 1],
        display_labels=["FALSE POSITIVE", "CANDIDATE"],
        cmap="Blues",
        colorbar=False,
    )

    display.ax_.set_title(name.replace("_", " "))
    display.figure_.tight_layout()
    display.figure_.savefig(
        figures_folder / f"{name}_confusion_matrix.png",
        dpi=150,
    )
    plt.close(display.figure_)


# Baseline: always predict the most common training label.
baseline = DummyClassifier(strategy="most_frequent")
evaluate_model("baseline", baseline, ["koi_period"])

for feature_name, features in feature_sets.items():
    logistic_model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(max_iter=2000)),
    ])

    evaluate_model(
        f"logistic_{feature_name}",
        logistic_model,
        features,
    )

    forest_model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            n_jobs=-1,
        )),
    ])

    evaluate_model(
        f"forest_{feature_name}",
        forest_model,
        features,
    )

results_table = pd.DataFrame(results)

results_table.to_csv(
    results_folder / "model_comparison.csv",
    index=False,
)

predictions.to_csv(
    results_folder / "test_predictions.csv",
    index=False,
)

print("\nModel comparison:")
print(results_table.round(4).to_string(index=False))

print("\nSaved results to:", results_folder)
print("Saved confusion matrices to:", figures_folder)