# 🚲 Bike Sharing Analytics Dashboard

An interactive dashboard that explores what drives daily bike rentals in Washington D.C., built with Streamlit and Plotly.

**[Live demo]**

![Dashboard preview](assets/dashboard.png)
<!-- Put a full-page screenshot at assets/dashboard.png -->

## Business question

A bike-sharing operator wants to understand **when and why people rent bikes**, so it can plan fleet size, maintenance windows and promotions. This dashboard answers:

1. How has demand changed over time?
2. How do casual riders and registered members behave differently?
3. How strongly do season, weather and temperature affect demand?

## Key findings

| Area | Finding |
|---|---|
| Growth | Total rentals grew **65%** from 2011 (1.24M) to 2012 (2.05M). |
| Seasonality | Fall is the strongest season at ~5,640 rentals/day, more than **2x** Spring (~2,600). Demand peaks from June to September. |
| Rider types | Registered members make up **81%** of rentals. They ride ~**3,980/day on working days** vs ~2,960 on weekends, which points to commuting. |
| Casual riders | Casual rentals more than double on weekends and holidays (~1,370/day vs ~610 on working days), which points to leisure use. |
| Weather | Clear days average ~4,880 rentals; mist/cloudy ~4,040; light rain or snow only ~1,800 (**-63%** vs clear, based on just 21 days). |
| Temperature | Temperature has the strongest relationship with demand (correlation **0.63**). Humidity (-0.10) and wind speed (-0.23) matter much less. |

## Recommendations

- **Weekend and holiday promotions** aimed at casual riders, where the gap between weekend and weekday use is largest.
- **Commuter plans** (monthly passes, partnerships with employers) to deepen the registered base on working days.
- **Schedule maintenance in winter and early spring**, when demand is lowest, so the fleet is fully available from May to October.
- **Weather-aware fleet rebalancing**, since rain days see a sharp drop in rentals.

## Dashboard features

- KPI cards with change versus the previous period of equal length
- Auto-generated key insights that update with the filters
- Daily trend with 7-day moving average, and a 2011 vs 2012 monthly comparison
- Casual vs registered breakdown by day of week and day type
- Seasonal and monthly patterns
- Temperature scatter plot with trend line, plus humidity, wind and weather charts
- Sidebar filters for date range, season and day type

## Methodology notes

- Comparisons use the **average rentals per day**, not totals, because categories contain different numbers of days.
- The weather category *light rain/snow* has only 21 days, so treat it as indicative rather than conclusive.
- Temperature in the dataset is normalized; it is converted back to °C (`temp * 41`) for display.
- Analysis is descriptive. Correlation does not imply causation, and seasons and temperature overlap strongly.

## Dataset

Daily Capital Bikeshare rentals for Washington D.C., 2011-2012 (731 days). Each row holds rental counts (casual, registered, total) with season, weather, temperature, humidity and wind speed. The file used here is `day_df.csv`, which adds three categorical columns (`cat_temp`, `cat_hum`, `cat_wind`).

Original source: [UCI Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset).

## Run locally

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPO.git
cd YOUR-REPO
pip install -r requirements.txt
streamlit run dashboard.py
```

## Project structure

```
├── dashboard.py        # Streamlit app
├── day_df.csv          # Daily dataset
├── requirements.txt    # Dependencies
├── assets/
│   └── dashboard.png   # Screenshot for this README
└── README.md
```

## Tech stack

Python · Pandas · NumPy · Streamlit · Plotly

## Author

**YOUR NAME** · [LinkedIn](https://linkedin.com/in/YOUR-PROFILE) · [GitHub](https://github.com/YOUR-USERNAME)
