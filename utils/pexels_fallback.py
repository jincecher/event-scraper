import os
from dotenv import load_dotenv
import requests
from utils.serpapi_fallback import fetch_serpapi_image

load_dotenv()
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")

def fetch_pexels_image(query):
    url = "https://api.pexels.com/v1/search"
    headers = {
        "Authorization": PEXELS_API_KEY
    }
    params = {
        "query": query,
        "orientation": "landscape",
        "per_page": 1
    }
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get("photos"):
            return data["photos"][0]["src"]["medium"]
        else:
            return fetch_serpapi_image(query)
    except Exception as e:
        print(f"[❌ Pexels Error] {query} – {e}")
        return fetch_serpapi_image(query)