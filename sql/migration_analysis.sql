-- =====================================================================
-- Migration in the Netherlands, 2006-2025
-- SQL analysis (SQLite)
--
-- Table: migration
--   year              the calendar year (2006 ... 2025)
--   country_code      CBS code for the country of birth
--   country_of_birth  country of birth, in English
--   continent         Europe, Africa, Americas, Asia or Oceania
--   immigration       people who moved TO the Netherlands that year
--   emigration        people who LEFT the Netherlands that year
--                     (including administrative corrections, as CBS reports it)
--   net_migration     immigration - emigration
--
-- Run all queries with:  python python/run_sql.py
-- Each query starts with a line "-- Q<number>: <question>".
-- =====================================================================


-- Q1: How did immigration, emigration and net migration change each year?
SELECT
    year,
    SUM(immigration)   AS immigration,
    SUM(emigration)    AS emigration,
    SUM(net_migration) AS net_migration
FROM migration
GROUP BY year
ORDER BY year;


-- Q2: Which 5 years had the highest net migration, and how much did immigration change versus the year before?
WITH yearly AS (
    SELECT year,
           SUM(immigration)   AS immigration,
           SUM(net_migration) AS net_migration
    FROM migration
    GROUP BY year
)
SELECT
    year,
    immigration,
    net_migration,
    immigration - LAG(immigration) OVER (ORDER BY year) AS change_vs_previous_year
FROM yearly
ORDER BY net_migration DESC
LIMIT 5;


-- Q3: Which 10 countries of birth sent the most immigrants in total (2006-2025)?
--     (people born in the Netherlands are left out: they are Dutch people coming back)
SELECT
    country_of_birth,
    continent,
    SUM(immigration)   AS total_immigration,
    SUM(emigration)    AS total_emigration,
    SUM(net_migration) AS total_net_migration
FROM migration
WHERE country_of_birth <> 'Netherlands'
GROUP BY country_of_birth, continent
ORDER BY total_immigration DESC
LIMIT 10;


-- Q4: How did the origin of immigrants (by continent) change over time?
--     Share of all foreign-born immigrants, per 5-year period.
WITH by_period AS (
    SELECT
        CASE
            WHEN year BETWEEN 2006 AND 2010 THEN '2006-2010'
            WHEN year BETWEEN 2011 AND 2015 THEN '2011-2015'
            WHEN year BETWEEN 2016 AND 2020 THEN '2016-2020'
            ELSE '2021-2025'
        END AS period,
        continent,
        SUM(immigration) AS immigration
    FROM migration
    WHERE country_of_birth <> 'Netherlands'
    GROUP BY period, continent
)
SELECT
    period,
    continent,
    immigration,
    ROUND(100.0 * immigration / SUM(immigration) OVER (PARTITION BY period), 1) AS share_pct
FROM by_period
ORDER BY period, immigration DESC;


-- Q5: Which country of birth was the biggest source of immigrants in each year?
WITH ranked AS (
    SELECT
        year,
        country_of_birth,
        immigration,
        ROUND(100.0 * immigration / SUM(immigration) OVER (PARTITION BY year), 1) AS share_of_foreign_born_pct,
        ROW_NUMBER() OVER (PARTITION BY year ORDER BY immigration DESC) AS rank_in_year
    FROM migration
    WHERE country_of_birth <> 'Netherlands'
)
SELECT year, country_of_birth, immigration, share_of_foreign_born_pct
FROM ranked
WHERE rank_in_year = 1
ORDER BY year;


-- Q6: Which origins grew the most? Average yearly immigration 2006-2010 versus 2021-2025
--     (only countries with at least 1,000 immigrants a year in 2021-2025).
WITH early AS (
    SELECT country_of_birth, AVG(immigration) AS avg_2006_2010
    FROM migration
    WHERE year BETWEEN 2006 AND 2010
    GROUP BY country_of_birth
),
late AS (
    SELECT country_of_birth, AVG(immigration) AS avg_2021_2025
    FROM migration
    WHERE year BETWEEN 2021 AND 2025
    GROUP BY country_of_birth
)
SELECT
    late.country_of_birth,
    CAST(ROUND(early.avg_2006_2010) AS INTEGER) AS avg_2006_2010,
    CAST(ROUND(late.avg_2021_2025) AS INTEGER)  AS avg_2021_2025,
    CAST(ROUND(late.avg_2021_2025 - early.avg_2006_2010) AS INTEGER) AS increase_per_year
FROM late
JOIN early ON early.country_of_birth = late.country_of_birth
WHERE late.avg_2021_2025 >= 1000
  AND late.country_of_birth <> 'Netherlands'
ORDER BY increase_per_year DESC
LIMIT 10;


-- Q7: Who stays and who leaves again? For the 15 largest origins (2006-2025),
--     how many people emigrated for every 100 who immigrated?
SELECT
    country_of_birth,
    SUM(immigration) AS total_immigration,
    SUM(emigration)  AS total_emigration,
    ROUND(100.0 * SUM(emigration) / SUM(immigration), 1) AS emigrants_per_100_immigrants
FROM migration
WHERE country_of_birth <> 'Netherlands'
GROUP BY country_of_birth
ORDER BY total_immigration DESC
LIMIT 15;


-- Q8: Are more people born in the Netherlands leaving than coming back?
SELECT
    year,
    immigration   AS dutch_born_returning,
    emigration    AS dutch_born_leaving,
    net_migration AS dutch_born_net
FROM migration
WHERE country_of_birth = 'Netherlands'
ORDER BY year;
