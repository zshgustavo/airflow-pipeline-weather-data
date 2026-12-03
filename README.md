# Weather Data Project

Airflow pipeline that downloads a 7-day weather forecast for Boston, MA, from the Visual Crossing API and writes three CSV extracts:

- `raw_data.csv` — the full daily forecast returned by the API
- `temperature.csv` — `datetime`, `tempmin`, `temp`, and `tempmax`
- `conditions.csv` — `datetime`, `description`, and `icon`

The scheduled DAG (`dags/weather_data.py`) runs weekly on Monday at 00:00 UTC (`0 0 * * 1`). `dags/first_dag_test.py` is a smaller DAG used to practice task dependencies and a `mkdir` task. `get_data.py` runs the same extract outside Airflow, for example while exploring the API.

The project was developed with Apache Airflow 2.3.2 and Python 3.9 on Ubuntu.

## Requirements

- Python 3.9+
- Apache Airflow 2.3.2 (or a compatible 2.x release)
- `pandas`
- A Visual Crossing weather API key

```bash
pip install "apache-airflow==2.3.2" pandas pendulum
```

## Configuration

The API key is read from the `VISUAL_CROSSING_API_KEY` environment variable. Do not hard-code the key in the repository.

Output files are written under `WEATHER_DATA_DIR` (default: `data/` in the current working directory), in a folder named `week=<YYYY-MM-DD>`.

```bash
export VISUAL_CROSSING_API_KEY="your-visual-crossing-key"
export WEATHER_DATA_DIR="$PWD/data"
```

If you previously used a machine-local folder such as `/home/<user>/Documents/airflowpipeline`, point `WEATHER_DATA_DIR` at that path to keep the old layout.

## How to run

Fetch the next 7 days without Airflow:

```bash
export VISUAL_CROSSING_API_KEY="your-visual-crossing-key"
python get_data.py
```

Or copy `dags/` into your Airflow `dags` folder, set the same environment variables on the scheduler and worker, and enable the `weather_data` DAG.

## Tests

```bash
python -m unittest tests/test_weather_extract.py
```

These tests cover URL building and CSV extracts. They do not call the Visual Crossing API.
