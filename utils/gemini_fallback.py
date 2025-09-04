import requests
import time
from config import GEMINI_ENDPOINT, HF_API_KEY, max_retries, retry_delay
from huggingface_hub import InferenceClient

# --- Initialization ---
try:
    hf_client = InferenceClient(token=HF_API_KEY)
except Exception as e:
    print(f"❌ Failed to initialize Hugging Face client: {e}")
    hf_client = None

# --- Main Functions ---
def fetch_event_description(event_name, location):
    """
    Attempts to fetch a description using Gemini, with Hugging Face as a fallback.
    Always returns a non-null string.
    """
    description = fetch_gemini_description(event_name, location)
    if description and description.strip():
        return description
    
    print("🔁 Falling back to Hugging Face description generator...")
    description = fetch_hf_description(event_name, location)
    
    # Final safeguard: if everything fails, return safe string
    return description if description and description.strip() else "Coming soon"

def fetch_gemini_description(event_name, location):
    """Generates an event description using the Gemini API."""
    prompt = f"Write a short 3-4 line description for an event called '{event_name}' happening in '{location}'. Keep it concise and friendly."
    body = {
        "contents": [{"parts": [{"text": prompt}]}]
    }

    for attempt in range(max_retries):
        try:
            response = requests.post(GEMINI_ENDPOINT, json=body, timeout=15)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()

        except requests.exceptions.HTTPError as http_err:
            if response.status_code == 429:
                print(f"⏳ Gemini rate-limited. Waiting {retry_delay}s (Attempt {attempt + 1})...")
                time.sleep(retry_delay)
                continue
            else:
                print(f"❌ Gemini HTTP error: {http_err}")
                break
        except Exception as e:
            print(f"❌ Gemini error (Attempt {attempt + 1}): {e}")
            break
    
    return "Coming soon"

def fetch_hf_description(event_name, location):
    """Generates an event description using a Hugging Face model as a fallback."""
    if not hf_client:
        return "Coming soon"

    prompt = f"Write a short 3-4 line description for an event called '{event_name}' happening in '{location}'. Keep it concise and friendly."
    model_id = "mistralai/Mistral-7B-Instruct-v0.2"

    for attempt in range(max_retries):
        try:
            result = hf_client.text_generation(
                model=model_id,
                prompt=prompt,
                max_new_tokens=100,
                temperature=0.7,
                do_sample=True,
            )
            return result.strip()
            
        except Exception as e:
            print(f"❌ Hugging Face fallback failed (Attempt {attempt + 1}): {e}")
            if "rate limit" in str(e).lower():
                print(f"⏳ Hugging Face rate-limited. Waiting {retry_delay}s...")
                time.sleep(retry_delay)
            else:
                break
    
    return "Coming soon"
