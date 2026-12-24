import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tournament.storage import save_tournament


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