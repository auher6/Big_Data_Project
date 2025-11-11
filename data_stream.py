import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from nba_api.stats.endpoints import playergamelog
from nba_api.stats.static import players

def fetch_player_30pt_games(player, season="2023-24"):
    """Fetch 30+ point games for a single player with safe handling."""
    try:
        gamelog = playergamelog.PlayerGameLog(player_id=player['id'], season=season)
        games_df = gamelog.get_data_frames()[0]

        if games_df.empty:
            return None

        #Define points we are testing for
        games_30plus = games_df[games_df['PTS'] >= 30]
        count = len(games_30plus)

        #To prevent timeout errors
        time.sleep(0.5)
        if count > 0:
            return (player['full_name'], count)
        return None

    except Exception as e:
        print(f"Error fetching {player['full_name']}: {e}")
        return None


def fetch_30pt_games_parallel(season="2022-23", num_players=30, max_workers=5):
    """Fetch 30+ point games for the first `num_players` active players in parallel."""
    all_players = players.get_active_players()[:num_players]
    stream_list = []
    total = len(all_players)

    print(f"Fetching game logs for {total} active players using {max_workers} workers...\n")

    #Parallel threading for reduced runtime
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_player = {
            executor.submit(fetch_player_30pt_games, player, season): player
            for player in all_players
        }

        #For every player, add the count and output the amount of 30 point games
        for i, future in enumerate(as_completed(future_to_player), start=1):
            player = future_to_player[future]
            try:
                result = future.result()
                if result:
                    player_name, count = result
                    print(f"[{i}/{total}] {player_name}: {count} games with 30+ pts")
                    stream_list.extend([player_name] * count)
                else:
                    print(f"[{i}/{total}] {player['full_name']}: no 30+ pt games")
            except Exception as e:
                print(f"[{i}/{total}] {player['full_name']}: ERROR - {e}")

    return stream_list
