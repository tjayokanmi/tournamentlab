from tournament.teams import register_team
from tournament.fixtures import generate_fixtures
from tournament.fixtures import generate_fixtures, record_result
from tournament.standings import calculate_standings
from tournament.storage import save_tournament
from pathlib import Path
from tournament.storage import save_tournament, load_tournament

def display_menu():
    """Display the main application menu."""

    print("\n" + "=" * 35)
    print("          TOURNAMENTLAB")
    print("=" * 35)

    print("1. Register team")
    print("2. Generate fixtures")
    print("3. View fixtures")
    print("4. Record match result")
    print("5. View standings")
    print("6. View champion")
    print("7. Save tournament")
    print("8. Load tournament")
    print("9. Exit")

    print("=" * 35)

def run():
    """Run the TournamentLab command-line application."""

    teams = {}
    fixtures = {}

    while True:
        display_menu()

        choice = input("Select an option (1-9): ").strip()

        if choice == "1":
            handle_register_team(teams, fixtures)

        elif choice == "2":
            handle_generate_fixtures(teams, fixtures)

        elif choice == "3":
            handle_view_fixtures(teams, fixtures)

        elif choice == "4":
            handle_record_result(fixtures)

        elif choice == "5":
            handle_view_standings(teams, fixtures)

        elif choice == "6":
            handle_view_champion(teams, fixtures)

        elif choice == "7":
            handle_save_tournament(teams, fixtures)

        elif choice == "8":
            handle_load_tournament(teams, fixtures)

        elif choice == "9":
            print("\nThank you for using TournamentLab. Goodbye!")
            break

        else:
            print("\nInvalid selection. Please choose an option between 1 and 9.")
        
def handle_register_team(teams, fixtures):
    """Handle team registration through the CLI."""

    if fixtures:
        print("\nCannot register teams after fixtures have been generated.")
        return

    if len(teams) >= 8:
        print("\nThe tournament already has the maximum of 8 teams.")
        return

    name = input("\nEnter team name: ").strip()

    try:
        team = register_team(name, teams)

    except ValueError as error:
        print(f"\nRegistration failed: {error}")
        return

    print("\nTeam registered successfully!")
    print(f"Team ID: {team['id']}")
    print(f"Team name: {team['name']}")

def handle_generate_fixtures(teams, fixtures):
    """Generate and store the tournament fixtures."""

    if fixtures:
        print("\nFixtures have already been generated.")
        return

    try:
        generated_fixtures = generate_fixtures(teams)

    except ValueError as error:
        print(f"\nUnable to generate fixtures: {error}")
        return

    fixtures.update(generated_fixtures)

    print("\nFixtures generated successfully!")
    print(f"Total fixtures: {len(fixtures)}")

def handle_view_fixtures(teams, fixtures):
    """Display all tournament fixtures."""

    if not fixtures:
        print("\nNo fixtures have been generated yet.")
        return

    print("\n" + "=" * 75)
    print("                         TOURNAMENT FIXTURES")
    print("=" * 75)

    print(
        f"{'ID':<8}"
        f"{'HOME TEAM':<22}"
        f"{'AWAY TEAM':<22}"
        f"{'SCORE':<12}"
        f"{'STATUS':<12}"
    )

    print("-" * 75)

    for fixture_id, fixture in fixtures.items():
        home_team = teams[fixture["home_id"]]["name"]
        away_team = teams[fixture["away_id"]]["name"]

        if fixture["status"] == "played":
            score = (
                f"{fixture['home_score']}"
                f" - "
                f"{fixture['away_score']}"
            )
        else:
            score = "-"

        print(
            f"{fixture_id:<8}"
            f"{home_team:<22}"
            f"{away_team:<22}"
            f"{score:<12}"
            f"{fixture['status'].upper():<12}"
        )

    print("=" * 75)
    print(f"Total fixtures: {len(fixtures)}")

