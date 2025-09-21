import requests
import pandas as pd
import os

CITIES = {
    "rajkot": {"lat": 22.3039, "lon": 70.8022},
    "mumbai": {"lat": 19.0760, "lon": 72.8777},
    "delhi": {"lat": 28.7041, "lon": 77.1025},
    "ahmedabad": {"lat": 23.0225, "lon": 72.5714},
}

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

def download_city_weather(city, lat, lon):
    print(f"\n📥 Downloading data for {city}...")

    url = (
        "https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={lat}&longitude={lon}"
        "&start_date=2024-01-01&end_date=2024-12-31"
        "&hourly=temperature_2m,relative_humidity_2m,surface_pressure,cloudcover,windspeed_10m,precipitation"
    )

    response = requests.get(url)
    data = response.json()

    if "hourly" not in data:
        print(f"⚠️ No data for {city}: {data}")
        return

    df = pd.DataFrame({
        "temp": data["hourly"]["temperature_2m"],
        "humidity": data["hourly"]["relative_humidity_2m"],
        "pressure": data["hourly"]["surface_pressure"],
        "wind": data["hourly"]["windspeed_10m"],
        "cloud": data["hourly"]["cloudcover"],
        # Label: rain if precipitation > 0
        "rain": [1 if p > 0 else 0 for p in data["hourly"]["precipitation"]]
    })

    out_path = os.path.join(DATA_DIR, f"{city}_weather.csv")
    df.to_csv(out_path, index=False)
    print(f"💾 Saved {out_path} ({len(df)} rows)")

if __name__ == "__main__":
    for city, coords in CITIES.items():
        download_city_weather(city, coords["lat"], coords["lon"])
