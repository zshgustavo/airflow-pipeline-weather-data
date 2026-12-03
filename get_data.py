import os
from datetime import datetime, timedelta
from os.path import join

import pandas as pd

DEFAULT_OUTPUT_DIR = "data"
DEFAULT_CITY = "Boston"


def get_api_key():
    api_key = os.environ.get("VISUAL_CROSSING_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set the VISUAL_CROSSING_API_KEY environment variable "
            "with your Visual Crossing weather API key."
        )
    return api_key


def get_output_dir():
    return os.environ.get("WEATHER_DATA_DIR", DEFAULT_OUTPUT_DIR)


def build_timeline_url(city, date_init, date_final, api_key):
    """Return the Visual Crossing timeline CSV URL for a city and date range."""
    return join(
        "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/",
        (
            f"{city}/{date_init}/{date_final}"
            f"?unitGroup=metric&include=days&key={api_key}&contentType=csv"
        ),
    )


def write_weather_extracts(frame, file_path):
    """Write the raw, temperature, and conditions CSV files under file_path."""
    os.makedirs(file_path, exist_ok=True)
    frame.to_csv(join(file_path, "raw_data.csv"))
    frame[["datetime", "tempmin", "temp", "tempmax"]].to_csv(
        join(file_path, "temperature.csv")
    )
    frame[["datetime", "description", "icon"]].to_csv(
        join(file_path, "conditions.csv")
    )


def fetch_weather_data(city=DEFAULT_CITY, date_init=None, date_final=None, api_key=None):
    date_init = date_init or datetime.today().strftime("%Y-%m-%d")
    date_final = date_final or (datetime.today() + timedelta(days=7)).strftime("%Y-%m-%d")
    api_key = api_key or get_api_key()
    url = build_timeline_url(city, date_init, date_final, api_key)
    return pd.read_csv(url)


if __name__ == "__main__":
    date_init = datetime.today().strftime("%Y-%m-%d")
    weather = fetch_weather_data(date_init=date_init)
    print(weather.head(100))
    file_path = join(get_output_dir(), f"week={date_init}")
    write_weather_extracts(weather, file_path)
