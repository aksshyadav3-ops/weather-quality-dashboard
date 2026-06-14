import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
apikey=os.getenv("OPENWEATHER_API_KEY")
historyfile="search_history.json"

def get_weather():
    city= input("Enter city name: ")
    
    if(city.lower() == "history"):
        view_history()
        return

    if city == "":
        print("Please enter a valid city name.")
        return

    w_url= "https://api.openweathermap.org/data/2.5/weather"
    params= {"q": city, "appid": apikey, "units": "metric"}
    
    try:
        res= requests.get(w_url, params=params)
        if res.status_code == 404:
            print("City not found. Please check spelling.")
            return
        if res.status_code != 200:
            print("Error fetching data.")
            return
        data= res.json()
    except:
        print("Network error. Could not connect.")
        return

    lat= data.get("coord", {}).get("lat")
    lon= data.get("coord", {}).get("lon")
    name= data.get("name")
    country= data.get("sys", {}).get("country")
    
    temp= data.get("main", {}).get("temp")
    feels= data.get("main", {}).get("feels_like")
    humidity= data.get("main", {}).get("humidity")
    wind_speed= data.get("wind", {}).get("speed", 0) * 3.6 
    cond= data.get("weather", [{}])[0].get("description", "N/A")

    aqi_url= "https://api.openweathermap.org/data/2.5/air_pollution"
    aqi_params= {"lat": lat, "lon": lon, "appid": apikey}
    
    try:
        res2= requests.get(aqi_url, params=aqi_params)
        data2= res2.json()
        aqi= data2.get("list", [{}])[0].get("main", {}).get("aqi")
    except:
        print("Error fetching AQI data.")
        return

    advisory= ""
    if(aqi == 1): advisory= "Good"
    if(aqi == 2): advisory= "Fair"
    if(aqi == 3): advisory= "Moderate. Sensitive individuals should reduce outdoor activity."
    if(aqi == 4): advisory= "Poor"
    if(aqi == 5): advisory= "Very Poor"

    print("-" * 40)
    print("Weather in ", name, ", ", country)
    print("Temperature: ", temp, "°C (Feels like ", feels, "°C)")
    print("Humidity: ", humidity, "%")
    print("Wind Speed: ", round(wind_speed, 1), " km/h")
    print("Condition: ", cond)
    print("Air Quality Index: ", aqi)
    print("Advisory: ", advisory)
    print("-" * 40)

    history= []
    if os.path.exists(historyfile):
        try:
            with open(historyfile, "r") as file:
                history= json.load(file)
        except:
            history= []

    record= {
        "city": name,
        "country": country,
        "temp": temp,
        "cond": cond,
        "aqi": aqi
    }

    history.insert(0, record)
    if len(history) > 5:
        history= history[:5]

    with open(historyfile, "w") as file:
        json.dump(history, file, indent=4)


def view_history():
    if not os.path.exists(historyfile):
        print("No history found.")
        return
    try:
        with open(historyfile, "r") as file:
            history= json.load(file)
    except:
        print("Error reading history.")
        return

    print("--- SEARCH HISTORY (LAST 5) ---")
    for item in history:
        print(item["city"], ", ", item["country"], " - ", item["temp"], "°C, ", item["cond"], " (AQI: ", item["aqi"], ")")


def main():
    if os.path.exists(historyfile):
        try:
            with open(historyfile, "r") as file:
                history= json.load(file)
                if len(history) > 0:
                    last= history[0]
                    print("Last searched city: ", last["city"], ", ", last["country"], " - ", last["temp"], "°C")
        except:
            pass

    while True:
        print("---------/ WEATHER DASHBOARD /---------")
        print("1. Search city weather")
        print("2. View search history")
        print("3. Exit")
        choice= input("Select an option: ")
        if choice =="1": get_weather()
        if choice =="2": view_history()
        if choice =="3":
            print("goodbye!")
            break

if __name__== "__main__":
    main()