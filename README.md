# PM2.5 Air Quality Visualizer

Fetches real-time atmospheric pollution data from the [OpenAQ](https://openaq.org/) open-access API and visualizes PM2.5 concentrations with WHO guideline reference and AQI level breakdown.

## Why I built this

Unmanned aerial vehicles like balloon-lifted hybrid UAVs are being developed to fill the gap between ground stations and satellites for atmospheric monitoring — measuring fine particulate matter (PM2.5), NOx, SOx at altitudes where neither can reach effectively. This project is my way of working directly with the kind of data those systems collect.

## Output

- Time-series plot of PM2.5 readings
- AQI level indicator (Good → Hazardous) with your city's average marked
- WHO annual guideline reference line (15 μg/m³)
- Chart exported as PNG

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Default: Gwangju, South Korea
python main.py

# Custom city and country code
python main.py Seoul KR
python main.py Dhaka BD
python main.py London GB
```

## Data Source

[OpenAQ](https://openaq.org/) — open-access, real-time air quality data aggregated from government monitoring stations worldwide. No API key required.

## Tech

- `requests` — API calls
- `pandas` — data handling
- `matplotlib` — visualization
