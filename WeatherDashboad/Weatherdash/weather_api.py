import requests
from config import API_KEY, BASE_URL

def get_weather(city):
    """Fetch weather information for a city."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        response = requests.get(BASE_URL, params=params)
        data = response.json()
        if response.status_code == 200:
            print("=========>",response,"<=========")
            return {
                "city": data["name"],
                "country": data["sys"]["country"],
                "temperature": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "wind": data["wind"]["speed"],
                "condition": data["weather"][0]["description"]
            }
        else:
            return {"error": data["message"]}
    except Exception as error:
        return {"error": str(error)}