import unicodedata


def get_tracks_artists_and_ids_from_playlist(sp, playlist_name, only_first_n_tracks=None, newest_first=False):
    print("Searching for playlist")
    track_names = []
    artist_names = []
    track_ids = []

    results = fetch_playlist_results(sp, playlist_name, only_first_n_tracks, newest_first)
    if results is None:
        return [], [], []

    limit_reached = False
    while results and not limit_reached:
        for item in results['items']:
            track = item.get('item') or item.get('track')
            if not track or not track.get('artists') or not track.get('id'):
                continue

            track_names.append(track['name'])
            artist_names.append(track['artists'][0]['name'])
            track_ids.append(track['id'])

            if only_first_n_tracks is not None and len(track_names) >= only_first_n_tracks:
                limit_reached = True
                break

        results = sp.next(results) if results['next'] and not limit_reached else None

    # playlists come top to bottom (newly added tracks are at the bottom), saved tracks are already newest-first
    if newest_first and not _is_liked_songs(playlist_name):
        track_names.reverse()
        artist_names.reverse()
        track_ids.reverse()

    print("found tracks:", track_names, "\n\n")
    return track_names, artist_names, track_ids



def _is_liked_songs(playlist_name):
    return playlist_name == "Lieblingslieder" or playlist_name == "Liked Songs"



# fetches the first page of tracks for given playlist, return comes with next attribute to load more
def fetch_playlist_results(sp, playlist_name, only_first_n_tracks=None, newest_first=False):
    if _is_liked_songs(playlist_name):
        if only_first_n_tracks is not None:
            page_size = min(only_first_n_tracks, 50)
        else:
            page_size = 50
        
        return sp.current_user_saved_tracks(limit=page_size) # saved tracks are already returned newest-first

    playlist_id = _find_playlist_id(sp, playlist_name)
    if not playlist_id:
        print(f"Playlist '{playlist_name}' not found.")
        return None

    print(f"Playlist '{playlist_name}' found.")

    if only_first_n_tracks is not None:
        page_size = min(only_first_n_tracks, 100)
    else:
        page_size = 100

    # with newest_first only the last n tracks are needed, so start reading there (they get reversed afterwards)
    offset = 0
    if newest_first and only_first_n_tracks is not None:
        total = sp.playlist(playlist_id, fields="items.total")["items"]["total"]
        offset = max(0, total - only_first_n_tracks)

    return sp._get(f"playlists/{playlist_id}/items", limit=page_size, offset=offset)



def _find_playlist_id(sp, playlist_name):
    playlists = sp.current_user_playlists()
    if not playlists:
        print("No playlists found for the current user.")
        return None
    
    target = _normalize_string(playlist_name)
    matches = []

    while True:
        for playlist in playlists['items']:     # are always max 50 items
            if playlist and _normalize_string(playlist['name']) == target:
                matches.append(playlist)

        if playlists['next']:                   # if after a page there are more playlists, this loads the next page and continues searching
            playlists = sp.next(playlists)
        else:
            break

    if not matches:
        return None

    if len(matches) > 1:
        print(f"Warning: {len(matches)} playlists are called '{playlist_name}', using the first one (id {matches[0]['id']}).")

    return matches[0]['id']



def _normalize_string(s):
    s = unicodedata.normalize('NFKD', s)
    s = s.replace('\u00A0', ' ')
    return s.strip().lower()


