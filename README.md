# Weather Prediction Using AI & Machine Learning

A Django weather application that retrieves current conditions from the OpenWeatherMap API and combines them with a historical CSV dataset to estimate rain classification and short-step temperature/humidity trends.

## Features

- Current weather lookup by city using OpenWeatherMap.
- Historical weather data loaded from `weather_data.csv` using a project-relative path.
- Random Forest classification for the `RainTomorrow` label.
- Random Forest regression for sequential temperature and humidity estimates.
- Responsive weather page with static CSS, JavaScript, and image assets.

## Technology

Python, Django, pandas, NumPy, scikit-learn, requests, HTML, CSS, JavaScript, and OpenWeatherMap.

## Run locally (Windows PowerShell)

1. Install Python 3.12 and open this repository in VS Code.
2. Create and activate a virtual environment:

   ```powershell
   py -3.12 -m venv myenv
   .\myenv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Set your environment variables in the current PowerShell session:

   ```powershell
   $env:OPENWEATHER_API_KEY="YOUR_NEW_OPENWEATHERMAP_KEY"
   $env:SECRET_KEY="YOUR_LOCAL_DJANGO_SECRET_KEY"
   $env:DEBUG="True"
   ```

5. Move into the Django project directory and run checks:

   ```powershell
   cd .\Weather_Project
   python manage.py check
   python manage.py test
   python manage.py runserver
   ```

6. Open `http://127.0.0.1:8000/` and search for a city.

Do not commit a real API key or `.env` file. The old API key previously present in the original source should be revoked; use a newly generated key.

## Deploy on Render

Create a **Python** web service connected to this GitHub repository. You can use the included `render.yaml` Blueprint, or configure the service manually with a blank Root Directory and these commands:

- **Build Command:** `cd Weather_Project && bash ../build.sh`
- **Start Command:** `cd Weather_Project && gunicorn Weather_Project.wsgi:application`

Set these environment variables in Render:

- `OPENWEATHER_API_KEY`: your newly generated OpenWeatherMap API key
- `SECRET_KEY`: a new, long, random Django secret
- `DEBUG`: `False`
- `ALLOWED_HOSTS`: your Render hostname, without `https://` (for example `your-service.onrender.com`)
- `CSRF_TRUSTED_ORIGINS`: your full Render URL (for example `https://your-service.onrender.com`)

The historical CSV file must remain in the repository root. The app reads it using a path relative to `views.py`, so it does not depend on a developer-specific Windows path.

## Notes about the model

The rain classifier is trained from the included historical dataset when a city is submitted. The five temperature and humidity values are recursive one-step estimates based on the order of rows in the CSV. They are experimental estimates, not a meteorological-grade hourly forecast. The dataset is small (366 rows), so results should be treated as a demonstration of ML integration rather than operational weather guidance.
