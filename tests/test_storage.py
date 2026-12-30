import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tournament.storage import save_tournament, load_tournament, validate_tournament


class TestSaveTournament(unittest.TestCase):

    def test_save_tournament(self):
        teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"}
        }

        fixtures = {
            "M001": {
                "id": "M001",
                "home_id": "TM001",
                "away_id": "TM002",
                "status": "played",
                "home_score": 3,
                "away_score": 1
            }
        }

        with TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"

            save_tournament(teams, fixtures, filepath)

            self.assertTrue(filepath.exists())

            with open(filepath, "r", encoding="utf-8") as file:
                loaded_data = json.load(file)

            expected_data = {
                "teams": teams,
                "fixtures": fixtures
            }

            self.assertEqual(loaded_data, expected_data)

    def test_save_tournament_creates_missing_directories(self):
        with TemporaryDirectory() as temp_dir:

            teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"}
            }

            fixtures = {
                "M001": {
                "id": "M001",
                "home_id": "TM001",
                "away_id": "TM002",
                "status": "played",
                "home_score": 3,
                "away_score": 1
            }
            }

            filepath = Path(temp_dir) / "data" / "backups" / "tournament.json"
            save_tournament(teams, fixtures, filepath)

            self.assertTrue(filepath.exists())

            with open(filepath, "r", encoding="utf-8") as file:
                loaded_data = json.load(file)

            expected_data = {
                "teams": teams,
                "fixtures": fixtures
            }

            self.assertEqual(loaded_data, expected_data)

class TestLoadTournament(unittest.TestCase):

    def setUp(self):
        self.teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"}
        }

        self.fixtures = {
            "M001": {
                "id": "M001",
                "home_id": "TM001",
                "away_id": "TM002",
                "status": "played",
                "home_score": 3,
                "away_score": 1
            }
        }

    def test_load_tournament(self):
        with TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"

            save_tournament(self.teams, self.fixtures, filepath)

            loaded_data = load_tournament(filepath)

            expected_data = {
                "teams": self.teams,
                "fixtures": self.fixtures
            }

            self.assertEqual(loaded_data, expected_data)

    def test_load_tournament_contains_teams_and_fixtures(self):
        with TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"

            save_tournament(self.teams, self.fixtures, filepath)

            loaded_data = load_tournament(filepath)

            self.assertIn("teams", loaded_data)
            self.assertIn("fixtures", loaded_data)

    def test_load_tournament_from_existing_json_file(self):
        with TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"

            expected_data = {
                "teams": self.teams,
                "fixtures": self.fixtures
            }

            with filepath.open("w", encoding="utf-8") as file:
                json.dump(expected_data, file, indent=4)

            loaded_data = load_tournament(filepath)

            self.assertEqual(loaded_data, expected_data)
        
class TestValidateTournament(unittest.TestCase):
    def test_valid_tournament_4teams(self):