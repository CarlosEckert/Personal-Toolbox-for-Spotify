import os

from initialize_spotify_api import initialize
from fetch_playlist_info import get_tracks_artists_and_ids_from_playlist
from save_and_recreate_playlist import save_tracks, load_tracks, recreate_playlist
from find_similar_tracks import get_lastfm_network
from get_song_genre import print_song_genres


# optional flags

# if set to a number, only the first n tracks will be fetched
only_first_n_tracks=None

# for playlists other than "Lieblingslieder" or "Liked Songs": Set to True to start with the newest added songs, if False tracks are fetched in playlist order
newest_first=False



# just remove the triple quotes to run the code block which you want to execute, put triple quotes around the blocks you don't want to run
def main():
    sp = initialize()



    # fetch tracks, artists and ids from a playlist to use later
    """
    playlist_name = "Lieblingslieder"  # Replace with the name of the playlist you want to fetch
    track_names, artist_names, track_ids = get_tracks_artists_and_ids_from_playlist(sp, playlist_name, only_first_n_tracks, newest_first)
    """



    # Save playlist track information locally to restore later in case of any account issues (no garantiee). Needs the fetch block above
    """
    store_path = "playlist_info.jsonl"      # Replace with the desired path to store the track information
    if not track_names:
        print(f"No tracks found in playlist '{playlist_name}'. Nothing to save.")
    elif only_first_n_tracks is not None and os.path.exists(store_path):
        # protects a full backup from being replaced by a short test fetch
        print(f"only_first_n_tracks is set, so '{store_path}' was not overwritten with a partial list. "
              f"Use another store_path or set only_first_n_tracks = None.")
    else:
        save_tracks(store_path, track_names, artist_names, track_ids)
    """


    # load locally stored track info, e.g. for testing purposes to avoid api token consumtion
    """
    storage_path = "playlist_info.jsonl"  # Replace with the path where you stored the track information
    loaded_track_names, loaded_artist_names, loaded_track_ids = load_tracks(storage_path)
    print(f"Loaded {len(loaded_track_ids)} tracks from '{storage_path}'.")
    """


    # recreate a playlist from the stored track information (loads the file itself, no other block needed).
    # Prints and returns tracks that are no longer available on Spotify. Refuses to run if a playlist with that name already exists
    """
    storage_path = "playlist_info.jsonl"  # Replace with the path where you stored the track information
    new_playlist_title = "test Playlist"  # Replace with the desired name for the new playlist
    recreate_track_names, recreate_artist_names, recreate_track_ids = load_tracks(storage_path)
    new_playlist_id, missing_names, missing_artists = recreate_playlist(sp, new_playlist_title, recreate_track_names, recreate_artist_names, recreate_track_ids)
    """


    # find the main genre(s) of a song. Run get_song_genre.py instead to type in several songs one after another
  
    song = "Robbery Juice WRLD"  # Replace with the song you want the genre of, best with the artist
    track_name, artist_name, genres = print_song_genres(sp, get_lastfm_network(), song)
    





if __name__ == "__main__":
    main()
