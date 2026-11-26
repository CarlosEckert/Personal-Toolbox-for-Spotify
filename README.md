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
| `main.py` | Entry point. Holds the flags and one code block per feature that you switch between |
| `initialize_spotify_api.py` | Loads credentials and returns an authenticated Spotify client |
| `fetch_playlist_info.py` | Finds a playlist by name and pages through its tracks |
| `save_and_recreate_playlist.py` | Writes and reads the JSONL file, and recreates a playlist from it |
| `find_similar_tracks.py` | Work in progress: recommends similar tracks via Last.fm (see below) |
| `get_song_genre.py` | Asks for a song and prints its main genre(s) (see below) |
  
<br><br>
  
## Requirements

- `pip install spotipy python-dotenv` (plus `pylast` for `find_similar_tracks.py`)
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
# only needed for find_similar_tracks.py
LASTFM_API_KEY=your_lastfm_api_key_here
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

Everything is driven from `main.py`. It holds one code block per feature. The fetch block runs by
default and the others are wrapped in triple quotes. Remove the quotes around a block to run it, and
put quotes around the blocks you don't want to run.

| Block | What it does | Needs |
| --- | --- | --- |
| Fetch | Reads the tracks of `playlist_name` | — |
| Save | Saves the fetched tracks to `store_path` | the fetch block |
| Load | Loads a saved file without using the API | — |
| Recreate | Loads `storage_path` and creates `new_playlist_title` from it | — |
| Genre | Prints the main genre(s) of `song` | `LASTFM_API_KEY` |

Use `"Lieblingslieder"` or `"Liked Songs"` as `playlist_name` to read your saved tracks, or the
name of one of your playlists. If several of your playlists have that name, the first one is used
and a warning is printed.

**Optional flags:**

```python
only_first_n_tracks = None   # a number fetches only the first n tracks, None fetches everything
newest_first = False         # True returns playlist tracks newest-added first instead of top to bottom
```

`newest_first` assumes newly added tracks are at the bottom of the playlist (Spotify's default). It
has no effect on Liked Songs, which Spotify already returns newest-first.

**Typical runs:**

- *Back up a playlist:* fetch block + save block
- *Restore it:* only the recreate block (put quotes around the fetch block)
- *Look up a genre:* only the genre block

When `only_first_n_tracks` is set, an existing file at `store_path` is not overwritten, so a short
test run can't replace a full backup.

The recreate block refuses to run if a playlist called `new_playlist_title` already exists, so
running it twice does not create duplicates. Tracks that no longer exist on Spotify are printed at
the end and returned in `missing_names` / `missing_artists`.

## Similar-track recommendations (work in progress)

`find_similar_tracks.py` reads a playlist and takes the first `seed_count` tracks. For each one it asks
Last.fm for `similar_per_track` similar tracks that are not already in the playlist. The results
and their Last.fm match score are saved to `recommendations_pylast50.json`. Run it directly:
`python find_similar_tracks.py`. It needs `LASTFM_API_KEY` in `credentials.env` (get one at
<https://www.last.fm/api/account/create>).

## Song genres

Either use the genre block in `main.py` for one song, or run `python get_song_genre.py` and type
songs one after another, ideally with the artist (e.g. `Robbery Juice WRLD`). It prints the main
genre and up to two more. In `get_song_genre.py`, press Enter on an empty line to stop.

Spotify has no genres per song, so the script:

1. uses Spotify search to find the exact song and its main artist
2. takes the song's most used Last.fm tags and filters out non-genres (e.g. "seen live", years, the
   artist's name) and tags only a few listeners added
3. falls back to the artist's Last.fm tags, then to Spotify's artist genres (Spotify may leave these
   empty for apps in Development Mode)

From other code use `get_song_genres(sp, network, "song text")`. It returns
`(track_name, artist_name, genres)` with the main genre first. Like the recommendations script, it
needs `LASTFM_API_KEY`.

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
