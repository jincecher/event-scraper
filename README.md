
#  Event-Listing Web App

This is a **Flask-based web application** that aggregates upcoming events from various platforms like **BookMyShow**, **AllEvents**, and **Eventbrite**, deduplicates them, and sends structured data to an external API. It also uses **Gemini AI** and **Hugging face api** to categorize events and downloads event images automatically.

---

##  Features

-  Search for events by city and country
- Scrapes events from:
  - BookMyShow
  - AllEvents
  - Eventbrite
-Description production for events with no description by Gemini AI (Fallback:HuggingfaceAPI)  
-  Auto-categorization using Gemini AI (Google Generative AI)*(Fallback:HuggingfaceAPI)
-  Downloads and stores event images locally
-  Removes duplicate events using hash-based filtering
-  Sends cleaned data to Swagger-compatible API
-  JSON file output for all responses

---

##  Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd <your-project-folder>
```

### 2. Install dependencies

Make sure you have Python 3.8 or later installed.

```bash
pip install -r requirements.txt
```

### 3. Create `.env` file

Create a `.env` file in the root folder and add:

```env
API_KEY=your_zenrows_api_key
GEMINI_API_KEY=your_google_generative_api_key
SERPAPI_KEY=your_serpapi_key
PEXELS_API_KEY=your_pexels_key
HUGGINGFACE_API_KEY=your_huggingface_key
```

Replace the keys with your actual API values.

---
ZENROWS api key 
```````````````
1000(including multiple searches till accessing the sites information in single search by the user)
Pricing:
   69$ per month with 10k protected resultsper month
   129$ per month with 40k protected results per month 
   299$ per month with 120k protected results per month
   499$ per month with 240k protected results per month

SERPAPI api key
````````````````
100 searches per month 
in this project it is used for fallback image generation only.
Pricing:
    75$ per month with 5000 searches per month
    150$ per month with 15000 searches per month
    275$ per month with 30000 searches per month

GEMINI api key
``````````````
Gemini 1.5 Flash (as of its current stable versions, e.g., gemini-1.5-flash or gemini-1.5-flash-001)
Free Tier:

Requests Per Minute (RPM): 15 RPM
Requests Per Day (RPD): 500 RPD
Tokens Per Minute (TPM): Typically in the range of 250,000 - 4,000,000 TPM (this can fluctuate and is often higher than RPM).
    
##  Project Structure

```
├── app.py                      # Main Flask app
├── scrapers/                  # Scraper modules
│   ├── bookmyshow.py
│   ├── allevents.py
│   └── eventbrite.py
├── utils/                     # Utility functions
│   ├── hash_utils.py
│   ├── datetime_utils.py
│   ├── image_utils.py
│   ├── event_payload.py
│   ├── classify_event_category.py
│   ├── serpapi_fallback.py
│   ├── pexels_fallback.py
│   ├── huggingface_fallback.py
│   ├── gemini_fallback.py
│   └── datetime_payload.py
├── static/                    # Static assets (images)
│   └── event_images/
├── templates/                 # HTML templates
│   └── index.html
├── output_events.json         # Stored scraped events
├── api_event_responses.json   # API response logs
├── api_datetime_response.json # Date/time API responses
├── requirements.txt
└── README.md
```

---

## How to Run

Start the Flask server:

```bash
python app.py
```

Open your browser and go to:

```
http://127.0.0.1:5000
```

Enter:
- Country
- City

Click **Submit**, and the results will be shown on the page.

---

##  Notes

-This is a test version where the values of output is limited to 5 from each of the sites(bookmyshow,eventbrite,allevents). If you want more events to be loaded you can change the limit in bookmyshow.py,eventbrite.py and allevents.py respectively. I have already made a comment next to those codes in the python files for further changes.
- Make sure your internet is active; ZenRows and Gemini require API calls.
- Scraping BookMyShow sometimes fails due to JavaScript-heavy content. Use ZenRows or similar renderers.
- Image links might fail if the image is behind a CDN or requires JavaScript – fallback images will be used.

#### $$IMPORTANT$$
You can change the api and the number of outputs required to be shown from the config.py file. Also the
retries upto which the code is to be run till the api gives  a response is also variable and can be changed from the same file itself.
---

##  Contact

For issues or feature requests, please open an issue in the repo or contact the developer.
