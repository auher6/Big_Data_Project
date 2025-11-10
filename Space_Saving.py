import time
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from nba_api.stats.endpoints import playergamelog
from nba_api.stats.static import players

def fetch_player_30pt_games(player, season="2022-23"):
    """Fetch 30+ point games for a single player"""
    try:
        gamelog = playergamelog.PlayerGameLog(
            player_id=player['id'],
            season=season
        )
        games_df = gamelog.get_data_frames()[0]
        games_30plus = games_df[games_df['PTS'] >= 30]
        count = len(games_30plus)
        
        if count > 0:
            return (player['full_name'], count)
        return None
        
    except Exception as e:
        print(f"Error fetching {player['full_name']}: {e}")
        return None

def fetch_30pt_games_parallel(season="2022-23", max_players=None, max_workers=10):
    """
    Fetch 30+ point games using parallel requests.
    max_workers controls how many simultaneous requests (5-10 is safe).
    """
    all_players = players.get_active_players()
    
    if max_players:
        all_players = all_players[:max_players]
    
    stream_list = []
    total = len(all_players)
    completed = 0
    
    print(f"Fetching game logs for {total} active players...")
    print(f"Using {max_workers} parallel workers\n")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_player = {
            executor.submit(fetch_player_30pt_games, player, season): player 
            for player in all_players
        }
        
        for future in as_completed(future_to_player):
            completed += 1
            player = future_to_player[future]
            
            try:
                result = future.result()
                if result:
                    player_name, count = result
                    print(f"[{completed}/{total}] {player_name}: {count} games with 30+ pts")
                    stream_list.extend([player_name] * count)
                else:
                    print(f"[{completed}/{total}] {player['full_name']}: no 30+ pt games")
                    
            except Exception as e:
                print(f"[{completed}/{total}] {player['full_name']}: ERROR - {e}")
    
    return stream_list

def space_saving(stream, k):
    """
    Space Saving algorithm for finding heavy hitters in a stream.
    
    Maintains exactly k counters with (item, count, error) tuples.
    When a new item arrives:
    - If item exists, increment its count
    - If space available (< k items), add new item with count=1, error=0
    - Otherwise, replace minimum count item, inheriting its error
    
    Args:
        stream: Iterator or list of items
        k: Number of counters to maintain
    
    Returns: 
        dict of {item: (count, error)} for the k monitored items
    """
    counters = {}  # {item: (count, error)}
    
    for item in stream:
        if item in counters:
            # Item already tracked - increment count
            count, error = counters[item]
            counters[item] = (count + 1, error)
        elif len(counters) < k:
            # Space available - add new item
            counters[item] = (1, 0)
        else:
            # Replace item with minimum count
            min_item = min(counters.items(), key=lambda x: x[1][0])
            min_key = min_item[0]
            min_count, min_error = min_item[1]
            
            # Remove minimum and add new item with inherited count
            del counters[min_key]
            counters[item] = (min_count + 1, min_count)
    
    return counters

if __name__ == "__main__":
    season = "2022-23"
    MAX_PLAYERS = 35  # None = all players, or set a number for testing
    MAX_WORKERS = 3   # Number of parallel requests (5-15 is safe)
    
    print(f"{'='*70}")
    print(f"Space Saving Algorithm - NBA 30+ Point Games")
    print(f"Season: {season}")
    print(f"{'='*70}\n")
    
    # Fetch data
    print("STEP 1: Fetching data from NBA API...")
    start_fetch = time.time()
    stream_list = fetch_30pt_games_parallel(
        season=season, 
        max_players=MAX_PLAYERS,
        max_workers=MAX_WORKERS
    )
    end_fetch = time.time()
    
    if not stream_list:
        print("\n❌ No 30+ point games found!")
        sys.exit(1)
    
    print(f"\n✓ Data fetched in {end_fetch - start_fetch:.2f} seconds")
    print(f"✓ Collected {len(stream_list)} instances of 30+ point games\n")
    
    # Run Space Saving algorithm
    k = 10  # Track top-k items
    
    print(f"{'='*70}")
    print(f"STEP 2: Running Space Saving algorithm with k={k}")
    print(f"{'='*70}\n")
    
    start_algo = time.time()
    estimated = space_saving(stream_list, k)
    end_algo = time.time()
    
    print(f"Algorithm completed in {end_algo - start_algo:.6f} seconds")
    print(f"Memory used (counters dict): {sys.getsizeof(estimated)} bytes")
    print(f"Items tracked: {len(estimated)}\n")
    
    # Get exact counts for comparison
    exact = Counter(stream_list)
    
    # Calculate accuracy
    top_true = set([item for item, _ in exact.most_common(k)])
    top_est = set([item for item, (count, error) in 
                   sorted(estimated.items(), key=lambda x: x[1][0], reverse=True)[:k]])
    overlap = len(top_true & top_est)
    accuracy = overlap / len(top_true) * 100 if top_true else 0.0
    
    # Display results
    print(f"{'='*70}")
    print("ESTIMATED Heavy Hitters (Space Saving)")
    print(f"{'='*70}")
    print(f"{'Player':<30} {'Count':<8} {'Error':<8}")
    print(f"{'-'*50}")
    for player, (count, error) in sorted(estimated.items(), key=lambda x: x[1][0], reverse=True):
        print(f"{player:<30} {count:<8} ±{error:<7}")
    
    print(f"\n{'='*70}")
    print("ACTUAL Top Players (Exact Count)")
    print(f"{'='*70}")
    for player, count in exact.most_common(k):
        print(f"  {player:30s} : {count} games")
    
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"Top-{k} accuracy: {accuracy:.1f}% ({overlap}/{len(top_true)} correct)")
    print(f"Algorithm time: {end_algo - start_algo:.6f}s")
    print(f"Total time: {end_fetch - start_fetch + end_algo - start_algo:.2f}s")
    print(f"  - Data fetching: {end_fetch - start_fetch:.2f}s")
    print(f"  - Space Saving: {end_algo - start_algo:.6f}s")
    
    print(f"\nDataset Statistics:")
    print(f"  Total 30+ point games: {len(stream_list)}")
    print(f"  Unique players: {len(exact)}")
    print(f"  Most 30+ pt games: {exact.most_common(1)[0][1]} by {exact.most_common(1)[0][0]}")
    print(f"{'='*70}")