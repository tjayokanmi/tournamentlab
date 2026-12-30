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
    

def validate_teams(teams):
    

def validate_fixtures(fixtures, teams):
    