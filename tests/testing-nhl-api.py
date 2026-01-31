from nhlpy import NHLClient

client = NHLClient()



schedule = client.schedule.team_weekly_schedule(team_abbr="TOR")
for game in schedule:
        print(f"Next game found: {game['id']}")
        print(game["id"])
        print(game["gameDate"])
        print(game["venue"])
        print(game["startTimeUTC"])
# Get all teams
teams = client.teams.teams()
print(teams)

# # Sort teams alphabetically by name
# teams_sorted = sorted(teams, key=lambda team: team["name"])

# # Print each team's name, abbreviation, and franchise_id
# for team in teams_sorted:
#     name = team["name"]
#     abbr = team["abbr"]
#     franchise_id = team["franchise_id"]
#     print(f"{name} ({abbr}) - Franchise ID: {franchise_id}")



