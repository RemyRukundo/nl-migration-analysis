"""
Python analysis and charts: migration in the Netherlands, 2006-2025.

The same questions as the SQL file, answered with pandas, plus 5 charts.

How to run (from the main folder of the project):
    python python/analysis.py

Output:
    - answers printed in the terminal
    - charts saved in the "charts" folder
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PROJECT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT / "data" / "migration_by_country_of_birth.csv"
CHARTS = PROJECT / "charts"
CHARTS.mkdir(exist_ok=True)

# Colours used in every chart
BLUE, ORANGE, GREY = "#2b6cb0", "#dd6b20", "#718096"
CONTINENT_COLOURS = {
    "Europe": "#2b6cb0",
    "Asia": "#dd6b20",
    "Americas": "#38a169",
    "Africa": "#d69e2e",
    "Oceania": "#805ad5",
}

plt.rcParams.update({
    "figure.figsize": (10, 5.5),
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "font.size": 11,
})


def thousands(x, _pos=None):
    """Axis label like 150k instead of 150000."""
    return f"{x / 1000:,.0f}k"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=120)
    plt.close(fig)
    print(f"  chart saved: charts/{name}")


def title(text):
    print("\n" + "=" * 80 + f"\n{text}\n" + "=" * 80)


# ---------------------------------------------------------------------------
# Load the data
# ---------------------------------------------------------------------------
df = pd.read_csv(CSV_FILE)
foreign = df[df["country_of_birth"] != "Netherlands"]  # born outside NL

print(f"Rows: {len(df):,} | Years: {df.year.min()}-{df.year.max()} | "
      f"Countries of birth: {df.country_of_birth.nunique()}")

# ---------------------------------------------------------------------------
# Q1. Immigration, emigration and net migration per year
# ---------------------------------------------------------------------------
title("Q1. Immigration, emigration and net migration per year")
yearly = df.groupby("year")[["immigration", "emigration", "net_migration"]].sum()
print(yearly.to_string())

first, last = yearly.loc[2006], yearly.loc[2025]
print(f"\nImmigration 2006 -> 2025: {first.immigration:,} -> {last.immigration:,} "
      f"({last.immigration / first.immigration:.1f}x)")
print(f"Emigration  2006 -> 2025: {first.emigration:,} -> {last.emigration:,} "
      f"({last.emigration / first.emigration:.1f}x)")
print(f"Total net migration 2006-2025: {yearly.net_migration.sum():,}")

fig, ax = plt.subplots()
ax.bar(yearly.index, yearly.net_migration, color=GREY, alpha=0.35, label="Net migration")
ax.plot(yearly.index, yearly.immigration, color=BLUE, marker="o", lw=2.5, label="Immigration")
ax.plot(yearly.index, yearly.emigration, color=ORANGE, marker="o", lw=2.5, label="Emigration")
ax.axhline(0, color="black", lw=0.8)
ax.yaxis.set_major_formatter(thousands)
ax.set_xticks(yearly.index[::2])
ax.set_title("Immigration vs emigration, the Netherlands 2006-2025")
ax.set_ylabel("People per year")
ax.annotate("2022: war in Ukraine", xy=(2022, 403108), xytext=(2015.5, 380000),
            arrowprops=dict(arrowstyle="->", color="black"))
ax.legend(loc="upper left", frameon=False)
save(fig, "01_immigration_vs_emigration.png")

# ---------------------------------------------------------------------------
# Q2. Years with the highest net migration
# ---------------------------------------------------------------------------
title("Q2. Top 5 years by net migration")
yearly["change_vs_previous_year"] = yearly.immigration.diff().astype("Int64")
print(yearly.sort_values("net_migration", ascending=False)
      .head(5)[["immigration", "net_migration", "change_vs_previous_year"]].to_string())

# ---------------------------------------------------------------------------
# Q3. Top 10 countries of birth (2006-2025 total)
# ---------------------------------------------------------------------------
title("Q3. Top 10 countries of birth of immigrants, 2006-2025")
top10 = (foreign.groupby(["country_of_birth", "continent"])
         [["immigration", "emigration", "net_migration"]].sum()
         .sort_values("immigration", ascending=False).head(10))
print(top10.to_string())

fig, ax = plt.subplots()
plot = top10.reset_index().iloc[::-1]
ax.barh(plot.country_of_birth, plot.immigration,
        color=[CONTINENT_COLOURS[c] for c in plot.continent])
ax.xaxis.set_major_formatter(thousands)
ax.set_title("Top 10 countries of birth of immigrants, 2006-2025 (total)")
ax.set_xlabel("Immigrants (sum of 20 years)")
for name, colour in CONTINENT_COLOURS.items():
    if name in plot.continent.values:
        ax.bar(0, 0, color=colour, label=name)
ax.legend(frameon=False, loc="lower right")
save(fig, "02_top10_countries.png")

# ---------------------------------------------------------------------------
# Q4. Origin by continent over time
# ---------------------------------------------------------------------------
title("Q4. Foreign-born immigrants by continent (share %)")
by_continent = foreign.pivot_table(index="year", columns="continent",
                                   values="immigration", aggfunc="sum")
by_continent = by_continent[list(CONTINENT_COLOURS)]
share = by_continent.div(by_continent.sum(axis=1), axis=0) * 100
print(share.loc[[2006, 2010, 2015, 2020, 2025]].round(1).to_string())

fig, ax = plt.subplots()
ax.stackplot(by_continent.index, by_continent.T.values,
             labels=by_continent.columns,
             colors=[CONTINENT_COLOURS[c] for c in by_continent.columns], alpha=0.85)
ax.yaxis.set_major_formatter(thousands)
ax.set_xticks(by_continent.index[::2])
ax.set_title("Foreign-born immigrants by continent of birth, 2006-2025")
ax.set_ylabel("People per year")
ax.legend(loc="upper left", frameon=False)
save(fig, "03_immigration_by_continent.png")

# ---------------------------------------------------------------------------
# Q5. Biggest origin country each year + how the main origins moved over time
# ---------------------------------------------------------------------------
title("Q5. Biggest country of birth of immigrants, each year")
leader = foreign.loc[foreign.groupby("year")["immigration"].idxmax(),
                     ["year", "country_of_birth", "immigration"]]
print(leader.to_string(index=False))

main_origins = ["Poland", "Syria", "Ukraine", "Turkey", "India", "Romania", "Germany"]
trend = foreign[foreign.country_of_birth.isin(main_origins)].pivot_table(
    index="year", columns="country_of_birth", values="immigration")

fig, ax = plt.subplots()
for country in main_origins:
    ax.plot(trend.index, trend[country], marker="o", ms=3, lw=2, label=country)
ax.set_yscale("log")
ax.yaxis.set_major_formatter(lambda x, _pos: f"{x:,.0f}")
ax.set_xticks(trend.index[::2])
ax.set_title("Immigrants from the main countries of birth (log scale)")
ax.set_ylabel("People per year")
ax.legend(ncol=4, frameon=False, loc="lower right")
save(fig, "04_main_origins_over_time.png")

# ---------------------------------------------------------------------------
# Q6. Fastest growing origins (2006-2010 average vs 2021-2025 average)
# ---------------------------------------------------------------------------
title("Q6. Fastest growing origins (average per year)")
early = foreign[foreign.year.between(2006, 2010)].groupby("country_of_birth").immigration.mean()
late = foreign[foreign.year.between(2021, 2025)].groupby("country_of_birth").immigration.mean()
growth = pd.DataFrame({"avg_2006_2010": early, "avg_2021_2025": late}).dropna()
growth = growth[growth.avg_2021_2025 >= 1000]
growth["increase_per_year"] = growth.avg_2021_2025 - growth.avg_2006_2010
print(growth.sort_values("increase_per_year", ascending=False).head(10).round(0).astype(int).to_string())

# ---------------------------------------------------------------------------
# Q7. Who stays? Emigrants per 100 immigrants (15 largest origins)
# ---------------------------------------------------------------------------
title("Q7. Emigrants per 100 immigrants (15 largest origins, 2006-2025)")
totals = foreign.groupby("country_of_birth")[["immigration", "emigration"]].sum()
totals = totals.sort_values("immigration", ascending=False).head(15)
totals["emigrants_per_100"] = (100 * totals.emigration / totals.immigration).round(1)
print(totals.sort_values("emigrants_per_100").to_string())

fig, ax = plt.subplots()
plot = totals.sort_values("emigrants_per_100")
ax.barh(plot.index, plot.emigrants_per_100, color=BLUE)
ax.set_xlim(0, 100)
ax.set_title("How many leave again? Emigrants per 100 immigrants, 2006-2025")
ax.set_xlabel("Emigrants per 100 immigrants (same country of birth)")
for y, value in enumerate(plot.emigrants_per_100):
    ax.text(value + 1, y, f"{value:.0f}", va="center", fontsize=9)
save(fig, "05_emigrants_per_100_immigrants.png")

# ---------------------------------------------------------------------------
# Q8. People born in the Netherlands: leaving vs coming back
# ---------------------------------------------------------------------------
title("Q8. People born in the Netherlands: returning vs leaving")
dutch = df[df.country_of_birth == "Netherlands"].set_index("year")[
    ["immigration", "emigration", "net_migration"]]
dutch.columns = ["returning", "leaving", "net"]
print(dutch.to_string())
print(f"\nNet loss of Dutch-born residents 2006-2025: {dutch.net.sum():,}")
