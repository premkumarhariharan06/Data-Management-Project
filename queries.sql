-- Count signals in each class.
SELECT koi_pdisposition, COUNT(*) AS signal_count
FROM signals
GROUP BY koi_pdisposition;

-- Compare average transit measurements between classes.
SELECT
    koi_pdisposition,
    AVG(koi_period) AS average_period,
    AVG(koi_duration) AS average_duration,
    AVG(koi_depth) AS average_depth
FROM signals
GROUP BY koi_pdisposition;

-- Find the ten stars with the most signals.
SELECT kepid, COUNT(*) AS signal_count
FROM signals
GROUP BY kepid
ORDER BY signal_count DESC, kepid
LIMIT 10;

-- Count missing measurements in each class.
SELECT
    koi_pdisposition,
    SUM(CASE WHEN koi_depth IS NULL THEN 1 ELSE 0 END)
        AS missing_depth,
    SUM(CASE WHEN koi_steff IS NULL THEN 1 ELSE 0 END)
        AS missing_temperature,
    SUM(CASE WHEN koi_srad IS NULL THEN 1 ELSE 0 END)
        AS missing_radius
FROM signals
JOIN stars ON signals.kepid = stars.kepid
GROUP BY koi_pdisposition;

-- Combine signal measurements and star properties for analysis.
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