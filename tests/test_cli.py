
import io
import tempfile
import unittest

from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tournament.cli import (
    display_menu,
    handle_register_team,
    handle_generate_fixtures,
    handle_view_fixtures,
    handle_record_result,
    handle_view_standings,
    handle_view_champion,
    handle_save_tournament,
    handle_load_tournament,
    get_data_filepath,
)
from tournament.fixtures import generate_fixtures


class CLITestCase(unittest.TestCase):
    """Shared setup and output capture for CLI tests."""

    def setUp(self):
        self.teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"},
            "TM003": {"id": "TM003", "name": "Golden Eagles"},
            "TM004": {"id": "TM004", "name": "Black Panthers"},
        }

        self.fixtures = {}

    def capture_output(self, function, *args):
        """Capture output produced by a CLI handler."""

        output = io.StringIO()

        with redirect_stdout(output):
            function(*args)

        return output.getvalue()


# --------------------------------------------------
# MENU TESTS
# --------------------------------------------------

class TestDisplayMenu(CLITestCase):

    def test_display_menu(self):
        output = self.capture_output(display_menu)

        self.assertIn("TOURNAMENTLAB", output)
        self.assertIn("1. Register team", output)
        self.assertIn("8. Load tournament", output)
        self.assertIn("9. Exit", output)


# --------------------------------------------------
# TEAM REGISTRATION TESTS
# --------------------------------------------------

class TestHandleRegisterTeam(CLITestCase):

    @patch("builtins.input", return_value="Silver Strikers")
    def test_register_team_successfully(self, mock_input):
        output = self.capture_output(
            handle_register_team,
            self.teams,
            self.fixtures
        )

        self.assertEqual(len(self.teams), 5)
        self.assertIn("TM005", self.teams)
        self.assertEqual(
            self.teams["TM005"]["name"],
            "Silver Strikers"
        )
        self.assertIn("registered successfully", output)

    @patch("builtins.input", return_value="Red Comets")
    def test_reject_duplicate_team_name(self, mock_input):
        output = self.capture_output(
            handle_register_team,
            self.teams,
            self.fixtures
        )

        self.assertEqual(len(self.teams), 4)
        self.assertIn("Registration failed", output)

    @patch("builtins.input", return_value="A")
    def test_reject_invalid_team_name(self, mock_input):
        output = self.capture_output(
            handle_register_team,
            self.teams,
            self.fixtures
        )

        self.assertEqual(len(self.teams), 4)
        self.assertIn("Registration failed", output)

    def test_reject_registration_after_fixtures_generated(self):
        self.fixtures = generate_fixtures(self.teams)

        output = self.capture_output(
            handle_register_team,
            self.teams,
            self.fixtures
        )

        self.assertEqual(len(self.teams), 4)
        self.assertIn("Cannot register teams", output)

    def test_reject_registration_when_maximum_reached(self):
        for number in range(5, 9):
            team_id = f"TM00{number}"
            self.teams[team_id] = {
                "id": team_id,
                "name": f"Team {number}"
            }

        with patch("builtins.input") as mock_input:
            output = self.capture_output(
                handle_register_team,
                self.teams,
                self.fixtures
            )

        mock_input.assert_not_called()
        self.assertEqual(len(self.teams), 8)
        self.assertIn("maximum of 8 teams", output)


# --------------------------------------------------
# FIXTURE GENERATION TESTS
# --------------------------------------------------

class TestHandleGenerateFixtures(CLITestCase):

    def test_generate_fixtures_successfully(self):
        output = self.capture_output(
            handle_generate_fixtures,
            self.teams,
            self.fixtures
        )

        self.assertEqual(len(self.fixtures), 6)
        self.assertIn("Fixtures generated successfully", output)
        self.assertIn("Total fixtures: 6", output)

    def test_reject_generating_fixtures_twice(self):
        self.fixtures = generate_fixtures(self.teams)
        original_fixtures = self.fixtures.copy()

        output = self.capture_output(
            handle_generate_fixtures,
            self.teams,
            self.fixtures
        )

        self.assertEqual(self.fixtures, original_fixtures)
        self.assertIn("already been generated", output)

    def test_reject_generation_with_insufficient_teams(self):
        teams = {
            "TM001": {"id": "TM001", "name": "Red Comets"},
            "TM002": {"id": "TM002", "name": "Blue Hawks"},
        }

        output = self.capture_output(
            handle_generate_fixtures,
            teams,
            self.fixtures
        )

        self.assertEqual(self.fixtures, {})
        self.assertIn("Unable to generate fixtures", output)


