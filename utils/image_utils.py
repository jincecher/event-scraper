import re
import os
import requests
from config import IMAGE_DIR

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "_", name)[:100]

def download_image(img_url, name):
    img_name = sanitize_filename(name) + '.jpg'
    img_path = os.path.join(IMAGE_DIR, img_name)
    try:
        response = requests.get(img_url, timeout=10)
        response.raise_for_status()
        with open(img_path, "wb") as f:
            f.write(response.content)
        return f"C:/Users/acer/Downloads/internship-20250702T092638Z-1-001/internship/project/event-scrapper/static/event_images/{img_name}"
    except Exception as e:
        print(f"Image download error: {e}")
        return "N/A"
