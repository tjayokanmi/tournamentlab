
import json
import re
from pathlib import Path


def save_tournament(teams, fixtures, filepath):
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    tournament_data = {
        "teams": teams,
        "fixtures": fixtures
    }
    validate_tournament(tournament_data)
    with filepath.open("w", encoding="utf-8") as file:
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
        raise ValueError(
            "Tournament data must contain exactly teams and fixtures"
        )

    teams = data["teams"]
    fixtures = data["fixtures"]

    if not isinstance(teams, dict):
        raise ValueError("Teams must be stored as a dictionary")

    if not isinstance(fixtures, dict):
        raise ValueError("Fixtures must be stored as a dictionary")

    if not 4 <= len(teams) <= 8:
        raise ValueError("Tournament must have between 4 and 8 teams")

    validate_teams(teams)
    validate_fixtures(fixtures, teams)
    validate_fixture_schedule(fixtures, teams)

    return data


def validate_teams(teams):
    if not isinstance(teams, dict):
        raise ValueError("Teams must be stored as a dictionary")

    seen_names = set()

    for team_id, team in teams.items():
        if not isinstance(team, dict):
            raise ValueError("The team record must be a dictionary")

        if set(team.keys()) != {"id", "name"}:
            raise ValueError(
                "Every record must contain exactly id and name"
            )

        if team["id"] != team_id:
            raise ValueError("Record ID must match its dictionary key")

        if not isinstance(team_id, str) or not re.fullmatch(
            r"TM\d{3}", team_id
        ):
            raise ValueError("Team ID must follow the TM001 format")

        name = team["name"]

        if not isinstance(name, str):
            raise ValueError("Team name must be a string")

        if not 2 <= len(name.strip()) <= 30:
            raise ValueError(
                "Team name must be between 2 and 30 characters"
            )

        normalized_name = name.strip().casefold()

        if normalized_name in seen_names:
            raise ValueError("Team names must be unique")

        seen_names.add(normalized_name)


def validate_fixtures(fixtures, teams):
    """Validate fixture records and their relationships with registered teams."""

    if not isinstance(fixtures, dict):
        raise ValueError("Fixtures must be stored as a dictionary")

    if not isinstance(teams, dict):
        raise ValueError("Teams must be stored as a dictionary")

    seen_pairs = set()

    required_fields = {
        "id",
        "home_id",
        "away_id",
        "status",
        "home_score",
        "away_score"
    }

    for fixture_id, fixture in fixtures.items():
        if not isinstance(fixture, dict):
            raise ValueError(
                "Every fixture record must be a dictionary"
            )

        if set(fixture.keys()) != required_fields:
            raise ValueError(
                "Every fixture must contain exactly the six required fields"
            )

        if not isinstance(fixture_id, str) or not re.fullmatch(
            r"M\d{3}", fixture_id
        ):
            raise ValueError("Fixture ID must follow the M001 format")

        if fixture["id"] != fixture_id:
            raise ValueError(
                "Fixture ID must match its dictionary key"
            )

        home_id = fixture["home_id"]
        away_id = fixture["away_id"]

        if not isinstance(home_id, str) or not isinstance(away_id, str):
            raise ValueError("Team IDs must be strings")

        if home_id not in teams or away_id not in teams:
            raise ValueError("Fixture references an unknown team")

        if home_id == away_id:
            raise ValueError("A team cannot play against itself")

        pair = frozenset((home_id, away_id))

        if pair in seen_pairs:
            raise ValueError("Duplicate fixture matchup detected")

        seen_pairs.add(pair)

        status = fixture["status"]

        if not isinstance(status, str) or status not in {
            "pending", "played", "cancelled"
        }:
            raise ValueError("Invalid fixture status")

        home_score = fixture["home_score"]
        away_score = fixture["away_score"]

        if status in {"pending", "cancelled"}:
            if home_score is not None or away_score is not None:
                raise ValueError(
                    "Pending and cancelled fixtures must have no scores"
                )

        elif status == "played":
            for score in (home_score, away_score):
                if type(score) is not int or score < 0:
                    raise ValueError(
                        "Played fixture scores must be nonnegative integers"
                    )


def validate_fixture_schedule(fixtures, teams):
    """Ensure fixtures form a complete round-robin schedule."""

    expected_fixture_count = len(teams) * (len(teams) - 1) // 2

    if not fixtures:
        return

    if len(fixtures) != expected_fixture_count:
        raise ValueError(
            "Fixture schedule must contain every possible matchup"
        )
