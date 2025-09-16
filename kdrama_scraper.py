import pandas as pd
import requests
from datetime import datetime
import time

OMDB_API_KEY = '420335c7'

kdrama_titles = [
    "Crash Landing on You",
    "Hospital Playlist",
    "Twenty-Five Twenty-One",
    "Extraordinary Attorney Woo",
    "My Liberation Notes",
    "Goblin",
    "Descendants of the Sun",
    "Vincenzo",
    "The Glory",
    "It's Okay to Not Be Okay",
    "King the Land",
    "Queen of Tears",
    "Start-Up",
    "My Mister",
    "Youth of May",
    "Signal",
    "Hotel Del Luna",
    "Itaewon Class",
    "Alchemy of Souls",
    "Business Proposal"
    # Add more manually or from a CSV
]

def fetch_kdrama_data(title):
    url = f"http://www.omdbapi.com/?apikey={OMDB_API_KEY}&t={title}&type=series"
    res = requests.get(url)
    if res.status_code == 200:
        data = res.json()
        if data.get("Response") == "True":
            return {
                "Title": data.get("Title"),
                "Year": data.get("Year"),
                "Genre": data.get("Genre"),
                "imdbRating": data.get("imdbRating"),
                "Released": data.get("Released"),
                "Plot": data.get("Plot"),
                "imdbID": data.get("imdbID"),
                "Poster": data.get("Poster"),
                "Network": data.get("Production") or "",
                "Language": data.get("Language"),
                "Country": data.get("Country")
            }
    return None

drama_data = []

for title in kdrama_titles:
    print(f"Fetching: {title}")
    data = fetch_kdrama_data(title)
    if data:
        drama_data.append(data)
    time.sleep(1)  # Avoid being blocked

df = pd.DataFrame(drama_data)
df.to_csv("kdramas.csv", index=False)
print("✅ Data saved to kdramas.csv")
