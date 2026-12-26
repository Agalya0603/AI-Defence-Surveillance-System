import os
import requests
import pandas as pd
from dotenv import load_dotenv
from datetime import datetime, timezone


load_dotenv()

NASA_API_KEY = os.getenv("NASA_FIRMS_API_KEY")

NASA_FIRMS_URL = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"


def collect_satellite_data():
    if not NASA_API_KEY:
        raise ValueError("NASA FIRMS API key is missing from .env")

    source = "VIIRS_SNPP_NRT"

    # Demonstration area: Chennai region
    area = "79.5,12.0,81.5,14.5"

    day_range = 1

    url = (
        f"{NASA_FIRMS_URL}/{NASA_API_KEY}/"
        f"{source}/{area}/{day_range}"
    )

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        if "error" in response.text.lower()[:200]:
            raise ValueError("NASA FIRMS returned an error response")

        from io import StringIO
        df = pd.read_csv(StringIO(response.text))

        output_file = "data_collection/nasa_firms_data.csv"
        df.to_csv(output_file, index=False)

        print("NASA FIRMS DATA COLLECTION")
        print("--------------------------")
        print("Source:", source)
        print("Records collected:", len(df))
        print("Retrieved at:", datetime.now(timezone.utc).isoformat())
        print("Saved to:", output_file)

        if not df.empty:
            print("\nFirst 5 records:")
            print(df.head().to_string(index=False))
        else:
            print("\nNo satellite fire detections found in this area.")

        return df

    except requests.RequestException as error:
        print("NASA API connection failed:", error)
        return None


if __name__ == "__main__":
    collect_satellite_data()