# --------------------------------------------------
# VIEW FIXTURES TESTS
# --------------------------------------------------

class TestHandleViewFixtures(CLITestCase):

    def test_display_no_fixtures_message(self):
        output = self.capture_output(
            handle_view_fixtures,
            self.teams,
            self.fixtures
        )

        self.assertIn("No fixtures have been generated", output)

    def test_display_generated_fixtures(self):
        self.fixtures = generate_fixtures(self.teams)

        output = self.capture_output(
            handle_view_fixtures,
            self.teams,
            self.fixtures
        )

        self.assertIn("TOURNAMENT FIXTURES", output)
        self.assertIn("Red Comets", output)
        self.assertIn("Blue Hawks", output)
        self.assertIn("PENDING", output)
        self.assertIn("Total fixtures: 6", output)

    def test_display_played_fixture_score(self):
        self.fixtures = generate_fixtures(self.teams)

        fixture_id = next(iter(self.fixtures))

        self.fixtures[fixture_id]["status"] = "played"
        self.fixtures[fixture_id]["home_score"] = 2
        self.fixtures[fixture_id]["away_score"] = 1

        output = self.capture_output(
            handle_view_fixtures,
            self.teams,
            self.fixtures
        )

        self.assertIn("2 - 1", output)
        self.assertIn("PLAYED", output)


# --------------------------------------------------
# RECORD RESULT TESTS
# --------------------------------------------------

class TestHandleRecordResult(CLITestCase):

    def setUp(self):
        super().setUp()
        self.fixtures = generate_fixtures(self.teams)

    @patch("builtins.input", side_effect=["M001", "2", "1"])
    def test_record_result_successfully(self, mock_input):
        output = self.capture_output(
            handle_record_result,
            self.fixtures
        )

        self.assertEqual(self.fixtures["M001"]["home_score"], 2)
        self.assertEqual(self.fixtures["M001"]["away_score"], 1)
        self.assertEqual(self.fixtures["M001"]["status"], "played")
        self.assertIn("Match result recorded successfully", output)

    @patch("builtins.input", return_value="M999")
    def test_reject_nonexistent_fixture(self, mock_input):
        output = self.capture_output(
            handle_record_result,
            self.fixtures
        )

        self.assertIn("Fixture not found", output)

    @patch("builtins.input", side_effect=["M001", "-2", "1"])
    def test_reject_negative_score(self, mock_input):
        output = self.capture_output(
            handle_record_result,
            self.fixtures
        )

        self.assertIsNone(self.fixtures["M001"]["home_score"])
        self.assertIsNone(self.fixtures["M001"]["away_score"])
        self.assertEqual(self.fixtures["M001"]["status"], "pending")
        self.assertIn("Unable to record result", output)

    @patch("builtins.input", side_effect=["M001", "abc"])
    def test_reject_non_integer_score(self, mock_input):
        output = self.capture_output(
            handle_record_result,
            self.fixtures
        )

        self.assertEqual(self.fixtures["M001"]["status"], "pending")
        self.assertIn("Unable to record result", output)

    @patch("builtins.input", side_effect=["M001", "2", "1"])
    def test_reject_recording_result_twice(self, mock_input):
        self.fixtures["M001"]["status"] = "played"
        self.fixtures["M001"]["home_score"] = 1
        self.fixtures["M001"]["away_score"] = 0

        output = self.capture_output(
            handle_record_result,
            self.fixtures
        )

        self.assertEqual(self.fixtures["M001"]["home_score"], 1)
        self.assertEqual(self.fixtures["M001"]["away_score"], 0)
        self.assertIn("Unable to record result", output)

    def test_reject_recording_when_no_fixtures_exist(self):
        output = self.capture_output(
            handle_record_result,
            {}
        )

        self.assertIn("No fixtures available", output)


