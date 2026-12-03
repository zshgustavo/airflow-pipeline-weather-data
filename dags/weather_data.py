import os
from os.path import join

import pandas as pd
import pendulum
from airflow import DAG
from airflow.macros import ds_add
from airflow.operators.bash_operator import BashOperator
from airflow.operators.python_operator import PythonOperator

DEFAULT_OUTPUT_DIR = "data"


def get_output_dir():
    return os.environ.get("WEATHER_DATA_DIR", DEFAULT_OUTPUT_DIR)


def get_api_key():
    api_key = os.environ.get("VISUAL_CROSSING_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set the VISUAL_CROSSING_API_KEY environment variable "
            "with your Visual Crossing weather API key."
        )
    return api_key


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


with DAG(
    "weather_data",
    start_date=pendulum.datetime(2023, 1, 4, tz="UTC"),
    schedule_interval="0 0 * * 1",  # monday
) as dag:

    task_one = BashOperator(
        task_id="create_new_folder",
        bash_command=(
            'mkdir -p "${WEATHER_DATA_DIR:-data}/week='
            '{{ data_interval_end.strftime("%Y-%m-%d") }}"'
        ),
    )

    def get_raw_data(data_interval_end):
        city = "Boston"
        api_key = get_api_key()
        url = build_timeline_url(
            city,
            data_interval_end,
            ds_add(data_interval_end, 7),
            api_key,
        )
        get_data_from_api = pd.read_csv(url)
        file_path = join(get_output_dir(), f"week={data_interval_end}")
        write_weather_extracts(get_data_from_api, file_path)

    task_two = PythonOperator(
        task_id="get_raw_data",
        python_callable=get_raw_data,
        op_kwargs={
            "data_interval_end": '{{ data_interval_end.strftime("%Y-%m-%d") }}'
        },
    )

    task_one >> task_two
