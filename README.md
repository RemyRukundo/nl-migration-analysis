# Migration in the Netherlands, 2006-2025

How many people moved **to** the Netherlands and how many **left**, every year for the last 20 years, and **where the immigrants were born**, using official data from **CBS (Statistics Netherlands)**, analysed with **SQL (SQLite)** and **Python (pandas, matplotlib)**.

**Tools:** SQL · Python · pandas · matplotlib · CBS open data API
**Next step:** Power BI dashboard (coming soon)

---

## Key findings

| | 2006 | 2025 | Change |
|---|---:|---:|---:|
| Immigration | 101,150 | 308,357 | **3.0×** |
| Emigration | 132,470 | 214,821 | 1.6× |
| Net migration | −31,320 | +93,536 | |

1. **Immigration tripled in 20 years.** Emigration grew too, but much more slowly. Over 2006-2025 the Netherlands gained **1.3 million** people through migration.
2. **Net migration was negative in 2006-2007**: more people left than arrived. It has been positive every year since 2008.
3. **2022 was the record year:** 403,108 immigrants and net migration of +223,798, driven by people fleeing the war in **Ukraine** (99,743 Ukraine-born immigrants in one year).
4. **Poland is the #1 country of birth** over the whole period (408,158 immigrants). It was the biggest source every year except 2016 (Syria) and 2022-2025 (Ukraine).
5. **About half of immigrants are born in Europe.** Asia's share grew from 24% (2006-2010) to 28% (2021-2025), while the shares of the Americas and Africa fell.
6. **Some groups stay, others come and go.** For every 100 immigrants born in Syria, only 5 emigrated again; for Germany it was 81 and for the United Kingdom 79 (typical of short-term work and study moves).
7. **More people born in the Netherlands leave than come back**: in total 327,120 more over 20 years. 2020 (COVID) is the only exception.

```mermaid
xychart-beta
    title "Immigration (top line) vs emigration (bottom line), thousands per year"
    x-axis [2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
    y-axis "People (thousands)" 0 --> 420
    line [101.2, 116.8, 143.5, 146.4, 154.4, 163.0, 158.4, 164.8, 182.9, 204.6, 230.7, 235.0, 243.7, 269.1, 220.9, 252.5, 403.1, 335.7, 316.3, 308.4]
    line [132.5, 122.6, 117.8, 111.9, 121.4, 133.2, 144.5, 145.7, 147.9, 149.5, 151.5, 154.3, 157.4, 161.0, 152.5, 145.3, 179.3, 198.3, 208.5, 214.8]
```

```mermaid
xychart-beta
    title "Top 10 countries of birth of immigrants, 2006-2025 (thousands)"
    x-axis [Poland, Ukraine, Syria, Germany, India, Turkey, Romania, Bulgaria, China, Italy]
    y-axis "Immigrants (thousands)" 0 --> 420
    bar [408.2, 202.1, 193.3, 182.4, 140.0, 137.6, 128.4, 124.8, 117.4, 102.4]
```

---

## Questions answered

Each question is answered twice: in SQL (`sql/migration_analysis.sql`) and in Python (`python/analysis.py`).

| # | Question |
|---|---|
| Q1 | How did immigration, emigration and net migration change each year? |
| Q2 | Which years had the highest net migration? |
| Q3 | Which 10 countries of birth sent the most immigrants? |
| Q4 | How did the origin of immigrants (by continent) change over time? |
| Q5 | Which country was the biggest source of immigrants in each year? |
| Q6 | Which origins grew the most (2006-2010 vs 2021-2025)? |
| Q7 | Who stays and who leaves again (emigrants per 100 immigrants)? |
| Q8 | Are more people born in the Netherlands leaving than coming back? |

---

## Project structure

```
nl-migration-analysis/
├── data/
│   └── migration_by_country_of_birth.csv   clean data, English (4,832 rows)
├── sql/
│   └── migration_analysis.sql              8 questions in SQL (SQLite)
├── python/
│   ├── download_cbs_data.py                downloads + cleans the data from CBS
│   ├── run_sql.py                          loads the CSV into SQLite and runs every SQL question
│   └── analysis.py                         same questions in pandas + 5 charts
├── charts/                                 charts made by analysis.py
├── requirements.txt
└── README.md
```

## How to run it

```bash
pip install -r requirements.txt

python python/download_cbs_data.py   # optional: download fresh data from CBS
python python/run_sql.py             # SQL answers
python python/analysis.py            # Python answers + charts in /charts
```

---

## Data

**Source:** CBS StatLine, open data ([opendata.cbs.nl](https://opendata.cbs.nl))

| Years | CBS table |
|---|---|
| 2006-2019 | **03742**: Immigration and emigration; age, marital status, country of birth; 1995-2022 |
| 2020-2025 | **85469NED**: Immigration and emigration; age, marital status, country of birth (final figures) |
| labels | **85287ENG**: English version, used to translate country names |

The two tables give identical figures for every country in 2020-2022, so they can be joined into one 20-year series.

**Cleaning:**
- kept the totals for all sexes, ages and marital statuses
- kept one row per **country of birth** (247 countries); continent totals were removed so the countries add up to the national total
- translated all labels to English and added a `continent` column
- removed rows where CBS has no figure (for example South Sudan before 2011)
- checked: the countries add up to the CBS national totals for every year (difference ≤ 3 people)

**Columns:** `year`, `country_code`, `country_of_birth`, `continent`, `immigration`, `emigration`, `net_migration`

## Limits

- **Country of birth is not nationality.** A person born in Germany may be Dutch.
- **Emigration includes administrative corrections**, which CBS counts in its official emigration numbers: people removed from the population register because they left without telling the municipality.
- **Break in 2020 for former countries.** Up to 2019, CBS counted people born before a country split under the old country (Soviet Union, Yugoslavia, Czechoslovakia, Netherlands Antilles). From 2020 they are counted under today's countries, so Curaçao, Russia and others jump in 2020.
- The data show **how many** people moved, not **why**.

---

Built by **Remy Rukundo**, Rotterdam · Data: © CBS, reproduction permitted with source attribution
