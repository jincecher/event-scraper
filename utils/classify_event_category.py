import time
import requests
import random
from config import GEMINI_ENDPOINT, max_retries


VALID_CATEGORIES = [
    "Music", "Comedy", "Workshop", "Spiritual", "Business",
    "Art & Culture", "Sports", "Education", "Food & Drink",
    "Technology", "Other"
]

def classify_event_category(name, description):
    prompt = f"""
You are an intelligent classifier. Given an event's name and description, classify it into one of the following exact categories:
{', '.join(VALID_CATEGORIES)}

Event name: {name}
Description: {description}

Respond with only the category name exactly as listed above. Do not explain.
"""
    headers = {"Content-Type": "application/json"}
    body = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ]
    }

    
    for attempt in range(max_retries):
        try:
            response = requests.post(GEMINI_ENDPOINT, headers=headers, json=body, timeout=20)

            if response.status_code == 429:
                wait_time = 5 + random.randint(1, 4) + attempt * 5
                print(f"⚠️ Gemini rate limited. Retry attempt {attempt + 1} after {wait_time}s")
                time.sleep(wait_time)
                continue

            response.raise_for_status()
            result = response.json()

            text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
            predicted = text.title()

            if predicted in VALID_CATEGORIES:
                return predicted
            else:
                print(f"⚠️ Unexpected category: '{text}' → falling back")
                break

        except Exception as e:
            print(f"❌ Gemini API error (Attempt {attempt + 1}): {e}")
            time.sleep(7 + attempt * 2)

    # Fallback to Hugging Face if Gemini fails
    return "uncategorized"