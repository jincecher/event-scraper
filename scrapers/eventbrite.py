import requests, urllib.parse
import os
from bs4 import BeautifulSoup
from config import API_ENDPOINT, LOCATION_CORRECTIONS, NUM_EVENTS_TO_FETCH
from utils.image_utils import download_image
from utils.pexels_fallback import fetch_pexels_image
from utils.gemini_fallback import fetch_gemini_description 
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")



def scrape_eventbrite(location):
    location = LOCATION_CORRECTIONS.get(location.lower().strip(), location.lower().strip())
    location_encoded = urllib.parse.quote(location.replace(" ", "-"))
    search_url = f"https://www.eventbrite.com/d/{location_encoded}/events/"
    params = {
        "url": search_url,
        "apikey": API_KEY,
        "js_render": "true",
        "wait": "7000"
    }
    try:
        response = requests.get(API_ENDPOINT, params=params, timeout=60)
        response.raise_for_status()
    except Exception as e:
        print(f"❌ Eventbrite fetch error: {e}")
        return []
    soup = BeautifulSoup(response.text, "html.parser")
    events = soup.find_all("section", class_="discover-vertical-event-card")[:NUM_EVENTS_TO_FETCH]  # Limit to first 5 events, you can remove this limit if you want more events
    event_data = []
    for event in events:
        try:
            name_elem = event.find("h3", class_=lambda x: x and "event-card__clamp-line--two" in x)
            name = name_elem.text.strip() if name_elem else "N/A"
            print(f"🟢 Scraped from Eventbrite: {name}")
            # Find all <p> tags with the required typography class, but exclude those with "EventCardUrgencySignal__label"
            date_elem = next((p for p in event.find_all("p", class_=lambda x: x and "Typography_body-md-bold__487rx" in x)if "EventCardUrgencySignal__label" not in p.get("class", [])), None)
            date = date_elem.text.strip() if date_elem else "N/A"
            location_elem = event.find("p", class_=lambda x: x and "event-card__clamp-line--one" in x)
            location_text = location_elem.text.strip() if location_elem else location
            description = fetch_gemini_description(name, location)
            img_elem = event.find("img", class_="event-card-image")
            img_url = img_elem["src"] if img_elem and img_elem.has_attr("src") else fetch_pexels_image(name)
            img_file = download_image(img_url, name)
            event_data.append({
                "name": name,
                "date": date,
                "location": location_text,
                "description": description,
                "image_file": img_file
            })
        except Exception as e:
            print(f"⚠️ Error parsing Eventbrite event: {e}")
    return event_data
