from unittest.mock import patch

from django.test import TestCase

from . import views


class WeatherViewTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Weather Forecast")

    def test_empty_city_shows_validation_message(self):
        response = self.client.post("/", {"city": "   "})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a city name.")

    @patch("forecast.views.get_current_weather")
    def test_weather_service_error_is_shown_on_page(self, get_weather):
        get_weather.side_effect = views.WeatherServiceError(
            "Test weather error"
        )
        response = self.client.post("/", {"city": "Patna"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test weather error")


class WeatherModelHelperTests(TestCase):
    def test_historical_dataset_is_readable(self):
        data = views.read_historical_data()
        self.assertGreater(len(data), 10)
        expected = set(views.FEATURE_COLUMNS + ["RainTomorrow"])
        self.assertEqual(expected, set(data.columns))

    def test_wind_and_rain_encoders_are_separate(self):
        data = views.read_historical_data()
        features, target, wind_encoder, rain_encoder = views.prepare_data(data)
        self.assertEqual(list(features.columns), views.FEATURE_COLUMNS)
        self.assertGreaterEqual(len(wind_encoder.classes_), 1)
        self.assertGreaterEqual(len(rain_encoder.classes_), 2)
        expected_labels = set(range(len(rain_encoder.classes_)))
        self.assertEqual(set(target.unique()), expected_labels)

    def test_compass_direction_wraps_at_north(self):
        self.assertEqual(views._compass_direction(0), "N")
        self.assertEqual(views._compass_direction(359), "N")
        self.assertEqual(views._compass_direction(90), "E")
