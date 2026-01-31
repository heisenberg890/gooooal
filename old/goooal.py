import time
from nhlpy import NHLClient

LEAFS_TEAM_ID = 29
POLL_INTERVAL = 5  # seconds

client = NHLClient()


def get_next_leafs_game():
    schedule = client.schedule.team_weekly_schedule(team_abbr="CBJ")
    for game in schedule:
        print(game["id"])
        return game["id"]

    return None


def wait_for_game_to_start(game_id):
    print("Waiting for Leafs game to start...")

    while True:
        scores = client.game_center.daily_scores()

        for game in scores.get("games", []):
            print(game["gameState"])
            print(game["id"] )
            print(game_id)
            if game["id"] == game_id and game["gameState"] == "LIVE":
                print("🏒 Game is LIVE!")
                return

        time.sleep(30)



def watch_for_leafs_goals(game_id):
    seen_goal_ids = set()

    while True:
        # print("Watching...")

        play_by_play = client.game_center.play_by_play(game_id=game_id)

        for play in play_by_play.get("plays", []):
            if play.get("typeDescKey") != "goal":
                continue

            details = play.get("details", {})
            scoring_team_id = details.get("eventOwnerTeamId")

            if scoring_team_id != LEAFS_TEAM_ID:
                continue

            goal_id = play.get("eventId")

            if goal_id not in seen_goal_ids:
                seen_goal_ids.add(goal_id)
                print("GOOOALL")

        # stop once game ends
        scores = client.game_center.daily_scores()
        for game in scores.get("games", []):
            if game["id"] == game_id and game["gameState"] == "FINAL":
                print("Game over.")
                return

        time.sleep(POLL_INTERVAL)



def main():
    print("Looking for next Maple Leafs game...")
    game_pk = get_next_leafs_game()

    if not game_pk:
        print("No upcoming Leafs games found.")
        return

    wait_for_game_to_start(game_pk)
    watch_for_leafs_goals(game_pk)


if __name__ == "__main__":
    main()
