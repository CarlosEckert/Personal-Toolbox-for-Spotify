# Spotipy Playlist Toolbox (work in progress, read notes before using the code)
<br><br>
  
# First functionality
A small Python tool to back up Spotify playlists to a local file and restore them later.

Spotify has no export or undo. If a playlist gets deleted or an account is lost, the tracks are
gone. This tool reads a playlist, stores every track as a line of JSON on your own disk, and can
rebuild the playlist from that file at any point.

## What it does

- **Read** a playlist (or your Liked Songs) and collect track name, artist and Spotify track ID
- **Save** that list locally as JSONL, one track per line
- **Load** a stored JSONL file 
- **Recreate** a playlist from a saved file, reporting any tracks that are no longer available

## Files

| File | Contents |
| --- | --- |
| `main.py` | Entry point. Holds the flags and the three code blocks you switch between |
| `initialize_spotify_api.py` | Loads credentials and returns an authenticated Spotify client |
| `get_track_info_from_playlist.py` | Finds a playlist by name and pages through its tracks |
| `save_playlist_info_locally.py` | Writes and reads the JSONL file, and recreates a playlist from it |
  
<br><br>
  
## Requirements

- `pip install spotipy python-dotenv`
- A Spotify account with an **active Premium subscription** (the Web API requires this from the
  app owner since the February 2026 changes)

## Setup

### 1. Create a Spotify app

1. Go to <https://developer.spotify.com/dashboard> and log in
2. Click **Create app**
3. Fill in any name and description
4. Under **Redirect URIs** add `http://127.0.0.1:8888/callback`
   (Spotify rejects `localhost` — the loopback IP has to be written out)
5. Tick **Web API**, save
6. Go to **Settings**, and copy the **Client ID** and **Client Secret**

### 2. Create the credentials file

Create a file called `credentials.env` somewhere outside the repository, for example
`C:\Programmieren_lokal\credentials\credentials.env`:

```
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
```

Never commit or share this file and the contents. If it ever lands in a commit, rotate the client secret in the dashboard.

### 3. Point the code at it

In `initialize_spotify_api.py`, adjust the two paths to match your setup:

```python
load_dotenv(r"C:\Programmieren_lokal\credentials\credentials.env")
cache_path=r"C:\Programmieren_lokal\credentials\.cache"
```

The `.cache` file is created automatically on first run and stores your access token.

### 4. First run

The first run opens a browser asking you to authorise the app. Accept, and the token is cached —
later runs go straight through. If you change the requested scopes, delete `.cache` and
re-authorise.

## Usage

Everything is driven from `main.py`. The three blocks are wrapped in triple quotes — remove the
quotes around the block you want to run.

**Flags at the top of the file:**

```python
only_first_n_tracks = 10   # None fetches everything
newest_first = False       # For fetching tracks in a playlist, True starts from the newly added tracks instead of going top to bottom
```

`newest_first` has no effect on Liked Songs, which Spotify already returns newest-first.

**Fetch tracks from a playlist:**

```python
playlist_name = "Lieblingslieder"
track_names, artist_names, track_ids = get_tracks_artists_and_ids_from_playlist(
    sp, playlist_name, only_first_n_tracks, newest_first)
```

Use `"Lieblingslieder"` or `"Liked Songs"` as the name to read your saved tracks or the name of on of your playlists

**Save them:**

```python
save_tracks("playlist_info.jsonl", track_names, artist_names, track_ids)
```

**Recreate a playlist from a saved file:**

```python
track_names, artist_names, track_ids = load_tracks("playlist_info.jsonl")
new_playlist_id, missing_names, missing_artists = recreate_playlist(
    sp, "test Playlist", track_names, artist_names, track_ids)
```

Tracks that no longer exist on Spotify are printed at the end and returned in
`missing_names` / `missing_artists`.

## Notes and limitations, read before using the code

- The app runs in **Development Mode**, which allows up to 5 authorised users and has a lower
  rate limit than extended quota mode
- Since February 2026, playlist contents can only be read for playlists you own or collaborate on
- Recreated playlists are created with `public=False`, which means "not shown on your profile".
  Spotify's API cannot make a playlist truly private — do that in the app if you need it
- Track IDs are stored because names and artists alone are not a reliable identity
- The backup is a best-effort copy: tracks removed from Spotify's catalogue cannot be restored

- Don't ever share your api keys, cache or the file in which they are stored (also no commiting them to github)
- There is no garantie the backup will work now and in the future
- The api is powerfull and able to wipe your playlists. Be carefull and only use the code if you know what your doing, I accept no responsability
