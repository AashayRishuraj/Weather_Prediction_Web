# Weather Prediction Using AI & Machine Learning



\<p align="center">
&#x20; A Django-based weather application integrating real-time weather data with Machine Learning to estimate rainfall classification and short-term temperature and humidity trends.
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.12-blue?logo=python](https://img.shields.io/badge/Python-3.12-blue?logo=python)" alt="Python 3.12"/>
&#x20; \<img src="[https://img.shields.io/badge/Django-5.1-green?logo=django](https://img.shields.io/badge/Django-5.1-green?logo=django)" alt="Django 5.1"/>
&#x20; \<img src="[https://img.shields.io/badge/Machine%20Learning-Random%20Forest-orange](https://img.shields.io/badge/Machine%20Learning-Random%20Forest-orange)" alt="Random Forest"/>
&#x20; \<img src="[https://img.shields.io/badge/API-OpenWeatherMap-orange](https://img.shields.io/badge/API-OpenWeatherMap-orange)" alt="OpenWeatherMap"/>
\</p>

---

## Overview

Weather Prediction is a web application developed using Django that combines real-time weather information from the OpenWeatherMap API with historical weather data and Machine Learning models.

Users can search for a city to retrieve its current weather conditions and view experimental rainfall classification and short-step temperature and humidity estimates.

The application demonstrates the integration of web development, API consumption, data processing, and Machine Learning in a single project.

## Features

- **Real-Time Weather:** Retrieve current weather conditions by city using OpenWeatherMap.
- **Rain Prediction:** Random Forest classification to estimate the `RainTomorrow` label.
- **Temperature Estimation:** Random Forest regression for sequential temperature estimates.
- **Humidity Estimation:** Random Forest regression for sequential humidity estimates.
- **Historical Data Integration:** Load and process weather records from a CSV dataset.
- **Interactive Dashboard:** Display weather information and trends through a Django-powered interface.
- **Responsive Interface:** HTML, CSS and JavaScript-based frontend with weather-related visual assets.

## Application Preview

\<!-- Add your own dashboard screenshots here after uploading them to the repository. -->

## Technology Stack

| Category             | Technologies                                      |
| -------------------- | ------------------------------------------------- |
| Programming Language | Python                                            |
| Backend Framework    | Django                                            |
| Data Processing      | pandas, NumPy                                     |
| Machine Learning     | scikit-learn                                      |
| ML Algorithms        | Random Forest Classifier, Random Forest Regressor |
| API Integration      | OpenWeatherMap API, requests                      |
| Frontend             | HTML, CSS, JavaScript                             |
| Deployment           | Render, Gunicorn, WhiteNoise                      |
| Dataset              | Historical weather CSV                            |

## Machine Learning Approach

### 1. Rainfall Classification

A Random Forest Classifier is trained using historical weather features to estimate the `RainTomorrow` classification.

### 2. Temperature Estimation

A Random Forest Regressor estimates sequential temperature values using historical observations.

### 3. Humidity Estimation

A separate Random Forest Regression approach estimates sequential humidity values.

### Dataset

- File: `weather_data.csv`
- Records: 366 rows
- Format: CSV

The dataset is loaded through a project-relative path rather than a machine-specific Windows directory.

## Project Structure

```text
Weather_Prediction_Web/
│
├── Weather_Project/
│   ├── Weather_Project/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   │
│   ├── forecast/
│   │   ├── migrations/
│   │   ├── static/
│   │   │   ├── css/
│   │   │   ├── js/
│   │   │   └── img/
│   │   ├── templates/
│   │   │   └── weather.html
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── tests.py
│   │
│   └── manage.py
│
├── assets/
│   └── weather-prediction-readme-banner.png
│
├── weather_data.csv
├── requirements.txt
├── render.yaml
├── build.sh
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Local Setup

### Prerequisites

- Python 3.12
- Git
- OpenWeatherMap API key

### 1. Clone the repository

```bash
git clone https://github.com/AashayRishuraj/Weather_Prediction_Web.git
cd Weather_Prediction_Web
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.12 -m venv myenv
.\myenv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

```powershell
$env:OPENWEATHER_API_KEY="YOUR_OPENWEATHERMAP_API_KEY"
$env:SECRET_KEY="YOUR_LOCAL_DJANGO_SECRET_KEY"
$env:DEBUG="True"
```

Never commit actual API keys or secret values to GitHub.

### 5. Run the Django application

```powershell
cd Weather_Project

python manage.py check
python manage.py test
python manage.py migrate
python manage.py runserver
```

### 6. Open the application

Visit:

```text
http://127.0.0.1:8000/
```

Search for a city to explore its weather information.

## Deployment on Render

This repository includes a `render.yaml` Blueprint and `build.sh` deployment script.

### Deployment steps

1. Sign in to [Render](https://render.com/).
2. Create a new Blueprint.
3. Connect the `Weather_Prediction_Web` GitHub repository.
4. Review the detected service configuration.
5. Configure the required environment variables.
6. Apply the Blueprint and monitor the deployment logs.

### Environment Variables

| Variable               | Configuration                              |
| ---------------------- | ------------------------------------------ |
| `OPENWEATHER_API_KEY`  | Your OpenWeatherMap API key                |
| `SECRET_KEY`           | A secure, randomly generated Django secret |
| `DEBUG`                | `False`                                    |
| `ALLOWED_HOSTS`        | Your Render hostname                       |
| `CSRF_TRUSTED_ORIGINS` | Your full HTTPS Render URL                 |

Refer to `render.yaml` for the deployment configuration.

## Testing

The application includes Django automated tests.

Run:

```powershell
python manage.py test
```

The current local verification completed successfully with **6 tests passing**.

Additional checks:

```powershell
python manage.py check
python manage.py collectstatic --noinput
```

## Model Limitations

This project is an educational demonstration of Machine Learning integration with a Django web application.

- The rain classifier is trained using the included historical dataset when a city is submitted.
- The temperature and humidity outputs are recursive one-step estimates based on the order of records in the CSV.
- The dataset contains only 366 rows.
- The estimated values are not meteorological-grade forecasts and should not be used for operational weather decisions.

## Author

**Aashay Rishuraj**

- GitHub: [@AashayRishuraj](https://github.com/AashayRishuraj)
- LinkedIn: [Aashay Rishuraj](https://www.linkedin.com/in/aashay-rishuraj)

---

\<p align="center">   If you find this project interesting, consider giving the repository a ⭐. \</p>
