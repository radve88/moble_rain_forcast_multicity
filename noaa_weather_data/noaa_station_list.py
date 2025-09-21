import requests
import pandas as pd

# 🔑 Replace with your NOAA API Token
API_TOKEN = "YOUR_NOAA_API_TOKEN"

BASE_URL = "https://www.ncdc.noaa.gov/cdo-web/api/v2/stations"

# Example: All stations in India
params = {
    "locationid": "FIPS:IN",  # Country code for India
    "datasetid": "ISD",       # Integrated Surface Database (hourly data)
    "limit": 1000             # Max results per call (adjust if needed)
}

headers = {"token": API_TOKEN}
response = requests.get(BASE_URL, headers=headers, params=params)

if response.status_code == 200:
    data = response.json().get("results", [])
    df = pd.DataFrame(data)

    if not df.empty:
        df = df[["id", "name", "latitude", "longitude", "elevation", "mindate", "maxdate"]]
        df.to_csv("noaa_india_stations.csv", index=False)
        print("✅ Saved station list to noaa_india_stations.csv")
    else:
        print("⚠️ No stations found for given params.")
else:
    print("❌ Error fetching stations:", response.status_code, response.text)
