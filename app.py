# Assuming your imports are all correct
from flask import Flask, render_template, request
from config import (
    IMAGE_DIR,
    LOCATION_CORRECTIONS,
    API_DATA_ENDPOINT,
    API_DATELOC_ENDPOINT,
    RESPONSE_FILE,
    OUTPUT_FILE,
    DATETIME_RESPONSE_FILE,
)
from utils.hash_utils import compute_event_hash
from utils.datetime_utils import parse_date_safe, convert_to_iso8601, clean_date
from scrapers.eventbrite import scrape_eventbrite
from utils.event_payload import build_payload
from utils.huggingface_fallback import hg_classify_event_category
from utils.datetime_payload import dt_payload
from scrapers.bookmyshow import scrape_bookmyshow
from utils.s3_utils import upload_image_to_s3
import os
import re
import json
import requests
import pprint

app = Flask(__name__)


def load_existing_events():
    """Loads existing events from OUTPUT_FILE."""
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception as e:
                print(f"⚠️ Failed to load existing events: {e}")
    return []


def clear_old_data():
    """Clears old JSON files and image directory."""
    for file_path in [OUTPUT_FILE, RESPONSE_FILE, DATETIME_RESPONSE_FILE]:
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump([], f)
            print(f"🧹 Cleared {file_path}")
        except Exception as e:
            print(f"❌ Failed to clear {file_path}: {e}")

    for f in os.listdir(IMAGE_DIR):
        try:
            os.remove(os.path.join(IMAGE_DIR, f))
        except Exception as e:
            print(f"⚠️ Failed to delete image: {e}")


def scrape_all_sources(location, country):
    """Scrapes events from all sources and prints the results."""
    normalized_location = LOCATION_CORRECTIONS.get(location, location)
    
    # Scrape from Eventbrite
    eventbrite_events = scrape_eventbrite(normalized_location)
    print("--- Eventbrite Scraped Events ---")
    pprint.pprint(eventbrite_events)
    print(f"Total Eventbrite events: {len(eventbrite_events)}\n")

    

    # Scrape from BookMyShow
    bookmyshow_events = scrape_bookmyshow(normalized_location) if country == "india" else []
    print("--- Bookmyshow Scraped Events ---")
    pprint.pprint(bookmyshow_events)
    print(f"Total Bookmyshow events: {len(bookmyshow_events)}\n")
    
    for ev in eventbrite_events:
        ev["source"] = "eventbrite"
    
    for ev in bookmyshow_events:
        ev["source"] = "bookmyshow"    

    all_events = bookmyshow_events + eventbrite_events 
    print(f"Total combined events before cleaning: {len(all_events)}\n")
    
    return all_events


def clean_and_deduplicate(all_events, existing_hashes):
    """Cleans and removes duplicate events."""
    seen_hashes = set(existing_hashes.keys())
    unique_events = []
    cleaned_events = []

    # Deduplication step
    for ev in all_events:
        if all(k in ev for k in ("name", "date", "location")):
            h = compute_event_hash(ev["name"], ev["date"], ev["location"])
            if h not in seen_hashes:
                seen_hashes.add(h)
                unique_events.append(ev)

    # Cleaning step
    for event in unique_events:
        raw_date = event.get("date", "")

        # ✅ Always try to normalize with parser
        cleaned_date = clean_date(raw_date)

        # ✅ BookMyShow special rule: keep even if parser fails
        if event.get("source") == "bookmyshow":
            if cleaned_date:
                event["date"] = cleaned_date
            else:
                event["date"] = raw_date.strip() or "coming soon"
            cleaned_events.append(event)
            continue

        # --- Eventbrite / AllEvents ---
        if cleaned_date:
            event["date"] = cleaned_date
            cleaned_events.append(event)
        else:
            print(f"⚠️ Skipping event due to invalid date: {event.get('name')} → '{raw_date}'")

    print("\n--- Events after Cleaning and Deduplication ---")
    pprint.pprint(cleaned_events)
    print(f"Total events after cleaning: {len(cleaned_events)}\n")

    return cleaned_events


def classify_and_process_dates(events):
    """Classifies events and converts dates to ISO 8601."""
    print("--- Starting Date Conversion and Classification ---")
    for event in events:
        name = event.get("name", "")
        description = event.get("description", "")
        source = event.get("source", "N/A")
        
        # --- Classify Category ---
        category = hg_classify_event_category(name, description)
        event["category"] = category

        raw_date = event.get("date", "").strip()

        # --- Preprocess date before ISO conversion ---
        processed_date = raw_date

        if "-" in raw_date and any(month in raw_date for month in [
            "Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"
        ]):
            # Split on "-" and take the first part (first date)
            processed_date = raw_date.split("-")[0].strip()

            # If time is provided after "•", append it back
            if "•" in raw_date:
                time_part = raw_date.split("•")[-1].strip()
                if time_part and ("AM" in time_part or "PM" in time_part or ":" in time_part):
                    processed_date = f"{processed_date} • {time_part}"

        # --- Convert to ISO 8601 ---
        iso_date = convert_to_iso8601(processed_date)

        # Debug print
        print(f"Processing ({source}): '{name}'")
        print(f"  → Original Date: '{raw_date}'")
        print(f"  → Processed Date: '{processed_date}'")
        print(f"  → Category: '{category}'")
        
        if iso_date:
            event["date"] = iso_date
            print(f"  → ISO Date: '{iso_date}'\n")
        else:
            print(f"⚠️ Could not parse date for event: {name} → '{processed_date}'")

    print("--- Finished Date Conversion and Classification ---")



