import tkinter as tk
from tkinter import messagebox
from weather_api import get_weather

def search_weather():
    city = city_entry.get()
    if city == "":
        messagebox.showwarning("Warning", "Enter city name")
        return
    weather = get_weather(city)
    if "error" in weather:
        messagebox.showerror("Error", weather["error"])
        return
    result_label.config(text=f"""
City: {weather['city']}
Country: {weather['country']}
Temperature: {weather['temperature']} °C
Condition: {weather['condition']}
Humidity: {weather['humidity']}%
Wind: {weather['wind']} m/s
""")

window = tk.Tk()
window.title("Weather Dashboard")
window.geometry("400x500")
title = tk.Label(window, text="Weather Dashboard", font=("Arial", 20))
title.pack(pady=20)
# title.focus_set
city_entry = tk.Entry(window, font=("Arial", 14))
city_entry.pack()
search_button = tk.Button(window, text="Search Weather", command=search_weather)
search_button.pack(pady=20)
result_label = tk.Label(window, text="", font=("Arial", 12), justify="left")
result_label.pack()
window.mainloop()