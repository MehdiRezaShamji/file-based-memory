import os
import requests
import json
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

filename = "conversation.json"


def load_memory():
    if os.path.exists(filename):
        with open(filename, "r") as file:
            data = json.load(file)
            return data
    else:
        data = []
        return data


conversation = load_memory()


def get_weather(city: str) -> str:
    geo_response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search", params={"name": city}
    )
    geo_data = geo_response.json()

    if not geo_data.get("results"):
        return f"Couldn't find weather data for {city}"

    lat = geo_data["results"][0]["latitude"]
    lon = geo_data["results"][0]["longitude"]

    weather_response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "current_weather": True},
    )
    weather_data = weather_response.json()

    temp = weather_data["current_weather"]["temperature"]
    return f"It's currently {temp}°C in {city}"


def get_time(city: str) -> str:
    geo_response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search", params={"name": city}
    )
    geo_data = geo_response.json()

    if not geo_data.get("results"):
        return f"Couldn't find time data for {city}"

    lat = geo_data["results"][0]["latitude"]
    lon = geo_data["results"][0]["longitude"]

    tz_response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "timezone": "auto"},
    )
    tz_data = tz_response.json()

    offset_seconds = tz_data["utc_offset_seconds"]
    local_time = datetime.now(timezone.utc) + timedelta(seconds=offset_seconds)

    return f"It's currently {local_time.strftime('%I:%M %p')} in {city}"


weather_schema = {
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Use this function to get weather of any city asked by the user",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Here's the detail of the city",
                }
            },
            "required": ["city"],
        },
    },
}

time_schema = {
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "Use this function to get time of any city asked by the user",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "Here's the detail of the city",
                }
            },
            "required": ["city"],
        },
    },
}


def call_llm():
    response = requests.post(
        url="https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": "Bearer " + api_key},
        json={
            "model": "llama-3.3-70b-versatile",
            "messages": conversation,
            "tools": [weather_schema, time_schema],
        },
    )
    if response.status_code != 200:
        print("Status Issue")
        return None
    else:
        parse = response.json()
        message = parse["choices"][0]["message"]
        conversation.append(message)
        return message


def run_tools(message):
    for item in message["tool_calls"]:
        if item["function"]["name"] == "get_weather":
            args = item["function"]["arguments"]
            parsed = json.loads(args)
            city_value = parsed["city"]
            result = get_weather(city_value.lower())
            id = item["id"]
            conversation.append({"role": "tool", "tool_call_id": id, "content": result})
        elif item["function"]["name"] == "get_time":
            args = item["function"]["arguments"]
            parsed = json.loads(args)
            city_value = parsed["city"]
            result = get_time(city_value.lower())
            id = item["id"]
            conversation.append({"role": "tool", "tool_call_id": id, "content": result})


def save_memory(conversation):
    with open(filename, "w") as file:
        json.dump(conversation, file, indent=2)


def main_loop():
    print("Type 'quit' to exit")
    while True:
        query = input("You: ")
        if query == "quit":
            print("Goodbye!")
            break
        else:
            conversation.append({"role": "user", "content": query})
            while True:
                call_llm_result = call_llm()
                if call_llm_result is None:
                    conversation.pop()
                    print("Something went wrong, please try again.")
                    break
                if call_llm_result.get("tool_calls"):
                    run_tools(call_llm_result)
                else:
                    print(f"AI: {call_llm_result['content']}")
                    save_memory(conversation)
                    break


main_loop()
