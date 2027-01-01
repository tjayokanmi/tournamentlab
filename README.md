# TournamentLab

A command-line football tournament management system built with Python.

TournamentLab allows users to register teams, generate a single round-robin fixture schedule, record match results, calculate league standings, determine the tournament champion, and persist tournament data using JSON.

## Features

- **Team Management:** Register between 4 and 8 teams with unique names and automatically generated team IDs.
- **Fixture Generation:** Generate a single round-robin schedule in which every team plays every other team exactly once.
- **Match Management:** Record match results with input validation and protection against duplicate result entries.
- **League Standings:** Automatically calculate matches played, wins, draws, losses, goals for, goals against, goal difference, and points.
- **Champion Determination:** Identify the tournament champion only after all fixtures have been completed.
- **Data Persistence:** Save and load tournament data using JSON.
- **Data Validation:** Validate tournament structures, team records, fixtures, and match results before saving or loading.

## Technologies

- Python 3.11+
- JSON
- Python Standard Library
- unittest

No third-party dependencies are required.

## Project Structure

```text
tournamentlab/
├── data/
│   └── tournament.json
├── docs/
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   ├── test_fixtures.py
│   ├── test_standings.py
│   ├── test_storage.py
│   └── test_teams.py
├── tournament/
│   ├── __init__.py
│   ├── cli.py
│   ├── fixtures.py
│   ├── standings.py
│   ├── storage.py
│   └── teams.py
├── main.py
└── README.md
```

## Getting Started

### Requirements

Install Python 3.11 or later.

Check your Python version:

```bash
python3 --version
```

### Clone the repository

```bash
git clone https://github.com/tjayokanmi/tournamentlab
cd tournamentlab
```

### Run the application

```bash
python3 main.py
```

## Application Menu

TournamentLab provides the following menu options:

| Option | Function |
|---|---|
| 1 | Register team |
| 2 | Generate fixtures |
| 3 | View fixtures |
| 4 | Record match result |
| 5 | View league standings |
| 6 | View tournament champion |
| 7 | Save tournament |
| 8 | Load tournament |
| 9 | Exit |

### Tournament Rules

- A tournament requires between 4 and 8 teams.
- Team names must be unique.
- Fixtures are generated using a single round-robin format.
- Each team plays every other team exactly once.
- Match scores must be non-negative integers.
- A fixture result can only be recorded once.
- Standings are ranked by:
  1. Points (highest first).
  2. Goal difference (highest first).
  3. Goals scored (highest first).
  4. Team name (alphabetical order, case-insensitive).
- A champion is declared only when every fixture has been played.

## Data Persistence

Tournament data is stored in:

```text
data/tournament.json
```

The application supports saving and loading tournament data.

The JSON file contains two main sections:

- `teams`: Registered team records.
- `fixtures`: Generated fixtures and their match results.

Saving a tournament validates its data before writing to disk. Loading a tournament also validates the saved data before restoring it.

**Note:** Loading a saved tournament replaces the current in-memory tournament. The application requests confirmation when existing tournament data would be replaced.

## Running Tests

TournamentLab uses Python's built-in `unittest` framework.

Run the complete test suite:

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

Run an individual test module:

```bash
python3 -m unittest tests.test_teams -v
python3 -m unittest tests.test_fixtures -v
python3 -m unittest tests.test_standings -v
python3 -m unittest tests.test_storage -v
python3 -m unittest tests.test_cli -v
```

## Project Status

The core tournament management functionality, JSON persistence, CLI interface, and automated tests have been implemented.

**Current test status:** 125 tests passing.

## License

This project is developed for educational purposes. A license can be added when the repository is prepared for public distribution.
