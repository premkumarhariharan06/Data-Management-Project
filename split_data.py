from pathlib import Path
import sqlite3
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

project_folder = Path(__file__).parent
database_path = project_folder / "kepler.db"

if not database_path.exists():
    raise FileNotFoundError(f"Database not found: {database_path}")

connection = sqlite3.connect(database_path)

query = """
SELECT
    signals.kepoi_name,
    signals.kepid,
    signals.koi_pdisposition,
    signals.koi_period,
    signals.koi_duration,
    signals.koi_depth,
    stars.koi_steff,
    stars.koi_srad
FROM signals
JOIN stars ON signals.kepid = stars.kepid
ORDER BY signals.kepoi_name;
"""

try:
    data = pd.read_sql_query(query, connection)
finally:
    connection.close()

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_indices, test_indices = next(
    splitter.split(data, groups=data["kepid"])
)

train_data = data.iloc[train_indices].copy()
test_data = data.iloc[test_indices].copy()

train_stars = set(train_data["kepid"])
test_stars = set(test_data["kepid"])

# Check that no star appears in both groups.
assert train_stars.isdisjoint(test_stars)
assert len(train_data) + len(test_data) == len(data)

expected_labels = {"CANDIDATE", "FALSE POSITIVE"}
assert set(train_data["koi_pdisposition"]) == expected_labels
assert set(test_data["koi_pdisposition"]) == expected_labels

train_data.to_csv(project_folder / "train.csv", index=False)
test_data.to_csv(project_folder / "test.csv", index=False)

print("Training signals:", len(train_data))
print("Testing signals:", len(test_data))

print("\nTraining stars:", len(train_stars))
print("Testing stars:", len(test_stars))
print("Stars in both groups:", len(train_stars & test_stars))

print("\nTraining labels:")
print(train_data["koi_pdisposition"].value_counts())

print("\nTesting labels:")
print(test_data["koi_pdisposition"].value_counts())

print("\nSaved train.csv and test.csv")