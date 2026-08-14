# Weather Dashboard — How to Use

A Tkinter desktop app that shows live weather for any city using the
OpenWeatherMap API.

## Requirements

- Python 3.8+
- Tkinter (bundled with Python on Windows/macOS)
- An OpenWeatherMap API key (free)

> Linux: if Tkinter is missing — `sudo apt install python3-tk`

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Libraries: `requests`, `python-dotenv`

## 2. Configure Your API Key

Open the `.env` file (in this folder) and set your key:

```
WEATHER_API_KEY="your_openweathermap_api_key"
```

Get a free key at: <https://home.openweathermap.org/users/sign_up>

> The `.env` file contains a sample key. Replace it with your own if it stops
> working.

## 3. Run the App

```bash
python main.py
```

## 4. How to Use

1. Type a city name in the search box (e.g. `Nairobi`, `London`, `Tokyo`)
2. Click **Search** (or press Enter)
3. The app displays:

   - City & country
   - Temperature (°C)
   - Weather condition
   - Humidity
   - Wind speed

## 5. Troubleshooting

| Problem                       | Fix                                                    |
| ----------------------------- | ------------------------------------------------------ |
| `error: Invalid API key`      | Fix the key in `.env` (and restart the app)            |
| "Enter city name" warning     | Type a city before clicking Search                     |
| No internet                  | The app needs an internet connection to call the API   |
| Wrong temperature units      | Update the `units` parameter in `weather_api.py`       |
