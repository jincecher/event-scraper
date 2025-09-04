import time
import requests
from utils.classify_event_category import classify_event_category
from config import HF_API_KEY, HF_API_URL, max_retries



VALID_CATEGORIES = [
    "Music", "Comedy", "Workshop", "Spiritual", "Business",
    "Art & Culture", "Sports", "Education", "Food & Drink",
    "Technology", "Other"
]

def hg_classify_event_category(name, description):
    input_text = f"{name}: {description}"
    labels = VALID_CATEGORIES

    headers = {
        "Authorization": f"Bearer {HF_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "inputs": input_text,
        "parameters": {
            "candidate_labels": labels
        }
    }

    for attempt in range(max_retries):
        try:
            response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=20)

            if response.status_code == 429:
                wait_time = 5 + attempt * 5
                print(f"⚠️ Rate limited. Retry attempt {attempt + 1} after {wait_time}s")
                time.sleep(wait_time)
                continue

            response.raise_for_status()
            result = response.json()

            if isinstance(result, dict) and "labels" in result and result["labels"]:
                top_label = result["labels"][0]
                if top_label in labels:
                    return top_label
                else:
                    print(f"⚠️ Top label not in valid categories: {top_label}")
                    return "Uncategorized"
            else:
                print(f"⚠️ Unexpected response: {result}")
                return "Uncategorized"

        except Exception as e:
            print(f"❌ Hugging Face API error (Attempt {attempt + 1}): {e}")
            time.sleep(7 + attempt * 2)

    return classify_event_category(name, description)  # Fallback to local function
