import requests
import pandas as pd

# 🔑 Replace with your NOAA API Token
API_TOKEN = "YOUR_NOAA_API_TOKEN"

BASE_URL = "https://www.ncdc.noaa.gov/cdo-web/api/v2/data"

# Example: Hourly Precipitation for Rajkot Airport station (if available in ISD)
params = {
    "datasetid": "ISD",           # Integrated Surface Database = hourly obs
    "stationid": "GHCND:IN000012",# Example station code (you can list others)
    "datatypeid": "PRCP",         # Precipitation
    "startdate": "2020-06-01",
    "enddate": "2020-06-07",
    "limit": 1000
}

headers = {"token": API_TOKEN}
response = requests.get(BASE_URL, headers=headers, params=params)

if response.status_code == 200:
    data = response.json().get("results", [])
    df = pd.DataFrame(data)

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df = df.groupby("date")["value"].sum().reset_index()
        df.rename(columns={"value": "precip_tenths_mm"}, inplace=True)

        # Convert tenths of mm → mm
        df["precip_mm"] = df["precip_tenths_mm"] / 10.0

        # Binary label: 1 = rain, 0 = no rain
        df["rain_label"] = (df["precip_mm"] > 0).astype(int)

        df.to_csv("rajkot_weather_hourly.csv", index=False)
        print("✅ Data saved to rajkot_weather_hourly.csv")
    else:
        print("⚠️ No hourly data found for given params.")
else:
    print("❌ Error fetching data:", response.status_code, response.text)
