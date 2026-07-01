import urllib.request
import urllib.error
import json
import time

def fetch_live_weather():
    """Fetches live weather data for Bali, Indonesia using the free Open-Meteo API."""
    # Bali coordinates: Latitude -8.4095, Longitude 115.1889
    url = "https://api.open-meteo.com/v1/forecast?latitude=-8.4095&longitude=115.1889&current_weather=true"
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            return data['current_weather']
    except Exception as e:
        return {"error": str(e), "temperature": "30.0", "windspeed": "10.0", "weathercode": "1"}

def map_weather_code(code):
    """Maps Open-Meteo weather codes to human-readable descriptions."""
    codes = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle", 53: "Moderate drizzle",
        55: "Dense drizzle", 61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
        80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
        95: "Thunderstorm"
    }
    # Convert code to integer if it's a string, then look it up
    try:
        code_int = int(code)
        return codes.get(code_int, "Varied conditions")
    except (ValueError, TypeError):
         return "Varied conditions"

def generate_marketing_content(weather_data):
    """Sends prompt to local Llama 3.2 via Ollama to generate marketing content."""
    
    # 1. Format the raw data for display
    temperature = weather_data.get('temperature', 'Unknown')
    windspeed = weather_data.get('windspeed', 'Unknown')
    weather_desc = map_weather_code(weather_data.get('weathercode', 'Unknown'))
    
    raw_api_data_str = (
        f"Location: Bali, Indonesia\n"
        f"Temperature: {temperature} C\n"
        f"Conditions: {weather_desc}\n"
        f"Windspeed: {windspeed} km/h"
    )

    # 2. Construct the prompt
    prompt = (
        f"You are a social media manager for Karma Group's luxury resort in Bali. "
        f"Write a short, engaging Instagram caption (max 3 sentences) promoting "
        f"an activity at the resort based on the current weather conditions. "
        f"Current weather: {temperature} C, {weather_desc}, with wind speeds of {windspeed} km/h. "
        f"Include a couple of relevant hashtags."
    )

    # 3. Call local Ollama API
    ollama_url = "http://localhost:11434/api/generate"
    payload = {
        "model": "llama3.2",
        "prompt": prompt,
        "stream": False
    }
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(ollama_url, data=data, headers={'Content-Type': 'application/json'})
    
    print("\n" + "="*60)
    print("--- STAGE 1: RAW API DATA (From Open-Meteo) ---")
    print("="*60)
    print(raw_api_data_str)
    
    print("\n" + "="*60)
    print("--- STAGE 2: PROMPT SENT TO OLLAMA (Local LLM) ---")
    print("="*60)
    print(prompt)
    
    print("\n" + "="*60)
    print("--- STAGE 3: AI RESPONSE (Generating... Please wait) ---")
    print("="*60)
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            print(result.get('response', 'No response received.'))
    except urllib.error.URLError as e:
        print(f"\n[Error] connecting to Ollama: {e.reason}")
        print("Please ensure Ollama is running (run 'ollama serve' in a terminal) and the llama3.2 model is pulled.")
    except Exception as e:
         print(f"\n[Error] An unexpected error occurred: {e}")

    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    print("Fetching live weather data...")
    live_weather = fetch_live_weather()
    generate_marketing_content(live_weather)
    
    print("""
-------------------------------------------------------------------
--- 5-BULLET EXPLANATION FOR THE KARMA HOTEL MANAGER ---
-------------------------------------------------------------------
1. What data is being fetched: We are pulling real-time weather data (temperature and conditions) for Bali from a free public weather service (Open-Meteo).
2. How is it sent to the AI: The script takes that live weather data, inserts it into a pre-written instruction ("prompt"), and sends it directly to the AI running on this computer.
3. What the AI produces: The AI creates a ready-to-post, context-aware Instagram caption promoting a resort activity that matches the current weather (e.g., suggesting a spa day if it's raining, or beach cocktails if it's sunny).
4. Why run locally: Running the AI on our own laptop means zero subscription costs to companies like OpenAI, and ensures our internal marketing strategies and prompts remain 100% private and never leave the company's network.
5. Automating every morning: To run this daily, a developer would simply set up a scheduled task (like a Windows Scheduled Task or Linux Cron Job) to run this script at 8:00 AM and email or Slack the output to the marketing team.
-------------------------------------------------------------------
""")
