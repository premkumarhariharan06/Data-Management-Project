from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

project_folder = Path(__file__).parent
data = pd.read_csv(project_folder / "train.csv")

figures_folder = project_folder / "figures"
results_folder = project_folder / "results"
figures_folder.mkdir(exist_ok=True)
results_folder.mkdir(exist_ok=True)

features = {
    "koi_period": "Orbital period (days)",
    "koi_duration": "Transit duration (hours)",
    "koi_depth": "Transit depth (ppm)",
    "koi_steff": "Stellar temperature (K)",
    "koi_srad": "Stellar radius (solar radii)",
}

classes = ["FALSE POSITIVE", "CANDIDATE"]
colors = ["tab:orange", "tab:blue"]

# Summary statistics use the original measurements.
summary = (
    data.groupby("koi_pdisposition")[list(features)]
    .describe()
)
summary.to_csv(results_folder / "eda_summary.csv")

missing = data[list(features)].isna().sum()
missing.to_csv(
    results_folder / "eda_missing_values.csv",
    header=["missing_count"],
)

print("Training-set class counts:")
print(data["koi_pdisposition"].value_counts())

print("\nMissing measurements:")
print(missing)

print("\nMedian measurements by class:")
print(
    data.groupby("koi_pdisposition")[list(features)]
    .median()
    .round(3)
    .to_string()
)

# Log scales help display measurements spanning large ranges.
# These transformations are for visualization only.
log_features = {"koi_period", "koi_depth", "koi_srad"}

fig, axes = plt.subplots(2, 3, figsize=(13, 8))
axes = axes.ravel()

for ax, (column, label) in zip(axes, features.items()):
    values_by_class = []

    for class_name in classes:
        values = data.loc[
            data["koi_pdisposition"] == class_name, column
        ].dropna()

        if column in log_features:
            # log10 is undefined for zero or negative values.
            excluded = (values <= 0).sum()
            if excluded:
                print(
                    f"{column}, {class_name}: excluded "
                    f"{excluded} nonpositive value(s) "
                    "from the log-scale plot only."
                )

            values = np.log10(values[values > 0])

        values_by_class.append(values.to_numpy())

    # Both classes use the same bin boundaries.
    combined = np.concatenate(values_by_class)
    bins = np.histogram_bin_edges(combined, bins=35)

    for class_name, color, values in zip(
        classes, colors, values_by_class
    ):
        ax.hist(
            values,
            bins=bins,
            density=True,
            alpha=0.45,
            color=color,
            label=class_name,
        )

    ax.set_title(label)
    ax.set_xlabel(
        f"log10 of {label}" if column in log_features else label
    )
    ax.set_ylabel("Density")
    ax.grid(axis="y", alpha=0.2)

axes[0].legend(fontsize=8)
axes[-1].axis("off")

fig.suptitle("Training-set measurements by classification")
fig.tight_layout()
fig.savefig(
    figures_folder / "eda_feature_distributions.png",
    dpi=200,
)
plt.close(fig)

# Spearman correlations describe monotonic relationships.
# Missing values are excluded separately for each pair.
correlation = data[list(features)].corr(method="spearman")
correlation.to_csv(results_folder / "eda_correlations.csv")

short_names = [
    "Period",
    "Duration",
    "Depth",
    "Temperature",
    "Radius",
]

fig, ax = plt.subplots(figsize=(7, 6))
heatmap = ax.imshow(
    correlation,
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
)

ax.set_xticks(range(len(features)), labels=short_names)
ax.set_yticks(range(len(features)), labels=short_names)
plt.setp(ax.get_xticklabels(), rotation=35, ha="right")

for row in range(len(features)):
    for column in range(len(features)):
        value = correlation.iloc[row, column]
        ax.text(
            column,
            row,
            f"{value:.2f}",
            ha="center",
            va="center",
            color="white" if abs(value) > 0.6 else "black",
        )

fig.colorbar(
    heatmap,
    ax=ax,
    label="Spearman correlation",
)
ax.set_title("Training-set feature correlations")
fig.tight_layout()
fig.savefig(
    figures_folder / "eda_correlation_heatmap.png",
    dpi=200,
)
plt.close(fig)

print("\nSaved EDA figures and summary tables.")