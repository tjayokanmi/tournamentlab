import json 
from pathlib import Path


def save_tournament(teams, fixtures, filepath):

    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)


    tournament_data = {
        "teams": teams,
        "fixtures": fixtures
    }

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(tournament_data, file, indent=4)

def load_tournament(filepath):
    filepath = Path(filepath)

    with filepath.open("r", encoding="utf-8") as file:
        tournament_data = json.load(file)
    
    validate_tournament(tournament_data)


    return tournament_data



def validate_tournament(data):
    if not isinstance(data, dict):
        raise ValueError("Tournament data must be a dictionary")

    if set(data.keys()) != {"teams", "fixtures"}:
        raise ValueError("Tournament data must contain exactly teams and fixtures")

    if not isinstance(data["teams"], dict):
        raise ValueError("Teams must be stored as a dictionary")

    if not isinstance(data["fixtures"], dict):
        raise ValueError("Fixtures must be stored as a dictionary")

    if not 4 <= len(data["teams"]) <= 8:
        raise ValueError("Tournament must have between 4 and 8 teams")

    return data
    
import re


def validate_teams(teams):
    if not isinstance(teams, dict):
        raise ValueError("Teams must be stored as a dictionary")

    seen_names = set()

    for team_id, team in teams.items():
        if not isinstance(team, dict):
            raise ValueError("The team record must be a dictionary")

        if set(team.keys()) != {"id", "name"}:
            raise ValueError("Every record must contain exactly id and name")

        if team["id"] != team_id:
            raise ValueError("Record ID must match its dictionary key")

        if not isinstance(team_id, str) or not re.fullmatch(r"TM\d{3}", team_id):
            raise ValueError("Team ID must follow the TM001 format")

        name = team["name"]

        if not isinstance(name, str):
            raise ValueError("Team name must be a string")

        if not 2 <= len(name.strip()) <= 30:
            raise ValueError("Team name must be between 2 and 30 characters")

        normalized_name = name.strip().casefold()

        if normalized_name in seen_names:
            raise ValueError("Team names must be unique")

        seen_names.add(normalized_name)
        
# def validate_fixtures(fixtures, teams):
    