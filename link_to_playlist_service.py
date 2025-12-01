Client_ID = []
Secret_Token = []
GOOGLE_API_KEY = []

import os
import asyncio
import spotipy
from spotipy.oauth2 import SpotifyOAuth

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.adk.plugins.logging_plugin import (LoggingPlugin,)
from google.adk.tools import google_search

from typing import List

# =============================
# CONFIGURATION
# =============================

os.environ['GEMINI_API_KEY'] = GOOGLE_API_KEY

CLIENT_ID = "5535fcf3aa3f4758aa04e19fc477b687"
CLIENT_SECRET = Secret_Token
REDIRECT_URI = "http://127.0.0.1:3000/callback"

SCOPE = (
    "user-library-read "
    "playlist-modify-public "
    "playlist-modify-private"
)

SPOTIFY_PAGE_SIZE = 20


# =============================
# SPOTIFY AUTH
# =============================

sp = spotipy.Spotify(
    auth_manager=SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope=SCOPE,
    )
)

print("✅ Spotify authenticated.")


# =============================
# SPOTIFY FUNCTIONS
# =============================

def fetch_liked_artists() -> List[str]:
    """Fetch all liked tracks and extract unique artist names."""
    
    liked_items = []
    offset = 0

    while True:
        results = sp.current_user_saved_tracks(limit=SPOTIFY_PAGE_SIZE, offset=offset)

        if not results or not results.get("items"):
            break
        
        liked_items.extend(results["items"])

        if not results.get("next"):
            break

        offset += SPOTIFY_PAGE_SIZE

    # Extract artist names
    artist_names = {
        artist["name"]
        for item in liked_items
        for artist in item["track"]["artists"]
    }

    return sorted(list(artist_names))


# =============================
# WEB SCRAPING AGENT
# get the list and passes to the DJ agent
# =============================

async def fetch_scraped_artists(url: str) -> List[str]:
    """Scrape artist names from a webpage using Gemini search."""

    scraping_agent = Agent(
        name="scraping_agent",
        model="gemini-2.5-flash-lite",
        description="Scrapes artist names from provided website.",
        instruction=(
            "Read the page and extract only band names. "
            "Return the response strictly as a clean Python list."
        ),
        tools=[google_search],
    )

    runner = InMemoryRunner(agent=scraping_agent)

    print("Running AI scraping...")

    response_scraper = await runner.run_debug(
        f"Extract all band names from this webpage: {url}."
    )

    raw_output = response_scraper[0].content.parts[0].text

    # Clean list formatting
    cleaned = [
        item.lstrip("*- ").strip()
        for item in raw_output.split("\n")
        if item.strip() and not item.lower().startswith("here")
    ]

    return cleaned


# =============================
# DJ AGENT
# randomly selects 30 bands from scraped list and cross references with liked artists to recommend new bands
# passes the data to Spotify agent
# =============================

async def dj_band_selector(recommendations: List[str]) -> List[str]:
    """Randomize the selection of the bands from the scraped list and cross reference with liked artists to recommend new bands."""

    dj_agent = Agent(
        name="dj_agent",
        model="gemini-2.5-flash-lite",
        description="Randomly selects 30 bands from scraped list and cross references with liked artists to recommend new bands.",
        instruction=(
            "Read recommendations list. "
            "Return the response strictly as a clean Python list of exactly 30 band names or whole list, or if there total length of recommendations list is <= 30."
        ),

    )
#logging the band selection through logging plugin
    runner = InMemoryRunner(
    agent=dj_agent,
    plugins=[
        LoggingPlugin()
    ],
)
    print("Running DJ script...")

    prompt = (
        f"Here is the list of recommendations:\n"
        f"{recommendations}\n\n"
        "Select randomly according to the rules."
    )

    response_dj = await runner.run_debug(prompt)
    response_dj_cleaned = response_dj[0].content.parts[0].text.strip()
    return response_dj_cleaned


# =============================
# Spotify Agent
# works with external Spotify API
# creates a playlist on Spotify with recommended bands based on top 1 US songs from each band
# =============================

async def spotify_agent(response_dj: List[str]) -> List[str]:
    """Create a playlist on Spotify and add the recommended bands based on top 1 US songs from each band."""

    spotify_agent = Agent(
        name="dj_agent",
        model="gemini-2.5-flash-lite",
        description="Handles Spotify API. Creates the playlist and add the songs to it.",
        instruction=(
            "Read the final response_dj list. "
            "Follow the defined functions."
        ),

    )

    runner = InMemoryRunner(agent=spotify_agent,plugins=[LoggingPlugin()],
                            )
    print("Running Spotify script...")

    response = await runner.run_debug("create playlist and add the bands top 1 song to spotify playlist")

    # List of artist names to match
    artist_names = response_dj


    # Get your Spotify User ID
    user_id = sp.me()['id']

    # Find artist IDs and top tracks
    track_ids = []
    for name in artist_names:
        # Search for the artist
        result = sp.search(q='artist:' + name, type='artist', limit=1)
        items = result['artists']['items']
        if items:
            artist_id = items[0]['id']
            # Get artist's top tracks (market='US' or your market)
            top_tracks = sp.artist_top_tracks(artist_id, country='US')
            for track in top_tracks['tracks'][:1]:  # Get top 1 track per artist
                track_ids.append(track['id'])

    print(items)

    # Create a new playlist
    playlist = sp.user_playlist_create(user=user_id, name="Reddit Artists Playlist", public=True)
    playlist_id = playlist['id']

    # Add tracks to the playlist
    sp.playlist_add_items(playlist_id, track_ids)

    print(f"Created playlist with {len(track_ids)} tracks!")
    print("Spotify playlist created and songs added.")


# =============================
# MAIN ASYNC WORKFLOW
# =============================

async def main():
    print("Fetching liked artists...")
    liked_artists = fetch_liked_artists()
    print(f"→ Found {len(liked_artists)} liked artists.")

    url = "https://www.reddit.com/r/Music/comments/1ots7yi/name_a_criminally_underrated_rock_band/"
    
    scraped_artists = await fetch_scraped_artists(url)
    print(f"Found {len(scraped_artists)} scraped artists.")

    # Compare lists → recommendations
    recommendations = sorted(set(scraped_artists) - set(liked_artists))

    print("Recommended new artists based on comparison:")
    print(recommendations)

    response_dj = await dj_band_selector(recommendations)
    print(response_dj)

    await spotify_agent(response_dj)



# =============================
# EXECUTION SAFE GUARD
# =============================

if __name__ == "__main__":
    asyncio.run(main())
