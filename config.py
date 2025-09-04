import os
from dateutil.tz import gettz
from dotenv import load_dotenv


load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_KEY")
AWS_REGION = os.getenv("AWS_REGION")
BUCKET_NAME = os.getenv("BUCKET_NAME")
S3_IMAGE_FOLDER = ""  # or your preferred folder name


#event category fallback for hugging face api
HF_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
HF_API_URL = "https://api-inference.huggingface.co/models/mistralai/Mixtral-8x7B-Instruct-v0.1"

#image fallback from hugging face api
# In your config.py file
HF_API_ENDPOINT = "https://api-inference.huggingface.co/models/distilbert-base-uncased"

API_ENDPOINT = "https://api.zenrows.com/v1/"
NUM_EVENTS_TO_FETCH = 2  # change this value whenever needed for more/less searches.
GEMINI_ENDPOINT = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
API_DATA_ENDPOINT = "http://dev.happenhood.com/api/event/add"
API_DATELOC_ENDPOINT = "http://dev.happenhood.com/api/event-venue-schedule/save"
RESPONSE_FILE = "api_event_responses.json"
OUTPUT_FILE = "output_events.json"
DATETIME_RESPONSE_FILE = "api_datetime_response.json"
max_retries= 2
retry_delay = 7

BASE_DIR = os.getcwd()
IMAGE_DIR = os.path.join(BASE_DIR, "static", "event_images")
DEBUG_HTML = os.path.join(BASE_DIR, "debug.html")

LOCATION_CORRECTIONS = {
    "banglore": "bangalore", "delhi": "new-delhi", "bombay": "mumbai",
    "sidney": "sydney", "londan": "london"
}

tzinfos = {
    'CDT': gettz('America/Chicago'),
    'PDT': gettz('America/Los_Angeles'),
    'EDT': gettz('America/New_York'),
    'BST': gettz('Europe/London'),
    'IST': gettz('Asia/Kolkata')
}
