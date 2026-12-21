"""Views and lightweight ML helpers for the weather forecasting app."""

import os
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytz
import requests
from django.shortcuts import render
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

BASE_URL = "https://api.openweathermap.org/data/2.5"
API_KEY = os.environ.get("OPENWEATHER_API_KEY", "").strip()
DATASET_PATH = Path(__file__).resolve().parents[2] / "weather_data.csv"
FEATURE_COLUMNS = [
    "MinTemp",
    "MaxTemp",
    "WindGustDir",
    "WindGustSpeed",
    "Humidity",
    "Pressure",
    "Temp",
]


class WeatherServiceError(Exception):
    """Raised when current weather cannot be retrieved."""


def get_current_weather(city):
    """Fetch current weather and normalize the fields used by the page."""
    if not API_KEY:
        raise WeatherServiceError(
            "Weather API key is not configured. Add OPENWEATHER_API_KEY."
        )

    try:
        response = requests.get(
            f"{BASE_URL}/weather",
            params={"q": city, "appid": API_KEY, "units": "metric"},
            timeout=12,
        )
        data = response.json()
    except requests.RequestException as exc:
        raise WeatherServiceError(
            "Weather service is temporarily unavailable. Please try again."
        ) from exc

    if response.status_code == 404:
        raise WeatherServiceError(
            "City not found. Please enter a valid city name."
        )
    if response.status_code == 401:
        raise WeatherServiceError(
            "Invalid weather API key. Please check your configuration."
        )
    if not response.ok:
        raise WeatherServiceError(
            "Unable to retrieve weather information right now."
        )

    try:
        main = data["main"]
        weather = data["weather"][0]
        wind = data.get("wind", {})
        return {
            "city": data["name"],
            "current_temp": round(main["temp"]),
            "feels_like": round(main["feels_like"]),
            "temp_min": round(main["temp_min"]),
            "temp_max": round(main["temp_max"]),
            "humidity": round(main["humidity"]),
            "description": weather["description"].title(),
            "country": data.get("sys", {}).get("country", ""),
            "wind_gust_dir": wind.get("deg", 0),
            "pressure": main["pressure"],
            "wind_gust_speed": wind.get("speed", 0),
            "clouds": data.get("clouds", {}).get("all", 0),
            "visibility": data.get("visibility", 0) / 1000,
        }
    except (KeyError, IndexError, TypeError) as exc:
        raise WeatherServiceError(
            "The weather service returned an unexpected response."
        ) from exc


def read_historical_data(filename=DATASET_PATH):
    """Load and validate the historical dataset without mutating its source."""
    if not Path(filename).is_file():
        raise FileNotFoundError(f"Historical dataset not found: {filename}")

    data = pd.read_csv(filename)
    missing = set(FEATURE_COLUMNS + ["RainTomorrow"]) - set(data.columns)
    if missing:
        missing_columns = ", ".join(sorted(missing))
        raise ValueError(
            "Dataset is missing required columns: " + missing_columns
        )

    data = data[FEATURE_COLUMNS + ["RainTomorrow"]].copy()
    data = data.dropna().drop_duplicates()
    if len(data) < 10:
        raise ValueError(
            "The historical dataset does not contain enough valid rows."
        )

    data["WindGustDir"] = (
        data["WindGustDir"].astype(str).str.strip().str.upper()
    )
    data["RainTomorrow"] = data["RainTomorrow"].astype(str).str.strip()
    return data.reset_index(drop=True)


def prepare_data(data):
    """Encode wind direction and rain labels using independent encoders."""
    prepared = data.copy()
    wind_encoder = LabelEncoder()
    rain_encoder = LabelEncoder()
    prepared["WindGustDir"] = wind_encoder.fit_transform(
        prepared["WindGustDir"].astype(str)
    )
    prepared["RainTomorrow"] = rain_encoder.fit_transform(
        prepared["RainTomorrow"].astype(str)
    )
    return (
        prepared[FEATURE_COLUMNS],
        prepared["RainTomorrow"],
        wind_encoder,
        rain_encoder,
    )


def train_rain_model(features, target):
    """Train the rain classifier."""
    if target.nunique() < 2:
        raise ValueError(
            "RainTomorrow must contain at least two different labels."
        )

    x_train, _x_test, y_train, _y_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )
    model = RandomForestClassifier(
        n_estimators=100, random_state=42, class_weight="balanced"
    )
    model.fit(x_train, y_train)
    return model