# --------------------------------------------------
# VIEW STANDINGS TESTS
# --------------------------------------------------

class TestHandleViewStandings(CLITestCase):

    def test_reject_viewing_standings_without_teams(self):
        output = self.capture_output(
            handle_view_standings,
            {},
            {}
        )

        self.assertIn("No teams have been registered", output)

    def test_display_standings_before_fixtures_generated(self):
        output = self.capture_output(
            handle_view_standings,
            self.teams,
            self.fixtures
        )

        self.assertIn("LEAGUE STANDINGS", output)
        self.assertIn("Red Comets", output)
        self.assertIn("Blue Hawks", output)
        self.assertIn("Golden Eagles", output)
        self.assertIn("Black Panthers", output)

    def test_display_standings_after_results_recorded(self):
        self.fixtures = generate_fixtures(self.teams)

        for fixture_id, fixture in self.fixtures.items():
            fixture["status"] = "played"
            fixture["home_score"] = 2
            fixture["away_score"] = 1

        output = self.capture_output(
            handle_view_standings,
            self.teams,
            self.fixtures
        )

        self.assertIn("LEAGUE STANDINGS", output)
        self.assertIn("PTS", output)
        self.assertIn("MP", output)


# --------------------------------------------------
# VIEW CHAMPION TESTS
# --------------------------------------------------

class TestHandleViewChampion(CLITestCase):

    def test_reject_viewing_champion_without_teams(self):
        output = self.capture_output(
            handle_view_champion,
            {},
            {}
        )

        self.assertIn("No teams have been registered", output)

    def test_reject_viewing_champion_without_fixtures(self):
        output = self.capture_output(
            handle_view_champion,
            self.teams,
            self.fixtures
        )

        self.assertIn("Fixtures have not been generated", output)

    def test_reject_viewing_champion_before_tournament_completion(self):
        self.fixtures = generate_fixtures(self.teams)

        output = self.capture_output(
            handle_view_champion,
            self.teams,
            self.fixtures
        )

        self.assertIn("tournament is not yet complete", output)
        self.assertIn("Unplayed fixtures remaining: 6", output)

    def test_display_champion_after_all_matches_played(self):
        self.fixtures = generate_fixtures(self.teams)

        for fixture in self.fixtures.values():
            fixture["status"] = "played"
            fixture["home_score"] = 2
            fixture["away_score"] = 0

        output = self.capture_output(
            handle_view_champion,
            self.teams,
            self.fixtures
        )

        self.assertIn("TOURNAMENT CHAMPION", output)
        self.assertIn("Champion:", output)
        self.assertIn("Points:", output)
        self.assertIn("Goal Difference:", output)


# --------------------------------------------------
# SAVE TOURNAMENT TESTS
# --------------------------------------------------

class TestHandleSaveTournament(CLITestCase):

    def test_reject_saving_without_teams(self):
        output = self.capture_output(
            handle_save_tournament,
            {},
            {}
        )

        self.assertIn("No tournament data available", output)

    @patch("tournament.cli.save_tournament")
    @patch("tournament.cli.get_data_filepath")
    def test_save_tournament_successfully(
        self,
        mock_filepath,
        mock_save
    ):
        mock_filepath.return_value = Path("data/tournament.json")

        output = self.capture_output(
            handle_save_tournament,
            self.teams,
            self.fixtures
        )

        mock_save.assert_called_once_with(
            self.teams,
            self.fixtures,
            Path("data/tournament.json")
        )

        self.assertIn("Tournament saved successfully", output)

    @patch(
        "tournament.cli.save_tournament",
        side_effect=ValueError("Invalid tournament data")
    )
    @patch("tournament.cli.get_data_filepath")
    def test_handle_save_validation_error(
        self,
        mock_filepath,
        mock_save
    ):
        mock_filepath.return_value = Path("data/tournament.json")

        output = self.capture_output(
            handle_save_tournament,
            self.teams,
            self.fixtures
        )

        self.assertIn("Unable to save tournament", output)

    @patch(
        "tournament.cli.save_tournament",
        side_effect=OSError("Permission denied")
    )
    @patch("tournament.cli.get_data_filepath")
    def test_handle_save_os_error(
        self,
        mock_filepath,
        mock_save
    ):
        mock_filepath.return_value = Path("data/tournament.json")

        output = self.capture_output(
            handle_save_tournament,
            self.teams,
            self.fixtures
        )

        self.assertIn("Unable to save tournament", output)


