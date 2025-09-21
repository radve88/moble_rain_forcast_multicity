import requests
import pandas as pd

# 🔑 Replace with your NOAA API Token
API_TOKEN = "YOUR_NOAA_API_TOKEN"

# NOAA CDO API base URL
BASE_URL = "https://www.ncdc.noaa.gov/cdo-web/api/v2/data"

# Example: Get Daily Precipitation from GHCN-Daily for Rajkot, India (2020)
params = {
    "datasetid": "GHCND",         # GHCN-Daily dataset
    "locationid": "CITY:IN000012",# Rajkot city ID (you can change to others)
    "datatypeid": "PRCP",         # Precipitation
    "startdate": "2020-01-01",
    "enddate": "2020-12-31",
    "limit": 1000                 # Max per request
}

headers = {"token": API_TOKEN}

response = requests.get(BASE_URL, headers=headers, params=params)

if response.status_code == 200:
    data = response.json().get("results", [])
    df = pd.DataFrame(data)

    # Convert to usable daily format
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df = df.groupby("date")["value"].sum().reset_index()
        df.rename(columns={"value": "precip_tenths_mm"}, inplace=True)

        # NOAA PRCP is in tenths of mm → convert
        df["precip_mm"] = df["precip_tenths_mm"] / 10.0

        # Add rain/no-rain label
        df["rain_label"] = (df["precip_mm"] > 0).astype(int)

        # Save to CSV
        df.to_csv("rajkot_weather_2020.csv", index=False)
        print("✅ Data saved to rajkot_weather_2020.csv")
    else:
        print("⚠️ No data found for given params.")
else:
    print("❌ Error fetching data:", response.status_code, response.text)
