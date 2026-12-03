from pathlib import Path
import pandas as pd

data = pd.read_csv("kepler_dr25.csv", comment="#")

columns = [
    "kepid",
    "kepoi_name",
    "koi_pdisposition",
    "koi_period",
    "koi_duration",
    "koi_depth",
    "koi_steff",
    "koi_srad"
]

clean_data = data[columns].copy()

# Keep records with identifiers and a usable classification.
clean_data = clean_data.dropna(subset=["kepid", "kepoi_name"])

valid_labels = ["CANDIDATE", "FALSE POSITIVE"]
clean_data = clean_data[
    clean_data["koi_pdisposition"].isin(valid_labels)
]

# Remove identical records.
clean_data = clean_data.drop_duplicates()

# Convert measurements to numbers.
numeric_columns = [
    "koi_period",
    "koi_duration",
    "koi_depth",
    "koi_steff",
    "koi_srad"
]

for column in numeric_columns:
    clean_data[column] = pd.to_numeric(
        clean_data[column], errors="coerce"
    )

print("Original rows:", len(data))
print("Rows after cleaning:", len(clean_data))

print("\nMissing values:")
print(clean_data.isna().sum())

# Check for zero or negative measurements
print("\nZero or negative measurements:")
print((clean_data[numeric_columns] <= 0).sum())

# Check whether the same star has conflicting properties.
star_properties = ["koi_steff", "koi_srad"]

property_counts = clean_data.groupby("kepid")[star_properties].nunique()
conflicting_stars = property_counts[
    (property_counts > 1).any(axis=1)
]

print("\nStars with conflicting temperature or radius:")
print(len(conflicting_stars))

if not conflicting_stars.empty:
    print("\nExample conflicting records:")
    example_ids = conflicting_stars.index[:5]

    print(
        clean_data.loc[
            clean_data["kepid"].isin(example_ids),
            ["kepid", "kepoi_name", "koi_steff", "koi_srad"]
        ].to_string(index=False)
    )

clean_data.to_csv("kepler_clean.csv", index=False)

print("\nSaved:", "kepler_clean.csv")

print("\nRecord with zero or negative transit depth:")

print(
    clean_data.loc[
        clean_data["koi_depth"] <= 0,
        [
            "kepoi_name",
            "koi_pdisposition",
            "koi_period",
            "koi_duration",
            "koi_depth"
        ]
    ].to_string(index=False)
)