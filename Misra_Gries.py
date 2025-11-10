import time
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from nba_api.stats.endpoints import playergamelog
from nba_api.stats.static import players

def fetch_player_30pt_games(player, season="2022-23"):
    """Fetch 30+ point games for a single player with safe handling."""
    try:
        gamelog = playergamelog.PlayerGameLog(player_id=player['id'], season=season)
        games_df = gamelog.get_data_frames()[0]

        if games_df.empty:
            return None

        games_30plus = games_df[games_df['PTS'] >= 30]
        count = len(games_30plus)
        
        time.sleep(0.5)  # small delay to avoid throttling
        if count > 0:
            return (player['full_name'], count)
        return None
        
    except Exception as e:
        print(f"Error fetching {player['full_name']}: {e}")
        return None

def fetch_30pt_games_parallel(season="2022-23", num_players=30, max_workers=5):
    """Fetch 30+ point games for the first `num_players` active players in parallel."""
    all_players = players.get_active_players()[:num_players]  # only first num_players
    stream_list = []
    total = len(all_players)
    
    print(f"Fetching game logs for {total} active players using {max_workers} workers...\n")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_player = {
            executor.submit(fetch_player_30pt_games, player, season): player
            for player in all_players
        }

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

def misra_gries(stream, k):
    """Misra–Gries algorithm for finding heavy hitters in a stream."""
    counters = {}
    for item in stream:
        if item in counters:
            counters[item] += 1
        elif len(counters) < k - 1:
            counters[item] = 1
        else:
            to_delete = []
            for key in list(counters.keys()):
                counters[key] -= 1
                if counters[key] == 0:
                    to_delete.append(key)
            for key in to_delete:
                del counters[key]
    return counters

if __name__ == "__main__":
    SEASON = "2022-23"
    NUM_PLAYERS = 25
    MAX_WORKERS = 5
    K = 10  # number of heavy hitters to track
    
    print(f"{'='*70}")
    print(f"Fetching 30+ point games for {NUM_PLAYERS} NBA players in season {SEASON}")
    print(f"{'='*70}\n")
    
    start_fetch = time.time()
    stream_list = fetch_30pt_games_parallel(season=SEASON, num_players=NUM_PLAYERS, max_workers=MAX_WORKERS)
    end_fetch = time.time()
    
    if not stream_list:
        print("\n❌ No 30+ point games found!")
        sys.exit(1)
    
    print(f"\n✓ Data fetched in {end_fetch - start_fetch:.2f} seconds")
    print(f"✓ Collected {len(stream_list)} instances of 30+ point games\n")
    
    print(f"{'='*70}")
    print(f"Running Misra–Gries algorithm with k={K}")
    print(f"{'='*70}\n")
    
    start_algo = time.time()
    estimated = misra_gries(stream_list, K)
    end_algo = time.time()
    
    exact = Counter(stream_list)
    top_true = [item for item, _ in exact.most_common(K - 1)]
    top_est = list(estimated.keys())
    overlap = len(set(top_true) & set(top_est))
    accuracy = overlap / len(top_true) * 100 if top_true else 0.0
    
    print(f"Algorithm completed in {end_algo - start_algo:.6f} seconds")
    print(f"Memory used (counters dict): {sys.getsizeof(estimated)} bytes\n")
    
    print(f"{'='*70}")
    print("RESULTS: Estimated Heavy Hitters (Misra-Gries)")
    print(f"{'='*70}")
    for player, count in sorted(estimated.items(), key=lambda x: x[1], reverse=True):
        print(f"  {player:30s} : {count} games")
    
    print(f"\n{'='*70}")
    print("ACTUAL Top Players (Exact Count)")
    print(f"{'='*70}")
    for player, count in exact.most_common(K):
        print(f"  {player:30s} : {count} games")
    
    print(f"\n{'='*70}")
    print(f"Accuracy: {accuracy:.1f}% (Top-{K-1} overlap)")
    total_time = (end_fetch - start_fetch) + (end_algo - start_algo)
    print(f"Total time: {total_time:.2f}s")
    print(f"  - Data fetching: {end_fetch - start_fetch:.2f}s")
    print(f"  - Algorithm: {end_algo - start_algo:.6f}s")
    print(f"{'='*70}")
