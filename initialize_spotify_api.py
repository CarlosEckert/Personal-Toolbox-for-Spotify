import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv


SCOPE = " ".join([
    "user-library-read",
    "playlist-read-private",
    "playlist-modify-private",
    "playlist-modify-public",
])


def initialize():
    load_dotenv(r"C:\Programmieren_lokal\credentials\credentials.env")

    auth_manager = SpotifyOAuth(
        client_id=os.environ.get("SPOTIPY_CLIENT_ID"),
        client_secret=os.environ.get("SPOTIPY_CLIENT_SECRET"),
        redirect_uri=os.environ.get("SPOTIPY_REDIRECT_URI", "http://localhost:8888/callback"),
        scope=SCOPE,
        cache_path=r"C:\Programmieren_lokal\credentials\.cache",
        open_browser=True,
    )

    sp = spotipy.Spotify(auth_manager=auth_manager)

    return sp

