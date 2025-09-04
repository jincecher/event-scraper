from datetime import datetime, timezone
from dateutil import parser
from config import tzinfos
import dateparser
import pytz

def parse_date_safe(date_str):
    try:
        dt = parser.parse(date_str, tzinfos=tzinfos, fuzzy=True)
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt
    except Exception:
        return datetime.max
    
def clean_date(date_str):
    if not date_str or date_str in ["N/A", "no date"]:
        return None
    try:
        # BookMyShow style → "Sat 27 Sep 2025 • 7:00 PM"
        if "•" in date_str:
            date_str = date_str.replace("•", "").strip()
        
        dt = parser.parse(date_str, fuzzy=True)
        # return in your desired format
        return dt.strftime("%A %d %b %Y %I:%M %p").lower()  
    except Exception as e:
        print(f"⚠️ Date parsing failed for '{date_str}' → {e}")
        return None    

import dateparser
import pytz

def convert_to_iso8601(datetime_input):
    if not datetime_input or not datetime_input.strip():
        return None

    settings = {
        'TIMEZONE': 'Asia/Kolkata',
        'RETURN_AS_TIMEZONE_AWARE': True,
        'PREFER_DAY_OF_MONTH': 'first',
        'DATE_ORDER': 'DMY',
        'PREFER_DATES_FROM': 'future'
    }

    parsed_date = dateparser.parse(datetime_input, settings=settings)
    if not parsed_date:
        return None

    utc_date = parsed_date.astimezone(pytz.UTC)
    
    # 🧠 Remove milliseconds and 'Z'
    iso_format = utc_date.strftime("%Y-%m-%dT%H:%M:%S")
    return iso_format
