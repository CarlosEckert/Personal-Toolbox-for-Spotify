import os
import time
import pylast
from dotenv import load_dotenv

import initialize_spotify_api
from fetch_playlist_info import get_tracks_artists_and_ids_from_playlist

import json



def main(sp=None):
    if sp is None:
        sp = initialize_spotify_api.initialize()

    playlist = "Lieblingslieder"
    seed_count = 2              # how many tracks from the top of the playlist are used to search for similar tracks
    similar_per_track = 3       # how many new tracks are recommended per seed track

    # the whole playlist is fetched so that recommendations which are already in it can be skipped
    track_names, artist_names, _ = get_tracks_artists_and_ids_from_playlist(sp, playlist)
    if not track_names:
        print(f"No tracks found in playlist '{playlist}'. Nothing to recommend.")
        return

    recommendations = find_similar_new_tracks(
        track_names[:seed_count], artist_names[:seed_count], similar_per_track,
        known_names=track_names, known_artists=artist_names)
    save_recommendations(recommendations)


def save_recommendations(recommendations, filename="recommendations_pylast50.json"):
    path = os.path.join(os.path.dirname(__file__), filename)

    data = [
        {"track": track, "artist": artist, "match": match}
        for track, artist, match in recommendations
    ]

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"{len(data)} Empfehlungen gespeichert in: {path}")
    return path





def get_lastfm_network():
    load_dotenv(r"C:\Programmieren_lokal\credentials\credentials.env")
    api_key = os.environ.get("LASTFM_API_KEY")
    if not api_key:
        raise RuntimeError("LASTFM_API_KEY is missing in credentials.env")
    return pylast.LastFMNetwork(api_key=api_key)


# known_names / known_artists: tracks that should never be recommended (e.g. the whole playlist), defaults to the seed tracks
def find_similar_new_tracks(track_names, artist_names, count=1, known_names=None, known_artists=None):
    print("\n\nfound similar tracks:")

    network = get_lastfm_network()

    if known_names is None or known_artists is None:
        known_names, known_artists = track_names, artist_names

    existing = {
        _track_key(name, artist)
        for name, artist in zip(known_names, known_artists)
    }

    recommendations = []
    for name, artist in zip(track_names, artist_names):
        found = _find_new_similar(network, name, artist, existing, count)
        for track, rec_artist, match in found:
            print(track, rec_artist, f"(match {match:.2f})")
            recommendations.append((track, rec_artist, match))
        time.sleep(0.2)


    return recommendations


def _find_new_similar(network, track_name, artist_name, existing, count):
    try:
        track = network.get_track(artist_name, track_name)
        similar = track.get_similar(limit=count*3)
    except pylast.PyLastError as e:
        print(f"Fehler bei '{track_name}' von {artist_name}: {e}")
        return []

    found = []
    for entry in similar:
        candidate_name = entry.item.get_name()
        candidate_artist = entry.item.get_artist().get_name()

        if _track_key(candidate_name, candidate_artist) not in existing:
            match = float(entry.match) if entry.match is not None else 0.0

            found.append((candidate_name, candidate_artist, match))
            existing.add(_track_key(candidate_name, candidate_artist))

        if len(found) >= count:
            break

    return found


def _track_key(track_name, artist_name):
    return (track_name.strip().lower(), artist_name.strip().lower())


if __name__ == "__main__":
    main()
