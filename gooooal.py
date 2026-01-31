import time
from nhlpy import NHLClient
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from play_horns import play_random_mp3, play_sad_mp3, play_game_start_mp3

TEAM_ID = 29  # ID of the team being tracked 10 for LEAFS
TEAM_ABBR = "CBJ" # Abbreviation of the team we want to track
POLL_INTERVAL = 5  # seconds
GOAL_INTERVAL = 5 # amount of time to show the goal lights before switching back in seconds
GOAL_SOUND_TIME = 15 # time the goal sounds should be played
GAME_START_SOUND_TIME = 36 # time to play the intro song
CHECK_NEXT_GAME_INTERVAL = 60  # seconds between checking for next game
STOP_TIMER = True # should the sound be limited


MP3_PATH = r'media/goalhorns'       # folder with MP3s
SAD_MP3_PATH = r'media/sad_sounds'
GAME_START_SONG_PATH = r'media/game_start'
CAST_NAME = "Kitchen display"   # Google Home name

client = NHLClient()


def get_next_leafs_game():
    schedule = client.schedule.team_weekly_schedule(team_abbr=TEAM_ABBR)
    for game in schedule:
        print(f"Next game found: {game['id']}")
        # returning the first game that comes up because that is the next game being played
        return game["id"]
    return None


def wait_for_game_to_start(game_id):
    print(f"Waiting for game {game_id} to start...")

    while True:
        scores = client.game_center.daily_scores()
        for game in scores.get("games", []):

            if game["id"] == game_id and game["gameState"] == "LIVE":
                light_change('live')
                play_game_start_mp3(GAME_START_SONG_PATH, CAST_NAME, GAME_START_SOUND_TIME, STOP_TIMER)
                print("🏒 Game is LIVE!")
                return
            
        time.sleep(30)


def watch_for_leafs_goals(game_id):
    seen_goal_ids = set()
    
    while True:
        play_by_play = client.game_center.play_by_play(game_id=game_id)

        for play in play_by_play.get("plays", []):
            if play.get("typeDescKey") != "goal":
                continue

            details = play.get("details", {})
            scoring_team_id = details.get("eventOwnerTeamId")
            goal_id = play.get("eventId")
            
            if goal_id not in seen_goal_ids:
                # add goal to list of goals seen
                seen_goal_ids.add(goal_id)
                # play sad music if we are scored on
                if scoring_team_id != TEAM_ID:
                    light_change('off')
                    play_sad_mp3(SAD_MP3_PATH, CAST_NAME, GOAL_SOUND_TIME, STOP_TIMER)
                    time.sleep(5)
                    light_change('live')
                    continue

                # goal, show goal lights
                play_random_mp3(MP3_PATH, CAST_NAME, GOAL_SOUND_TIME, STOP_TIMER)
                light_change('goal')
                # wait a bit to bask
                time.sleep(GOAL_INTERVAL)
                # switch back to game on lights
                light_change('live')
                print("====================   GOOOALL  =========================")

        # stop once game ends
        scores = client.game_center.daily_scores()
        for game in scores.get("games", []):
            if game["id"] == game_id and game["gameState"] == "FINAL":
                light_change('normal')
                print("Game over.")
                # Get current time in Eastern Time
                now_et = datetime.now(ZoneInfo("America/New_York"))

                if now_et.hour >= 22:  # 10 PM or later
                    light_change('off')
                return

        time.sleep(POLL_INTERVAL)

# self explanitory
def light_change(state):
    on = True;
    ps = 1;
    match state:
        case 'normal':
            on = True
            ps = 1
        case 'live':
            on = True
            ps = 2
        case 'goal':
            on = True
            ps = 6
        case 'off':
            on = False
            ps = 1

    payload = {
        "on": on,
        "ps": ps

    }
    # WLED device IP
    wled_ip = "192.168.2.104"

    # API endpoint
    url = f"http://{wled_ip}/json/state"
    try:
        response = requests.post(url, json=payload, timeout=5)
        # Raises an error for bad responses
        response.raise_for_status()  
        print("WLED updated successfully!")

        # prints WLED state after update
        # print("Response:", response.json())  

    except requests.exceptions.RequestException as e:
        print("Error communicating with WLED:", e)


def main_loop():
    # turns the lights on - probably not required
    light_change('on')

    # play_sad_mp3(SAD_MP3_FOLDER, CAST_NAME, GOAL_SOUND_TIME, False)
    # play_random_mp3(MP3_FOLDER, CAST_NAME, GOAL_SOUND_TIME, STOP_TIMER)
    # play_game_start_mp3(GAME_START_SONG_PATH, CAST_NAME, GAME_START_SOUND_TIME, STOP_TIMER)
    try:
        while True:
            print("Looking for next game...")
            game_id = get_next_leafs_game()

            if game_id:
                wait_for_game_to_start(game_id)
                watch_for_leafs_goals(game_id)
                print("Looking for the next game after this one...")
            else:
                print("No upcoming games found, checking again soon...")

            time.sleep(CHECK_NEXT_GAME_INTERVAL)
    except KeyboardInterrupt:
        now_et = datetime.now(ZoneInfo("America/New_York"))
        if now_et.hour >= 22:  # 10 PM or later
            light_change('off')
        else:
            light_change('on')
        print("\nShutting down cleanly and shutting off lights")


if __name__ == "__main__":
    main_loop()
