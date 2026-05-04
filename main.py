"""
PM2.5 Air Quality Visualizer
Fetches real atmospheric pollution data from OpenAQ (open-access public API)
and visualizes it with AQI level breakdown.
"""

import requests
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import pandas as pd
import sys


AQI_BANDS = [
    (0,     12,    "#00e400", "Good"),
    (12,    35.4,  "#ffff00", "Moderate"),
    (35.4,  55.4,  "#ff7e00", "Unhealthy (Sensitive)"),
    (55.4,  150.4, "#ff0000", "Unhealthy"),
    (150.4, 250.4, "#8f3f97", "Very Unhealthy"),
    (250.4, 1e9,   "#7e0023", "Hazardous"),
]


def get_aqi_label(value):
    for lo, hi, color, label in AQI_BANDS:
        if lo <= value < hi:
            return label, color
    return "Hazardous", "#7e0023"


def fetch_pm25(city="Gwangju", country="KR", limit=200):
    url = "https://api.openaq.org/v2/measurements"
    params = {
        "city": city,
        "country": country,
        "parameter": "pm25",
        "limit": limit,
        "sort": "asc",
        "order_by": "datetime",
    }
    print(f"Fetching PM2.5 data for {city}, {country}...")
    try:
        resp = requests.get(url, params=params, headers={"accept": "application/json"}, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        return None

    results = resp.json().get("results", [])
    if not results:
        print(f"No PM2.5 data found for {city}. Try a different city.")
        return None

    records = []
    for r in results:
        try:
            dt = datetime.fromisoformat(r["date"]["local"].replace("Z", "+00:00"))
            records.append({
                "datetime": dt,
                "pm25": float(r["value"]),
                "location": r.get("location", "Unknown"),
            })
        except (KeyError, ValueError):
            continue

    df = pd.DataFrame(records)
    df = df[df["pm25"] >= 0].sort_values("datetime").reset_index(drop=True)
    return df if not df.empty else None


def plot(df, city="Gwangju"):
    avg = df["pm25"].mean()
    peak = df["pm25"].max()
    aqi_label, aqi_color = get_aqi_label(avg)

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 8), gridspec_kw={"height_ratios": [3, 1]}
    )
    fig.suptitle(f"PM2.5 Atmospheric Pollution — {city}", fontsize=15, fontweight="bold")

    # Time series
    ax1.plot(df["datetime"], df["pm25"], color="#c0392b", linewidth=1.5, alpha=0.85, label="PM2.5 (μg/m³)")
    ax1.fill_between(df["datetime"], df["pm25"], alpha=0.15, color="#c0392b")
    ax1.axhline(y=15, color="#2c3e50", linestyle="--", linewidth=1.2, label="WHO Guideline — 15 μg/m³")
    ax1.set_ylabel("PM2.5 (μg/m³)", fontsize=11)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax1.xaxis.set_major_locator(mdates.AutoDateLocator())
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=30, ha="right")
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)
    ax1.set_facecolor("#fafafa")

    # AQI band bar
    band_ranges = [12, 23.4, 20, 94.8]
    band_colors = ["#00e400", "#ffff00", "#ff7e00", "#ff0000"]
    band_labels = ["Good\n0–12", "Moderate\n12–35", "Sens.\n35–55", "Unhealthy\n55–150"]
    left = 0
    for width, color, label in zip(band_ranges, band_colors, band_labels):
        ax2.barh(0, width, left=left, color=color, edgecolor="white", height=0.5)
        ax2.text(left + width / 2, 0, label, ha="center", va="center", fontsize=8, fontweight="bold")
        left += width
    ax2.axvline(x=min(avg, 150), color="#2c3e50", linewidth=2.5,
                label=f"Avg: {avg:.1f} μg/m³  →  {aqi_label}")
    ax2.set_xlim(0, 150)
    ax2.set_yticks([])
    ax2.set_xlabel("PM2.5 Concentration (μg/m³)", fontsize=10)
    ax2.legend(fontsize=9, loc="upper right")

    plt.tight_layout()
    output = f"pm25_{city.lower().replace(' ', '_')}.png"
    plt.savefig(output, dpi=150, bbox_inches="tight")

    print(f"\n--- Results for {city} ---")
    print(f"  Measurements : {len(df)}")
    print(f"  Average PM2.5: {avg:.2f} μg/m³  →  {aqi_label}")
    print(f"  Peak PM2.5   : {peak:.2f} μg/m³")
    print(f"  Chart saved  : {output}")
    plt.show()


if __name__ == "__main__":
    city    = sys.argv[1] if len(sys.argv) > 1 else "Gwangju"
    country = sys.argv[2] if len(sys.argv) > 2 else "KR"
    df = fetch_pm25(city=city, country=country)
    if df is not None:
        plot(df, city=city)
