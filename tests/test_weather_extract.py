"""Tests for weather extract helpers. These tests do not call the API."""

import os
import sys
import tempfile
import unittest

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import get_data  # noqa: E402


class WeatherExtractTest(unittest.TestCase):
    def test_build_timeline_url(self):
        url = get_data.build_timeline_url(
            "Boston", "2023-01-04", "2023-01-11", "dummy-key"
        )
        self.assertIn("Boston/2023-01-04/2023-01-11", url)
        self.assertIn("unitGroup=metric", url)
        self.assertIn("include=days", url)
        self.assertIn("contentType=csv", url)
        self.assertIn("key=dummy-key", url)

    def test_write_weather_extracts(self):
        frame = pd.DataFrame(
            {
                "datetime": ["2023-01-04"],
                "tempmin": [1.0],
                "temp": [5.0],
                "tempmax": [9.0],
                "description": ["clear"],
                "icon": ["clear-day"],
            }
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            get_data.write_weather_extracts(frame, tmpdir)
            temperature = pd.read_csv(os.path.join(tmpdir, "temperature.csv"))
            conditions = pd.read_csv(os.path.join(tmpdir, "conditions.csv"))
            raw = pd.read_csv(os.path.join(tmpdir, "raw_data.csv"))
        self.assertEqual(list(temperature.columns[-4:]), ["datetime", "tempmin", "temp", "tempmax"])
        self.assertEqual(list(conditions.columns[-3:]), ["datetime", "description", "icon"])
        self.assertEqual(raw.loc[0, "description"], "clear")

    def test_get_api_key_requires_environment(self):
        previous = os.environ.pop("VISUAL_CROSSING_API_KEY", None)
        try:
            with self.assertRaises(RuntimeError):
                get_data.get_api_key()
        finally:
            if previous is not None:
                os.environ["VISUAL_CROSSING_API_KEY"] = previous


if __name__ == "__main__":
    unittest.main()
