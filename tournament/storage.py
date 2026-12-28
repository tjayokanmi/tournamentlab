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

    return tournament_data