def upload_images(events):
    """
    Uploads event images from local paths to S3 and updates the event dictionaries 
    with the S3 links.
    """
    for event in events:
        # Get the image location from the event dictionary.
        # This should already be a local path from your scraping logic.
        local_path = event.get("image_file")

        # Skip if there's no path or if it's already an S3 URL (avoids re-uploading)
        if not local_path or local_path.startswith("http"):
            continue

        # Check if the file actually exists on the local filesystem
        if os.path.exists(local_path):
            try:
                # The filename for S3 should be the basename of the local path
                s3_key = os.path.basename(local_path)

                # Call your S3 utility function
                image_url = upload_image_to_s3(local_path, s3_key)

                if image_url:
                    # Replace the local path with the new S3 URL
                    event["image_file"] = image_url
                    print(f"✅ S3 link for '{event.get('name')}' updated: {image_url}")
                else:
                    print(f"❌ Failed to get S3 URL for '{event.get('name')}'.")
            except Exception as e:
                print(f"❌ An error occurred during S3 upload for '{event.get('name')}': {e}")
        else:
            print(f"⚠️ Local file not found for event '{event.get('name')}': {local_path}")


def send_to_apis(events, input_location):
    """Sends event data and datetime data to respective APIs."""
    all_responses = []
    datetime_responses = []

    for event in events:
        try:
            # Send main event data
            payload = build_payload(event)
            response = requests.post(API_DATA_ENDPOINT, json=payload, timeout=10)
            response.raise_for_status()
            response_data = response.json()
            response_data["eventName"] = event["name"]
            all_responses.append(response_data)
            print(f"✅ Uploaded: {event['name']}")

            # Send datetime/location data
            event_id = response_data.get("eventId")
            if event_id:
                payload = dt_payload(event, event_id, input_location)
                pprint.pprint(payload)
                response = requests.post(API_DATELOC_ENDPOINT, json=payload, timeout=10)
                response.raise_for_status()
                datetime_responses.append(response.json())
                print(f"📍 Date/location sent for: {event['name']} (ID: {event_id})")
            else:
                print(f"⚠️ Skipping datetime payload: eventId not found for '{event['name']}'")

        except requests.exceptions.RequestException as e:
            print(f"❌ Failed to process '{event['name']}': {e}")

    # Save API responses
    try:
        with open(RESPONSE_FILE, "w", encoding="utf-8") as f:
            json.dump(all_responses, f, indent=2, ensure_ascii=False)
        print(f"📁 All API responses saved to: {RESPONSE_FILE}")
        with open(DATETIME_RESPONSE_FILE, "w", encoding="utf-8") as f:
            json.dump(datetime_responses, f, indent=2, ensure_ascii=False)
        print(f"📁 All datetime/location API responses saved to: {DATETIME_RESPONSE_FILE}")
    except Exception as e:
        print(f"❌ Failed to write responses to file: {e}")


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        input_location = request.form.get("location", "").strip().lower()
        country = request.form.get("country", "").strip().lower()

        clear_old_data()
        already_saved = load_existing_events()
        existing_hashes = {
            compute_event_hash(ev["name"], ev["date"], ev["location"]): ev
            for ev in already_saved
            if all(k in ev for k in ("name", "date", "location"))
        }

        all_events = scrape_all_sources(input_location, country)
        cleaned_events = clean_and_deduplicate(all_events, existing_hashes)
        classify_and_process_dates(cleaned_events)

        # Sort events by date
        cleaned_events.sort(
            key=lambda ev: parse_date_safe(ev.get("date")) if ev.get("date") else float("inf")
        )

        # --- KEY CHANGE: Upload images *before* saving the final list ---
        upload_images(cleaned_events)

        already_saved.extend(cleaned_events)
        try:
            # Save the updated list (now with S3 URLs) back to the output file
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
                json.dump(already_saved, f, indent=2, ensure_ascii=False)
            print(f"✅ Updated {OUTPUT_FILE} with new events.")
        except Exception as e:
            print(f"❌ Failed to write to JSON: {e}")

        send_to_apis(cleaned_events, input_location)

        return render_template(
            "results.html", events=already_saved, error=None, total=len(already_saved)
        )

    return render_template("results.html", events=[], error=None, total=0)


if __name__ == "__main__":
    app.run(debug=True)