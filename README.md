# link_to_playlist NOW WITH AI AGENTS!!!
AI agent that scrapes the band names from the provided URL and creates playlist

This Python project combines Spotify API integration, web scraping with AI agents, and playlist creation to recommend and create a Spotify playlist of new music bands. The script fetches your liked Spotify artists, scrapes band names from a specified webpage using an AI agent, selects recommended new bands by cross-referencing the scraped bands with your liked artists, and finally creates a Spotify playlist containing the top songs of these recommended bands.

## Features

- Authenticate with Spotify and fetch your liked tracks' artists.
- Scrape band names from a web page using Google Gemini AI agent.
- Use a DJ AI agent to randomly select a subset of the scraped bands, filtering out your liked artists.
- Create a new Spotify playlist and add top 1 US track from each recommended band.

## Setup and Configuration

1. Clone the repository or copy the script into your project folder.
2. Install required dependencies: pip install spotipy google-adk asyncio

3. Set environment variables for API keys and secrets:
- `GOOGLE_API_KEY`: Your Google Gemini API key.
- Spotify API credentials (replace placeholders in the script):
  - `CLIENT_ID`
  - `CLIENT_SECRET`
  - `REDIRECT_URI` (ensure this matches your Spotify app settings).
4. Define the Spotify API scopes needed:
- `user-library-read`
- `playlist-modify-public`
- `playlist-modify-private`

## Usage

Run the script asynchronously. It will:

1. Fetch your liked artists from Spotify.
2. Scrape new band names from the configured URL (`https://www.reddit.com/r/Music/comments/1ots7yi/name_a_criminally_underrated_rock_band/` by default).
3. Generate music recommendations by comparing scraped bands with liked artists.
4. Use the DJ agent to select 30 recommended bands.
5. Create a Spotify playlist with the top US track from each recommended band.

Execute the main workflow with: python your_script_name.py


## Functions Overview

- `fetch_liked_artists()`: Retrieves all liked tracks from Spotify and returns unique artist names.
- `fetch_scraped_artists(url)`: Scrapes artist/band names asynchronously from a given web page using an AI agent.
- `dj_band_selector(recommendations)`: Uses AI to randomly select up to 30 bands from recommendations.
- `spotify_agent(response_dj)`: Creates a new Spotify playlist with top tracks of recommended artists.

## Notes

- Requires valid API keys and proper Spotify app setup.
- Uses Google ADK for AI agents managing web scraping and recommendation logic.
- Playlist is created as public on Spotify and named "Reddit Artists Playlist".

## License

This project is licensed under the MIT License.

---

For more details on the AI Agents and Spotify API usage, see official docs of [Google ADK](https://google.github.io/adk-docs/) and [Spotipy](https://spotipy.readthedocs.io/).


