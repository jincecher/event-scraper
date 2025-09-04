import os
from dotenv import load_dotenv
import requests

load_dotenv()
SERPAPI_KEY = os.getenv("SERPAPI_KEY")

def fetch_serpapi_image(query):
    try:
        params = {
            "q": query,
            "tbm": "isch",
            "api_key": SERPAPI_KEY
        }
        serp_response = requests.get("https://serpapi.com/search", params=params, timeout=20)
        serp_response.raise_for_status()
        data = serp_response.json()
        images = data.get("images_results", [])
        if images:
            return images[0]["original"]
    except Exception as e:
        print(f"[❌ SerpAPI Error] {query} – {e}")
    return "https://via.placeholder.com/400x200?text=No+Image"