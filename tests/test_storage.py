import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy


from tournament.storage import save_tournament, load_tournament, validate_tournament, validate_teams, validate_fixtures, validate_fixture_schedule



def make_fixture_schedule():
    matchups = [
        ("TM001", "TM002"),
        ("TM001", "TM003"),
        ("TM001", "TM004"),
        ("TM002", "TM003"),
        ("TM002", "TM004"),
        ("TM003", "TM004")
    ]

    fixtures = {}

    for number, (home_id, away_id) in enumerate(matchups, start=1):
        fixture_id = f"M{number:03d}"

        fixtures[fixture_id] = {
            "id": fixture_id,
            "home_id": home_id,
            "away_id": away_id,
            "status": "pending",
            "home_score": None,
            "away_score": None
        }

    return fixtures

class TestSaveTournament(unittest.TestCase):

    def test_save_tournament(self):
        teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"},
            "TM003": {"id": "TM003", "name": "Golden Eagles"},
            "TM004": {"id": "TM004", "name": "Black Panthers"},
        }

        # fixtures = {
        #     "M001": {
        #         "id": "M001",
        #         "home_id": "TM001",
        #         "away_id": "TM002",
        #         "status": "played",
        #         "home_score": 3,
        #         "away_score": 1
        #     }
        # }

        fixtures = {}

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
                "TM002": {"id": "TM002", "name": "Blue Hawks"},
                "TM003": {"id": "TM003", "name": "Golden Eagles"},
                "TM004": {"id": "TM004", "name": "Black Panthers"},
            }
            
            fixtures = {}
            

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
            "TM002": {"id": "TM002", "name": "Blue Hawks"},
            "TM003": {"id": "TM003", "name": "Golden Eagles"},
            "TM004": {"id": "TM004", "name": "Black Panthers"}
        }

        self.fixtures = make_fixture_schedule()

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

    def setUp(self):
        self.teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"},
            "TM003": {"id": "TM003", "name": "Golden Eagles"},
            "TM004": {"id": "TM004", "name": "Black Panthers"}
        }

        self.fixtures = make_fixture_schedule()

        self.tournament_data = {
            "teams": self.teams,
            "fixtures": self.fixtures
        }

    
    def test_valid_tournament(self):
        result = validate_tournament(self.tournament_data)
        self.assertEqual(result, self.tournament_data)

    def test_data_is_not_dictionary(self):
        with self.assertRaises(ValueError):
            validate_tournament([])

    def test_missing_fixtures_key(self):
        data = {"teams": self.teams}

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_unexpected_top_level_key(self):
        data = {
            "teams": self.teams,
            "fixtures": self.fixtures,
            "players": {}
        }

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_teams_is_not_dictionary(self):
        data = {
            "teams": [],
            "fixtures": self.fixtures
        }

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_fixtures_is_not_dictionary(self):
        data = {
            "teams": self.teams,
            "fixtures": []
        }

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_tournament_with_three_teams_rejected(self):
        data = {
            "teams": dict(list(self.teams.items())[:3]),
            "fixtures": self.fixtures
        }

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_tournament_with_nine_teams_rejected(self):
        teams = self.teams.copy()

        for number in range(5, 10):
            team_id = f"TM{number:03d}"
            teams[team_id] = {
                "id": team_id,
                "name": f"Team {number}"
            }

        data = {
            "teams": teams,
            "fixtures": self.fixtures
        }

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_invalid_team_record_rejected(self):
        data = deepcopy(self.tournament_data)

        data["teams"]["TM001"]["name"] = 123

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_invalid_fixture_record_rejected(self):
        data = deepcopy(self.tournament_data)

        data["fixtures"]["M001"]["status"] = "finished"

        with self.assertRaises(ValueError):
            validate_tournament(data)

    def test_empty_fixture_schedule_is_valid(self):
        data = deepcopy(self.tournament_data)
        data["fixtures"] = {}

        self.assertEqual(validate_tournament(data), data)


    def test_incomplete_fixture_schedule_rejected(self):
        data = deepcopy(self.tournament_data)

        data["fixtures"] = dict(list(self.fixtures.items())[:2])

        with self.assertRaises(ValueError):
            validate_tournament(data)


    def test_complete_fixture_schedule_is_valid(self):
        data = deepcopy(self.tournament_data)

        data["fixtures"] = make_fixture_schedule()

        self.assertEqual(validate_tournament(data), data)

