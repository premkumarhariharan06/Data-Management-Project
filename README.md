# Kepler Planet Candidate Classification

CS 210 Data Management project using Python, SQLite, and Kepler data.

## Project Question

Does adding star temperature and radius improve classification of Kepler signals as planet candidates or false positives?

The project combines data cleaning, a relational database, SQL queries, and machine learning. It compares logistic regression and random forest models using signal measurements alone and then adding two stellar properties.

## Dataset

The project uses the NASA Kepler Q1–Q17 DR25 Objects of Interest dataset.

- 8,054 signals from 6,923 stars.
- 4,034 signals labeled CANDIDATE.
- 4,020 signals labeled FALSE POSITIVE.

Eight columns are used:

| Column | Description |
|---|---|
| kepid | Star identifier |
| kepoi_name | Signal identifier |
| koi_pdisposition | Classification label |
| koi_period | Orbital period |
| koi_duration | Transit duration |
| koi_depth | Transit depth |
| koi_steff | Stellar effective temperature |
| koi_srad | Stellar radius |

A CANDIDATE label does not mean that a planet has been confirmed.

## Data Preparation

The data was checked for missing values, duplicate records, repeated signal identifiers, and conflicting stellar properties.

Transit depth, stellar temperature, and stellar radius each had 59 missing values. One signal had a recorded transit depth of zero and was retained. All 8,054 signals were retained during cleaning.

Missing values remain in the cleaned CSV and are stored as NULL in SQLite. During modeling, missing measurements are filled using medians calculated from the training data only.

## Database Design

The SQLite database contains two related tables:

- `stars`: one record per star, with `kepid` as the primary key and columns for temperature and radius.
- `signals`: one record per signal, with `kepoi_name` as the primary key and `kepid` as a foreign key referencing `stars`.

This separates stellar properties from signal measurements. SQL queries summarize the data and join the tables to produce the modeling dataset.

The database contains 6,923 stars and 8,054 signals. The joined dataset contains 8,054 records.

## Training and Evaluation

The data is split by star using `GroupShuffleSplit`, with a test size of 20% of stars and `random_state=42`.

| Set | Stars | Signals | Candidates | False positives |
|---|---:|---:|---:|---:|
| Training | 5,538 | 6,433 | 3,226 | 3,207 |
| Testing | 1,385 | 1,621 | 808 | 813 |

No star appears in both sets. This keeps signals from the same star together and avoids overlap between training and testing.

Two feature sets are compared:

1. Signal measurements: period, duration, and depth.
2. Signal and stellar measurements: the same three features plus stellar temperature and radius.

The models are:

- A baseline that always predicts the most common training label.
- Logistic regression with median imputation and standard scaling.
- Random forest with median imputation and 200 trees.

Imputation and scaling are fitted only on the training data. Identifiers are not used as predictors. All models are evaluated on the same test set.

## Exploratory Data Analysis

The training data was explored using feature distributions grouped by
classification and a Spearman correlation heatmap. Missing measurements
were excluded from the relevant calculations. Period, depth, and radius
were plotted on log10 scales; nonpositive values were excluded from
those plots only. These visualization choices did not change model inputs.

False positives showed a larger concentration at short orbital periods
and very large transit depths. Stellar temperature and radius overlapped
substantially between classes, although false positives had more extended
upper tails.

The strongest feature correlations were temperature with radius (0.59)
and period with duration (0.57). All other pairwise correlations had
absolute values no greater than 0.26.

Generated files:

- `figures/eda_feature_distributions.png`
- `figures/eda_correlation_heatmap.png`
- `results/eda_summary.csv`
- `results/eda_missing_values.csv`
- `results/eda_correlations.csv`

## Results

Precision, recall, and F1 treat CANDIDATE as the positive class.

| Model | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Baseline | 0.4985 | 0.4985 | 1.0000 | 0.6653 |
| Logistic regression: signals only | 0.6786 | 0.6179 | 0.9307 | 0.7427 |
| Logistic regression: signals and stars | 0.6952 | 0.6387 | 0.8948 | 0.7454 |
| Random forest: signals only | 0.8094 | 0.7845 | 0.8515 | 0.8166 |
| Random forest: signals and stars | 0.8384 | 0.8160 | 0.8725 | 0.8433 |

The random forest using both signal and stellar measurements performed best on this test set. Adding stellar properties increased its accuracy by 2.90 percentage points and reduced total errors from 309 to 262.

| Random forest result | Signals only | Signals and stars |
|---|---:|---:|
| Correctly rejected false positives | 624 | 654 |
| False positives predicted as candidates | 189 | 159 |
| Missed candidates | 120 | 103 |
| Correctly identified candidates | 688 | 705 |

These results support the usefulness of stellar properties for this task. However, the experiment uses one train–test split and predicts catalog labels rather than confirming planets.

## Project Files

The Python scripts, SQL files, and CSV inputs are located in the project root.

| File or folder | Purpose |
|---|---|
| `kepler_dr25.csv` | Original dataset |
| `inspect_data.py` | Inspects the original dataset |
| `clean_data.py` | Selects columns and prepares the cleaned CSV |
| `kepler_clean.csv` | Cleaned dataset |
| `schema.sql` | Defines the database tables |
| `create_database.py` | Creates and loads the SQLite database |
| `kepler.db` | Generated local database |
| `queries.sql` | SQL analysis queries |
| `run_queries.py` | Runs the SQL queries |
| `split_data.py` | Splits the joined data by star |
| `train.csv` and `test.csv` | Generated training and testing datasets |
| `train_models.py` | Trains and evaluates the five model configurations |
| `explore_data.py` | Generates training-data summaries, distributions, and a correlation heatmap |
| `requirements.txt` | Python package versions |
| `results/` | Model metrics and test predictions |
| `figures/` | Confusion matrix images |

## How to Run

The project was run using Python 3.12. SQLite is included with Python, so a separate database application is not required.

Ensure the original dataset is saved as `kepler_dr25.csv` in the project folder.

Run the scripts in this order:

```bash
python inspect_data.py
python clean_data.py
python create_database.py
python run_queries.py
python split_data.py
python explore_data.py
python train_models.py
```

The workflow generates the cleaned CSV, SQLite database, training and testing CSVs, and evaluation outputs.

The main results are saved to:

- `results/model_comparison.csv`
- `results/test_predictions.csv`
- `figures/`, containing five confusion matrix images

The database is generated locally and is excluded from Git.

## Limitations

- Results are based on a single split by star.
- Only five numerical predictors are considered.
- Median imputation is a simple approach to missing measurements.
- The models predict existing candidate and false-positive labels; they do not establish whether a planet exists.
- Performance on this dataset may not generalize to observations from other missions.

## Data Source

NASA Exoplanet Archive, Q1–Q17 DR25 Kepler Objects of Interest:

https://exoplanetarchive.ipac.caltech.edu/docs/Q1Q17-DR25-KOIcompanion.html