import os
import requests
from bs4 import BeautifulSoup
import time
from dotenv import load_dotenv
import urllib.parse
from config import LOCATION_CORRECTIONS, IMAGE_DIR, API_ENDPOINT, NUM_EVENTS_TO_FETCH
from utils.image_utils import sanitize_filename
from utils.pexels_fallback import fetch_pexels_image

load_dotenv()
API_KEY = os.getenv("API_KEY")

def _download_and_save_image(image_url, event_name):
    """Downloads an image and saves it to the local directory."""
    if not image_url or image_url.strip() == "N/A":
        return "N/A"
    
    img_name = sanitize_filename(event_name) + '.jpg'
    img_path = os.path.join(IMAGE_DIR, img_name)
    try:
        img_response = requests.get(image_url, timeout=10)
        img_response.raise_for_status()
        with open(img_path, "wb") as img_file_handle:
            img_file_handle.write(img_response.content)
        return f"/static/event_images/{img_name}"
    except Exception as e:
        print(f"⚠️ Image download error (BookMyShow): {e}")
        return "N/A"

def scrape_bookmyshow(location):
    location = LOCATION_CORRECTIONS.get(location.lower().strip(), location.lower().strip())
    location_encoded = urllib.parse.quote(location.replace(" ", "-"))
    search_url = f"https://in.bookmyshow.com/explore/events-{location_encoded}"
    
    # Corrected ZenRows parameters
    params = {
        "url": search_url,
        "apikey": API_KEY,
        "premium_proxy": "true",
        "js_render": "true",
        "wait": "5000"
    }

    try:
        response = requests.get(API_ENDPOINT, params=params, timeout=60)
        response.raise_for_status()
       
    except Exception as e:
        print(f"⚠️ Error: {e}") 

    soup = BeautifulSoup(response.text, "html.parser")
    event_cards = soup.select('a[href*="/events/"]')
    event_urls = []
    for tag in event_cards:
            href = tag.get("href")
            if href and "/events/" in href:
                full_url = href if href.startswith("http") else "https://in.bookmyshow.com" + href
                if full_url not in event_urls:
                    event_urls.append(full_url)
        
    print(f"✅ Found {len(event_urls)} event URLs")

    event_data = []
    for url in event_urls[:NUM_EVENTS_TO_FETCH]:
            time.sleep(1)
            print(f"📄 Scraping details for: {url}")
            details = fetch_event_details(url)
            if details and not details.get("error"):
                event_data.append(details)
            elif details:
                print(f"❌ Failed to scrape details for {url}: {details.get('error')}")

    return event_data


def fetch_event_details(url):
    params = {
        "url": url,
        "apikey": API_KEY,
        "premium_proxy": "true",
        "js_render": "true",
        "wait": "5000"
    }
    try:
        response = requests.get(API_ENDPOINT, params=params, timeout=60)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Save debug HTML
        # with open("debug.html", "w", encoding="utf-8") as f:
        #     f.write(response.text)

        # Event name
        # Event name
        title_tag = soup.select_one("h1.sc-7o7nez-0")
        event_name = title_tag.get_text(strip=True) if title_tag else "N/A"


        # Date/Time/Location
        datetime_blocks = [tag.get_text(strip=True) for tag in soup.select("div.sc-7o7nez-0")]
        date, time_, location = "N/A", "N/A", "N/A"
        for block in datetime_blocks:
            if any(month in block for month in ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]):
                date = block.split(",")[0].strip()
            elif "AM" in block or "PM" in block:
                time_ = block
            else:
                location = block

        combined_datetime = f"{date} • {time_}" if date != "N/A" and time_ != "N/A" else date

        # Description
        desc_container = soup.select_one("div[data-test-id='event-description'], div[itemprop='description']")
        description = " ".join(
            p.get_text(strip=True) for p in desc_container.find_all("p")
        ) if desc_container else "Coming soon"

        # Image
        image_tag = soup.select_one("img[alt][src*='bmscdn']")
        image_url = image_tag.get("src") if image_tag else None
        saved_image_path = _download_and_save_image(image_url, event_name)

        return {
            "name": event_name,
            "date": combined_datetime,
            "location": location,
            "description": description,
            "image_file": saved_image_path,
            "url": url
        }

    except Exception as e:
        print(f"❌ Error scraping details from {url}: {e}")
        return None
