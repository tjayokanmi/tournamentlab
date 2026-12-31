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

        if choice == "9":
            print("\nThank you for using TournamentLab. Goodbye!")
            break

        elif choice in {"1", "2", "3", "4", "5", "6", "7", "8"}:
            print(f"\nOption {choice} selected.")
            print("This feature has not been implemented yet.")

        else:
            print("\nInvalid selection. Please choose an option between 1 and 9.")