from typing import Dict, Any
import requests

def get_current_weather(latitude: float, longitude: float) -> Dict[str, Any]:
    """
    Get live weather information using the keyless public Open-Meteo API.
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": True
        }
        res = requests.get(url, params=params, timeout=5)
        if res.status_code == 200:
            data = res.json()
            curr = data.get("current_weather", {})
            return {
                "latitude": latitude,
                "longitude": longitude,
                "temperature_c": curr.get("temperature"),
                "windspeed_kmh": curr.get("windspeed"),
                "weather_code": curr.get("weathercode"),
                "time": curr.get("time")
            }
        else:
            return {"error": f"Open-Meteo returned status {res.status_code}", "latitude": latitude, "longitude": longitude}
    except Exception as e:
        # Fallback simulated response if offline
        return {
            "latitude": latitude,
            "longitude": longitude,
            "temperature_c": 22.5,
            "windspeed_kmh": 14.0,
            "simulated": True,
            "note": f"Network unavailable: {str(e)}"
        }

WEATHER_SPEC = {
    "name": "get_current_weather",
    "description": "Fetches current real-time meteorological conditions (temperature, windspeed) for a given coordinate using Open-Meteo. Should ONLY be attached for logistics, voyage weather, or outdoor operations.",
    "parameters": {
        "type": "object",
        "properties": {
            "latitude": {"type": "number", "description": "Geographical latitude (e.g. 1.3521 for Singapore)"},
            "longitude": {"type": "number", "description": "Geographical longitude (e.g. 103.8198 for Singapore)"}
        },
        "required": ["latitude", "longitude"]
    }
}