class TestValidateTeams(unittest.TestCase):

    def setUp(self):
        self.teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"},
            "TM003": {"id": "TM003", "name": "Golden Eagles"},
            "TM004": {"id": "TM004", "name": "Black Panthers"}
        }

    def test_valid_teams(self):
        result = validate_teams(self.teams)
        self.assertIsNone(result)

    def test_teams_is_not_dictionary(self):
        teams = ()

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_team_record_is_not_dictionary(self):
        teams = self.teams.copy()
        teams["TM001"] = "Red Comets"

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_team_record_missing_field(self):
        teams = deepcopy(self.teams)
        del teams["TM004"]["name"]

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_team_record_has_unexpected_field(self):
        teams = deepcopy(self.teams)
        teams["TM001"]["win"] = 8

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_team_id_does_not_match_dictionary_key(self):
        teams = deepcopy(self.teams)
        teams["TM001"]["id"] = "TM999"

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_invalid_team_id_format(self):
        teams = deepcopy(self.teams)
        teams["TM001"]["id"] = "TEAM001"
        teams["TM001"]["id"] = teams["TM001"]["id"]

        # Change both the dictionary key and record ID.
        teams["TEAM001"] = teams.pop("TM001")
        teams["TEAM001"]["id"] = "TEAM001"

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_team_name_is_not_string(self):
        teams = deepcopy(self.teams)
        teams["TM001"]["name"] = 123

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_team_name_too_short(self):
        teams = deepcopy(self.teams)
        teams["TM001"]["name"] = "A"

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_team_name_too_long(self):
        teams = deepcopy(self.teams)
        teams["TM001"]["name"] = "A" * 31

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_duplicate_team_names_case_insensitive(self):
        teams = deepcopy(self.teams)
        teams["TM002"]["name"] = "RED COMETS"

        with self.assertRaises(ValueError):
            validate_teams(teams)

    def test_validation_does_not_modify_teams(self):
        original_teams = deepcopy(self.teams)

        validate_teams(self.teams)

        self.assertEqual(self.teams, original_teams)


class TestValidateFixtures(unittest.TestCase):

    def setUp(self):
        self.teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"},
            "TM003": {"id": "TM003", "name": "Golden Eagles"},
            "TM004": {"id": "TM004", "name": "Black Panthers"}
        }

        self.fixtures = {
            "M001": {
                "id": "M001",
                "home_id": "TM001",
                "away_id": "TM002",
                "status": "played",
                "home_score": 3,
                "away_score": 1
            },
            "M002": {
                "id": "M002",
                "home_id": "TM003",
                "away_id": "TM004",
                "status": "pending",
                "home_score": None,
                "away_score": None
            }
        }

    # 1. Valid data

    def test_valid_fixtures(self):
        result = validate_fixtures(self.fixtures, self.teams)
        self.assertIsNone(result)

    # 2. Container validation

    def test_fixtures_is_not_dictionary(self):
        with self.assertRaises(ValueError):
            validate_fixtures([], self.teams)

    def test_teams_is_not_dictionary(self):
        with self.assertRaises(ValueError):
            validate_fixtures(self.fixtures, [])

    # 3. Fixture record structure

    def test_fixture_record_is_not_dictionary(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"] = "Invalid fixture"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_fixture_missing_field(self):
        fixtures = deepcopy(self.fixtures)
        del fixtures["M001"]["home_score"]

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_fixture_has_unexpected_field(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["venue"] = "Main Stadium"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    # 4. Fixture ID validation

    def test_fixture_id_does_not_match_dictionary_key(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["id"] = "M003"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_invalid_fixture_id_format(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["MATCH001"] = fixtures.pop("M001")
        fixtures["MATCH001"]["id"] = "MATCH001"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    # 5. Team reference validation

    def test_home_team_does_not_exist(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["home_id"] = "TM999"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_away_team_does_not_exist(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["away_id"] = "TM999"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_team_cannot_play_itself(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["away_id"] = "TM001"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    # 6. Duplicate matchup validation

    def test_duplicate_matchup_rejected(self):
        fixtures = deepcopy(self.fixtures)

        fixtures["M003"] = {
            "id": "M003",
            "home_id": "TM002",
            "away_id": "TM001",
            "status": "pending",
            "home_score": None,
            "away_score": None
        }

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    # 7. Status validation

    def test_invalid_fixture_status(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["status"] = "finished"

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    # 8. Pending and cancelled score validation

    def test_pending_fixture_with_scores_rejected(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M002"]["home_score"] = 2

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_cancelled_fixture_with_scores_rejected(self):
        fixtures = deepcopy(self.fixtures)

        fixtures["M002"]["status"] = "cancelled"
        fixtures["M002"]["home_score"] = 2

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    # 9. Played score validation

    def test_played_fixture_with_negative_score(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["home_score"] = -1

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_played_fixture_with_float_score(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["home_score"] = 2.5

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    def test_played_fixture_with_boolean_score(self):
        fixtures = deepcopy(self.fixtures)
        fixtures["M001"]["home_score"] = True

        with self.assertRaises(ValueError):
            validate_fixtures(fixtures, self.teams)

    # 10. Data integrity

    def test_validation_does_not_modify_fixtures(self):
        original_fixtures = deepcopy(self.fixtures)

        validate_fixtures(self.fixtures, self.teams)

        self.assertEqual(self.fixtures, original_fixtures)