def handle_record_result(fixtures):
    """Collect and record a match result through the CLI."""

    if not fixtures:
        print("\nNo fixtures available. Generate fixtures first.")
        return

    fixture_id = input("\nEnter fixture ID: ").strip()

    if fixture_id not in fixtures:
        print("\nFixture not found.")
        return

    try:
        home_score = int(input("Enter home team score: "))
        away_score = int(input("Enter away team score: "))

        record_result(fixtures, fixture_id, home_score, away_score)

    except ValueError as error:
        print(f"\nUnable to record result: {error}")
        return

    print("\nMatch result recorded successfully!")
    print(f"Fixture: {fixture_id}")
    print(f"Score: {home_score} - {away_score}")

def handle_view_standings(teams, fixtures):
    """Calculate and display the tournament standings."""

    if not teams:
        print("\nNo teams have been registered yet.")
        return

    standings = calculate_standings(teams, fixtures)

    print("\n" + "=" * 70)
    print("                      LEAGUE STANDINGS")
    print("=" * 70)

    print(
        f"{'POS':<5}"
        f"{'TEAM':<20}"
        f"{'MP':>4}"
        f"{'W':>4}"
        f"{'D':>4}"
        f"{'L':>4}"
        f"{'GF':>5}"
        f"{'GA':>5}"
        f"{'GD':>5}"
        f"{'PTS':>5}"
    )

    print("-" * 70)

    for position, team in enumerate(standings, start=1):
        print(
            f"{position:<5}"
            f"{team['name']:<20}"
            f"{team['MP']:>4}"
            f"{team['W']:>4}"
            f"{team['D']:>4}"
            f"{team['L']:>4}"
            f"{team['GF']:>5}"
            f"{team['GA']:>5}"
            f"{team['GD']:>5}"
            f"{team['Pts']:>5}"
        )

    print("=" * 70)

def handle_view_champion(teams, fixtures):
    """Display the tournament champion when all fixtures are completed."""

    if not teams:
        print("\nNo teams have been registered yet.")
        return

    if not fixtures:
        print("\nFixtures have not been generated yet.")
        return

    unplayed_fixtures = [
        fixture
        for fixture in fixtures.values()
        if fixture["status"] != "played"
    ]

    if unplayed_fixtures:
        print("\nThe tournament is not yet complete.")
        print(f"Unplayed fixtures remaining: {len(unplayed_fixtures)}")
        return

    standings = calculate_standings(teams, fixtures)

    champion = standings[0]

    print("\n" + "=" * 45)
    print("             TOURNAMENT CHAMPION")
    print("=" * 45)
    print(f"Champion: {champion['name']}")
    print(f"Points: {champion['Pts']}")
    print(f"Goal Difference: {champion['GD']}")
    print("=" * 45)

def handle_save_tournament(teams, fixtures):
    """Save the current tournament to the default data directory."""

    if not teams:
        print("\nNo tournament data available to save.")
        return

    filepath = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "tournament.json"
    )

    try:
        save_tournament(teams, fixtures, filepath)

    except (ValueError, OSError) as error:
        print(f"\nUnable to save tournament: {error}")
        return

    print("\nTournament saved successfully!")
    print(f"File location: {filepath}")

def handle_load_tournament(teams, fixtures):
    """Load tournament data from the default JSON file."""

    filepath = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "tournament.json"
    )

    if not filepath.exists():
        print("\nNo saved tournament found.")
        return

    if teams or fixtures:
        confirmation = input(
            "\nLoading will replace the current tournament. "
            "Continue? (y/n): "
        ).strip().lower()

        if confirmation != "y":
            print("\nLoading cancelled.")
            return

    try:
        tournament_data = load_tournament(filepath)
    except (ValueError, OSError) as error:
        print(f"\nUnable to load tournament: {error}")
        return

    teams.clear()
    teams.update(tournament_data["teams"])

    fixtures.clear()
    fixtures.update(tournament_data["fixtures"])

    print("\nTournament loaded successfully!")
    print(f"Teams loaded: {len(teams)}")
    print(f"Fixtures loaded: {len(fixtures)}")