import re

import pylast

import initialize_spotify_api
from find_similar_tracks import get_lastfm_network


# Spotify has no genres per song, so the song-specific genres come from Last.fm tags (what listeners tagged the song with).
# Spotify is only used to find the exact song and its main artist from whatever you type in.


# tags that Last.fm users add a lot but that are not genres
NOT_GENRES = {
    "seen live", "favorites", "favourites", "favorite", "favourite", "my favorite", "love", "loved", "awesome",
    "amazing", "beautiful", "cool", "best", "classic", "classics", "catchy", "sexy", "fun", "good", "great",
    "male vocalists", "female vocalists", "male vocalist", "female vocalist", "vocal", "spotify", "radio",
    "american", "british", "uk", "usa", "german", "deutsch", "english", "canadian", "french", "swedish",
    "under 2000 listeners", "albums i own", "all", "music", "song", "songs", "single", "cover", "remix",
    "sad", "happy", "chill", "mellow", "party", "summer", "workout", "melancholy", "romantic", "feel good",
    "explicit", "rip", "legend", "goat", "banger", "bangers", "masterpiece",
}

# a tag needs at least this share of the top tag's weight to count, so that tags only a few people added are ignored
MIN_RELATIVE_WEIGHT = 0.25



def get_song_genres(sp, network, song, max_genres=3):
    """Returns (track name, artist name, genres) for the song text you type in, genres are sorted main genre first.
    Returns (None, None, []) if Spotify can't find the song."""
    track_name, artist_name, artist_id = _find_track_on_spotify(sp, song)
    if not track_name:
        return None, None, []

    # song tags first, artist tags if the song itself has (almost) no tags on Last.fm
    genres = _genres_from_tags(_lastfm_tags(network.get_track(artist_name, track_name)), artist_name, track_name)
    if not genres:
        genres = _genres_from_tags(_lastfm_tags(network.get_artist(artist_name)), artist_name, track_name)

    # last fallback: Spotify's artist genres (Spotify may leave this list empty for apps in development mode)
    if not genres and artist_id:
        try:
            genres = [g.title() for g in (sp.artist(artist_id).get("genres") or [])]
        except Exception as error:
            print("Spotify artist genres could not be loaded:", error)

    return track_name, artist_name, genres[:max_genres]



def _find_track_on_spotify(sp, song):
    results = sp.search(q=song, type="track", limit=1)
    items = (results.get("tracks") or {}).get("items") or []
    if not items or not items[0] or not items[0].get("artists"):
        return None, None, None

    track = items[0]
    artist = track["artists"][0]
    return track["name"], artist["name"], artist.get("id")



def _lastfm_tags(lastfm_object):
    try:
        return [(entry.item.get_name(), float(entry.weight or 0)) for entry in lastfm_object.get_top_tags(limit=15)]
    except pylast.PyLastError as error:     # e.g. song not known to Last.fm or no connection
        print("Last.fm tags could not be loaded:", error)
        return []



def _genres_from_tags(tags, artist_name, track_name):
    if not tags:
        return []

    top_weight = max(weight for _, weight in tags) or 1
    ignored = {_key(artist_name), _key(track_name)}

    genres = []
    seen = set()
    for name, weight in tags:       # Last.fm returns them sorted by weight, the first one is the main genre
        key = _key(name)
        if weight < top_weight * MIN_RELATIVE_WEIGHT:
            continue
        if not key or key in seen or key in ignored or name.strip().lower() in NOT_GENRES:
            continue
        if re.fullmatch(r"(19|20)?\d0s|\d{4}", name.strip().lower()):     # years and decades like 2019, 90s, 1980s
            continue

        seen.add(key)
        genres.append(_pretty(name))

    return genres



# "Hip-Hop", "hip hop" and "hiphop" are the same genre
def _key(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _pretty(tag):
    tag = tag.strip()
    return tag.title() if tag.islower() else tag



# looks up the genres of a song and prints them, also returns (track name, artist name, genres)
def print_song_genres(sp, network, song, max_genres=3):
    track_name, artist_name, genres = get_song_genres(sp, network, song, max_genres)
    if not track_name:
        print(f"No song found for '{song}'.")
    elif not genres:
        print(f"{track_name} - {artist_name}: no genre found.")
    else:
        print(f"{track_name} - {artist_name}")
        print(f"  Main genre: {genres[0]}")
        if len(genres) > 1:
            print(f"  Also: {', '.join(genres[1:])}")

    return track_name, artist_name, genres



def main():
    sp = initialize_spotify_api.initialize()
    network = get_lastfm_network()

    print("Type a song (best with the artist, e.g. 'Robbery Juice WRLD'). Press Enter on an empty line to stop.")
    while True:
        song = input("\nSong: ").strip()
        if not song:
            break

        print_song_genres(sp, network, song)


if __name__ == "__main__":
    main()
