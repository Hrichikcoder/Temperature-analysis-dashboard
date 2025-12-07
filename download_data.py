import requests
import pandas as pd
import os

# Create data folder if not exists
os.makedirs("data", exist_ok=True)

# Coordinates for each state (approx geographic center)
STATE_COORDS = {
    "washington": (47.5, -120.5),
    "massachusetts": (42.3, -71.8),
    "texas": (31.0, -99.9),
    "illinois": (40.0, -89.0),
    "wisconsin": (44.5, -89.5)
}

# Date range: last 10 years (2014–2024)
START_DATE = "2014-01-01"
END_DATE   = "2024-01-01"

def download_state(state, lat, lon):
    print(f"Downloading {state}...")

    url = (
        "https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={lat}&longitude={lon}"
        f"&start_date={START_DATE}&end_date={END_DATE}"
        "&daily=temperature_2m_mean"
        "&timezone=America%2FChicago"
    )

    r = requests.get(url).json()

    df = pd.DataFrame({
        "date": r["daily"]["time"],
        "temperature": r["daily"]["temperature_2m_mean"]
    })

    path = f"data/{state}.csv"
    df.to_csv(path, index=False)
    print(f"Saved: {path}")

# Download all 5 states
for state, (lat, lon) in STATE_COORDS.items():
    download_state(state, lat, lon)

print("\nAll CSV files downloaded successfully!")
