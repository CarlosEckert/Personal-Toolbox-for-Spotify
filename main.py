from initialize_spotify_api import initialize
from fetch_playlist_info import get_tracks_artists_and_ids_from_playlist
from save_and_recreate_playlist import save_tracks, load_tracks, recreate_playlist


# optional flags

# if set to a number, only the first n tracks will be fetched
only_first_n_tracks=None

# for playlists other than "Lieblingslieder" or "Liked Songs": Set to True to start with the newest added songs, if False tracks are fetched in playlist order
newest_first=False



# just remove the triple quotes to run the code block which you want to execute
def main():
    sp = initialize()



    # fetch tracks, artists and ids from a playlist to use later 
    
    playlist_name = "Lieblingslieder"  # Replace with the name of the playlist you want to fetch
    track_names, artist_names, track_ids = get_tracks_artists_and_ids_from_playlist(sp, playlist_name, only_first_n_tracks, newest_first)
    



    # Save playlist track information locally to restore later in case of any account issues (no garantiee)
    """
    store_path = "Lieblingslieder_save10.08.2026.jsonl"      # Replace with the desired path to store the track information
    if not track_names:
            print(f"No tracks found in playlist '{playlist_name}'. Nothing to save.")
            return
    save_tracks(store_path, track_names, artist_names, track_ids)        
    """


    # load locally stored track info to recreate a plalyist or for testing purposes to avoid api token consumtion
    """
    storage_path = "playlist_info.jsonl"  # Replace with the path where you stored the track information
    loaded_track_names, loaded_artist_names, loaded_track_ids = load_tracks(storage_path) 
    """


    # recreate the playlist with the stored track information, will return tracks that are no longer available on Spotify and count't be added. Run twice if it doesnt work directly     
    """
    new_playlist_title = "test Playlist"  # Replace with the desired name for the new playlist
    new_playlist_id, missing_names, missing_artists = recreate_playlist(sp, new_playlist_title, loaded_track_names, loaded_artist_names, loaded_track_ids)
    """





if __name__ == "__main__":
    main()