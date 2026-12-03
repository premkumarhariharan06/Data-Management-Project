from pathlib import Path
import pandas as pd

# NASA CSV files can contain introductory lines starting with #.
data = pd.read_csv("kepler_dr25.csv", comment="#")

print("Number of rows and columns:")
print(data.shape)

print("\nColumn names:")
print(data.columns.tolist())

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

missing_columns = [column for column in columns if column not in data.columns]

if missing_columns:
    print("\nExpected columns missing from the file:")
    print(missing_columns)
else:
    selected_data = data[columns]

    print("\nFirst five rows:")
    print(selected_data.head().to_string(index=False))

    print("\nData types:")
    print(selected_data.dtypes)

    print("\nNumber of unique stars:")
    print(data["kepid"].nunique())

    print("\nClassification counts:")
    print(data["koi_pdisposition"].value_counts(dropna=False))

    print("\nMissing values in each selected column:")
    print(selected_data.isna().sum())

    print("\nNumber of completely duplicated rows:")
    print(data.duplicated().sum())

    print("\nNumber of repeated signal identifiers:")
    print(data["kepoi_name"].duplicated().sum())