# --------------------------------------------------
# LOAD TOURNAMENT TESTS
# --------------------------------------------------

class TestHandleLoadTournament(CLITestCase):

    def test_handle_load_when_file_does_not_exist(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "missing.json"

            with patch(
                "tournament.cli.get_data_filepath",
                return_value=filepath
            ):
                output = self.capture_output(
                    handle_load_tournament,
                    self.teams,
                    self.fixtures
                )

        self.assertIn("No saved tournament found", output)

    def test_load_tournament_successfully(self):
        saved_data = {
            "teams": self.teams.copy(),
            "fixtures": {}
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"
            filepath.touch()

            with (
                patch(
                    "tournament.cli.get_data_filepath",
                    return_value=filepath
                ),
                patch(
                    "tournament.cli.load_tournament",
                    return_value=saved_data
                )
            ):
                output = self.capture_output(
                    handle_load_tournament,
                    {},
                    {}
                )

        self.assertEqual(len(self.teams), 4)
        self.assertIn("Tournament loaded successfully", output)
        self.assertIn("Teams loaded: 4", output)
        self.assertIn("Fixtures loaded: 0", output)

    @patch("builtins.input", return_value="n")
    def test_cancel_loading_tournament(self, mock_input):
        original_teams = self.teams.copy()

        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"
            filepath.touch()

            with (
                patch(
                    "tournament.cli.get_data_filepath",
                    return_value=filepath
                ),
                patch("tournament.cli.load_tournament") as mock_load
            ):
                output = self.capture_output(
                    handle_load_tournament,
                    self.teams,
                    self.fixtures
                )

        mock_load.assert_not_called()
        self.assertEqual(self.teams, original_teams)
        self.assertIn("Loading cancelled", output)

    @patch("builtins.input", return_value="y")
    def test_confirm_loading_replaces_current_data(self, mock_input):
        saved_teams = {
            "TM001": {"id": "TM001", "name": "Saved Team One"},
            "TM002": {"id": "TM002", "name": "Saved Team Two"},
            "TM003": {"id": "TM003", "name": "Saved Team Three"},
            "TM004": {"id": "TM004", "name": "Saved Team Four"},
        }

        saved_data = {
            "teams": saved_teams,
            "fixtures": {}
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"
            filepath.touch()

            with (
                patch(
                    "tournament.cli.get_data_filepath",
                    return_value=filepath
                ),
                patch(
                    "tournament.cli.load_tournament",
                    return_value=saved_data
                )
            ):
                output = self.capture_output(
                    handle_load_tournament,
                    self.teams,
                    self.fixtures
                )

        self.assertEqual(self.teams, saved_teams)
        self.assertNotIn("TM001", self.fixtures)
        self.assertIn("Tournament loaded successfully", output)

    @patch(
        "tournament.cli.load_tournament",
        side_effect=ValueError("Invalid JSON data")
    )
    @patch("builtins.input", return_value="y")
    def test_handle_load_validation_error(
        self,
        mock_input,
        mock_load
    ):
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"
            filepath.touch()

            with patch(
                "tournament.cli.get_data_filepath",
                return_value=filepath
            ):
                output = self.capture_output(
                    handle_load_tournament,
                    self.teams,
                    self.fixtures
                )

        self.assertIn("Unable to load tournament", output)

    @patch(
        "tournament.cli.load_tournament",
        side_effect=OSError("Permission denied")
    )
    @patch("builtins.input", return_value="y")
    def test_handle_load_os_error(
        self,
        mock_input,
        mock_load
    ):
        with tempfile.TemporaryDirectory() as temp_dir:
            filepath = Path(temp_dir) / "tournament.json"
            filepath.touch()

            with patch(
                "tournament.cli.get_data_filepath",
                return_value=filepath
            ):
                output = self.capture_output(
                    handle_load_tournament,
                    self.teams,
                    self.fixtures
                )

        self.assertIn("Unable to load tournament", output)


if __name__ == "__main__":
    unittest.main()
