from pathlib import Path
import sqlite3
import pandas as pd

data = pd.read_csv("kepler_clean.csv")

# Collect one record per star.
stars = data.groupby("kepid", as_index=False)[
    ["koi_steff", "koi_srad"]
].first()

signals = data[
    [
        "kepoi_name",
        "kepid",
        "koi_pdisposition",
        "koi_period",
        "koi_duration",
        "koi_depth"
    ]
]

# Convert pandas missing values to None.
stars = stars.astype(object).where(stars.notna(), None)
signals = signals.astype(object).where(signals.notna(), None)

# Connect to the database.
connection = sqlite3.connect("kepler.db")
connection.execute("PRAGMA foreign_keys = ON;")

try:
    # Create the tables
    schema = (Path(__file__).parent / "schema.sql").read_text()
    connection.executescript(schema)

    
    with connection:
        # Delete signals first because they reference stars.
        connection.execute("DELETE FROM signals;")
        connection.execute("DELETE FROM stars;")

        # Insert stars first so every signal can reference an existing star.
        connection.executemany(
            """
            INSERT INTO stars (kepid, koi_steff, koi_srad)
            VALUES (?, ?, ?);
            """,
            stars.itertuples(index=False, name=None)
        )

        connection.executemany(
            """
            INSERT INTO signals (
                kepoi_name,
                kepid,
                koi_pdisposition,
                koi_period,
                koi_duration,
                koi_depth
            )
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            signals.itertuples(index=False, name=None)
        )

    star_count = connection.execute(
        "SELECT COUNT(*) FROM stars;"
    ).fetchone()[0]

    signal_count = connection.execute(
        "SELECT COUNT(*) FROM signals;"
    ).fetchone()[0]

    print("Database created:", "kepler.db")
    print("Stars:", star_count)
    print("Signals:", signal_count)

    print("\nClassification counts:")

    results = connection.execute(
        """
        SELECT koi_pdisposition, COUNT(*)
        FROM signals
        GROUP BY koi_pdisposition;
        """
    ).fetchall()

    for label, count in results:
        print(label, count)

finally:
    connection.close()