def prepare_regression_data(data, feature):
    """Create one-step pairs for the existing regression approach."""
    values = pd.to_numeric(data[feature], errors="coerce").dropna().to_numpy()
    if len(values) < 3:
        raise ValueError(f"Not enough valid historical values for {feature}.")
    x = values[:-1].reshape(-1, 1)
    y = values[1:]
    return x, y


def train_regression_model(features, target):
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    return model.fit(features, target)


def predict_future(model, current_value, steps=5):
    """Recursively estimate the next values from the last predicted value."""
    predictions = []
    value = float(current_value)
    for _ in range(steps):
        value = float(model.predict(np.array([[value]], dtype=float))[0])
        predictions.append(value)
    return predictions


def _compass_direction(degrees):
    directions = [
        "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
    ]
    index = int((float(degrees) % 360 + 11.25) // 22.5) % 16
    return directions[index]


def weather_view(request):
    if request.method != "POST":
        return render(request, "weather.html")

    city = (request.POST.get("city") or "").strip()
    if not city:
        return render(
            request,
            "weather.html",
            {"error": "Please enter a city name."},
        )

    try:
        current_weather = get_current_weather(city)
        historical_data = read_historical_data()
        x, y, wind_encoder, rain_encoder = prepare_data(historical_data)
        rain_model = train_rain_model(x, y)

        direction = _compass_direction(current_weather["wind_gust_dir"])
        if direction not in wind_encoder.classes_:
            direction = str(wind_encoder.classes_[0])
        encoded_direction = int(wind_encoder.transform([direction])[0])

        current_features = pd.DataFrame(
            [{
                "MinTemp": current_weather["temp_min"],
                "MaxTemp": current_weather["temp_max"],
                "WindGustDir": encoded_direction,
                "WindGustSpeed": current_weather["wind_gust_speed"],
                "Humidity": current_weather["humidity"],
                "Pressure": current_weather["pressure"],
                "Temp": current_weather["current_temp"],
            }],
            columns=FEATURE_COLUMNS,
        )
        rain_label = rain_encoder.inverse_transform(
            rain_model.predict(current_features).astype(int)
        )[0]

        x_temp, y_temp = prepare_regression_data(historical_data, "Temp")
        x_humidity, y_humidity = prepare_regression_data(
            historical_data, "Humidity"
        )
        temp_model = train_regression_model(x_temp, y_temp)
        humidity_model = train_regression_model(x_humidity, y_humidity)
        future_temp = predict_future(
            temp_model, current_weather["current_temp"]
        )
        future_humidity = predict_future(
            humidity_model, current_weather["humidity"]
        )

        timezone = pytz.timezone("Asia/Kolkata")
        now = datetime.now(timezone)
        next_hour = (now + timedelta(hours=1)).replace(
            minute=0, second=0, microsecond=0
        )
        future_times = [
            (next_hour + timedelta(hours=step)).strftime("%H:00")
            for step in range(5)
        ]

        context = {
            "location": city,
            "city": current_weather["city"],
            "country": current_weather["country"],
            "current_temp": current_weather["current_temp"],
            "MinTemp": current_weather["temp_min"],
            "MaxTemp": current_weather["temp_max"],
            "feels_like": current_weather["feels_like"],
            "humidity": current_weather["humidity"],
            "clouds": current_weather["clouds"],
            "description": current_weather["description"],
            "time": now.strftime("%I:%M %p"),
            "date": now.strftime("%B %d, %Y"),
            "wind": round(current_weather["wind_gust_speed"] * 3.6, 1),
            "pressure": current_weather["pressure"],
            "visibility": current_weather["visibility"],
            "rain_prediction": rain_label,
        }
        for index, (hour, temperature, humidity) in enumerate(
            zip(future_times, future_temp, future_humidity), start=1
        ):
            context[f"time{index}"] = hour
            context[f"temp{index}"] = round(temperature, 1)
            context[f"hum{index}"] = round(humidity, 1)

        return render(request, "weather.html", context)

    except WeatherServiceError as exc:
        message = str(exc)
    except FileNotFoundError:
        message = "The historical weather dataset is missing from the project."
    except (ValueError, KeyError, TypeError) as exc:
        message = f"Unable to generate the forecast: {exc}"

    return render(
        request, "weather.html", {"location": city, "error": message}
    )
