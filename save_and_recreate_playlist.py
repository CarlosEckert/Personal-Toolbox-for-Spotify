import json
import time
import spotipy

from fetch_playlist_info import _find_playlist_id


def save_tracks(path, track_names, artist_names, track_ids):
    with open(path, 'w', encoding='utf-8') as f:
        for name, artist, track_id in zip(track_names, artist_names, track_ids):
            entry = {
                "name": name,
                "artist": artist,
                "id": track_id,
            }
            line = json.dumps(entry, ensure_ascii=False)
            f.write(line + "\n")

    print(f"Saved {len(track_ids)} tracks to '{path}'.")


def load_tracks(path):
    track_names = []
    artist_names = []
    track_ids = []

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            entry = json.loads(line)
            track_names.append(entry["name"])
            artist_names.append(entry["artist"])
            track_ids.append(entry["id"])

    return track_names, artist_names, track_ids



def recreate_playlist(sp, playlist_name, track_names, artist_names, track_ids):
    missing_names = []
    missing_artists = []
    added_count = 0


    # first pass: drop entries that have no id at all
    candidates = []
    for name, artist, track_id in zip(track_names, artist_names, track_ids):
        if not track_id:
            missing_names.append(name)
            missing_artists.append(artist)
            continue

        candidates.append((name, artist, track_id))


    if not candidates:
        print("There are no tracks to add. No playlist was created.")
        return None, missing_names, missing_artists

    # create playlist, but never a second one with the same name (e.g. when the code is run twice)
    if _find_playlist_id(sp, playlist_name):
        print(f"A playlist called '{playlist_name}' already exists. Nothing was created, choose another name "
              f"or rename/delete the existing playlist first.")
        return None, [], []

    new_playlist =sp._post("me/playlists", payload={"name": playlist_name, "public": False})
    new_playlist_id = new_playlist['id']


    # second pass: add tracks in chunks of 50, a chunk fails completely if a single track is no longer available
    for start in range(0, len(candidates), 50):
        chunk = candidates[start:start + 50]
        chunk_uris = [f"spotify:track:{entry[2]}" for entry in chunk]

        try:
            sp._post(f"playlists/{new_playlist_id}/items", payload={"uris": chunk_uris})
            added_count += len(chunk)
            continue
        except spotipy.SpotifyException as error:
            print("A chunk of tracks was rejected, retrying it one track at a time:", error)

        # fallback: only for a failed chunk, add every track on its own to find out which ones are the problem
        for name, artist, track_id in chunk:
            try:
                sp._post(f"playlists/{new_playlist_id}/items",
                         payload={"uris": [f"spotify:track:{track_id}"]})
                added_count += 1
            except spotipy.SpotifyException:
                missing_names.append(name)
                missing_artists.append(artist)

            time.sleep(0.2)

    print(f"Created playlist '{playlist_name}' with {added_count} tracks.")


    if missing_names:
        print(f"\n{len(missing_names)} track(s) could not be added:")
        for name, artist in zip(missing_names, missing_artists):
            print(f"  - {name} - {artist}")
    else:
        print("All tracks were added.")

    return new_playlist_id, missing_names, missing_artists