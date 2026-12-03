# Kepler Planet Candidate Classification

CS 210 Data Management project using Python, SQLite, and Kepler data.

## Project Question

Does adding star temperature and radius improve classification of
Kepler signals as planet candidates or false positives?

## Current Progress

- Downloaded the Q1–Q17 DR25 Kepler dataset.
- Inspected 8,054 signals from 6,923 stars.
- Selected eight columns for the project.
- Checked missing values, duplicates, and conflicting star properties.
- Created SQLite stars and signals tables.
- Loaded the cleaned data into the database.
- Wrote SQL queries to summarize and join the tables.
- Verified that the joined dataset contains 8,054 records.

## Data Notes

- 4,034 signals are labeled CANDIDATE.
- 4,020 signals are labeled FALSE POSITIVE.
- Transit depth, star temperature, and star radius each have 59 missing values.
- One signal has a recorded transit depth of zero and has been retained.
- Missing measurements have not been filled yet.

## Files

- inspect_data.py: inspects the original dataset.
- clean_data.py: selects columns and prepares the cleaned CSV.
- schema.sql: defines the database tables.
- create_database.py: creates and loads the SQLite database.
- queries.sql: contains the analysis queries.
- run_queries.py: runs the queries and prints results.
- data/: contains the original and cleaned CSV files.

## Running the Current Project

Create and activate a Python virtual environment, then run:

    python -m pip install -r requirements.txt
    python inspect_data.py
    python clean_data.py
    python create_database.py
    python run_queries.py

The database file kepler.db is generated locally.

## Next Steps

- Split the data into training and testing groups by star.
- Create exploratory graphs.
- Train logistic regression and random forest models.
- Compare performance with and without star properties.
- Write the final report.

## Data Source

NASA Exoplanet Archive, Q1–Q17 DR25 Kepler Objects of Interest:
https://exoplanetarchive.ipac.caltech.edu/docs/Q1Q17-DR25-KOIcompanion.html