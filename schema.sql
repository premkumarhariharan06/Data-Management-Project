CREATE TABLE IF NOT EXISTS stars (
    kepid INTEGER PRIMARY KEY,
    koi_steff REAL,
    koi_srad REAL
);

CREATE TABLE IF NOT EXISTS signals (
    kepoi_name TEXT PRIMARY KEY,
    kepid INTEGER NOT NULL,
    koi_pdisposition TEXT NOT NULL
        CHECK (koi_pdisposition IN ('CANDIDATE', 'FALSE POSITIVE')),
    koi_period REAL,
    koi_duration REAL,
    koi_depth REAL,
    FOREIGN KEY (kepid) REFERENCES stars(kepid)
);