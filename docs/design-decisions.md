# TournamentLab — Design Decisions

## 1. Project Overview

TournamentLab is a command-line football tournament management application developed with Python.

The application manages the tournament lifecycle, from team registration and fixture generation to match result recording, league standings, champion determination, and JSON data persistence.

The design prioritizes simplicity, data integrity, separation of responsibilities, and testability.

## 2. Application Architecture

The project uses a modular structure that separates user interaction, tournament operations, and data persistence.

| Module | Responsibility |
|---|---|
| `main.py` | Application entry point |
| `tournament/cli.py` | Menu navigation, user input, and output |
| `tournament/teams.py` | Team registration and team validation |
| `tournament/fixtures.py` | Fixture generation and match result recording |
| `tournament/standings.py` | League table calculations and ranking |
| `tournament/storage.py` | JSON persistence and tournament data validation |

### Design Decision: Separation of Responsibilities

The command-line interface does not implement tournament business rules directly.

Instead, it delegates operations to dedicated modules.

For example, the CLI collects match scores, while `record_result()` validates and records them.

**Reason:** Separating application logic from user interaction makes the code easier to maintain, test, and potentially extend with another interface in the future.

## 3. Data Structures

### 3.1 Teams

Teams are stored in a dictionary, using their unique IDs as keys.

Example:

```python
teams = {
    "TM001": {
        "id": "TM001",
        "name": "Red Comets"
    },
    "TM002": {
        "id": "TM002",
        "name": "Blue Hawks"
    }
}
```

Team IDs follow the `TM001` format.

**Reason for using dictionaries:**

- Efficient lookup using team IDs.
- Straightforward registration and validation.
- Convenient storage and retrieval through JSON.

### 3.2 Fixtures

Fixtures are also stored in a dictionary, using fixture IDs as keys.

Example:

```python
fixtures = {
    "M001": {
        "id": "M001",
        "home_id": "TM001",
        "away_id": "TM002",
        "status": "pending",
        "home_score": None,
        "away_score": None
    }
}
```

Fixture IDs follow the `M001` format.

Each fixture references teams through their IDs rather than duplicating team names.

**Reason:** This maintains a consistent relationship between teams and fixtures and avoids storing redundant team information.

## 4. Fixture Generation

TournamentLab uses a single round-robin format.

Every team plays every other team exactly once.

The total number of fixtures is calculated using:

\[
F = \frac{n(n-1)}{2}
\]

Where:

- \(F\) represents the total number of fixtures.
- \(n\) represents the number of registered teams.

For example, a four-team tournament produces six fixtures.

The implementation uses nested iteration over the registered teams to generate each unique pairing.

**Design decisions:**

- A team cannot play itself.
- Duplicate pairings are not permitted.
- Every fixture references two existing teams.
- Fixture generation is restricted to tournaments containing between four and eight teams.
- Fixtures cannot be regenerated through the CLI once a schedule exists.

**Reason:** These rules preserve the integrity of the tournament schedule and prevent accidental loss of existing match results.

## 5. Match Result Recording

Match results are recorded through the `record_result()` function.

The function validates the submitted result before modifying the fixture.

Validation rules include:

- The fixture must exist.
- The fixture must still have a pending status.
- Both scores must be integers.
- Scores must be non-negative.
- Boolean values are not accepted as valid scores.

A successful result changes the fixture status to `played` and stores both scores.

**Design Decision: Validate Before Mutation**

The function performs validation before changing fixture data.

**Reason:** Invalid input must not leave the application in a partially updated state.

A fixture result can only be recorded once.

## 6. League Standings

Standings are calculated dynamically using the registered teams and recorded match results.

The application tracks:

| Statistic | Meaning |
|---|---|
| MP | Matches Played |
| W | Wins |
| D | Draws |
| L | Losses |
| GF | Goals For |
| GA | Goals Against |
| GD | Goal Difference |
| Pts | Total Points |

The points system is:

- Win: 3 points
- Draw: 1 point
- Loss: 0 points

Goal difference is calculated as:

\[
GD = GF - GA
\]

### Ranking Rules

Teams are ranked using the following criteria:

1. Points, descending.
2. Goal difference, descending.
3. Goals scored, descending.
4. Team name, alphabetical order without case sensitivity.

Only fixtures with a `played` status contribute to the standings.

**Design Decision: Calculate Rather Than Persist Standings**

Standings are derived from fixture results instead of being stored separately.

**Reason:** This avoids duplicated data and prevents inconsistencies between match results and league statistics.

## 7. Champion Determination

A tournament champion can only be declared after all fixtures have been played.

Before declaring a champion, the application checks for fixtures whose status is not `played`.

If any remain, the application displays the number of unplayed fixtures.

Once all fixtures are completed, the first team in the calculated standings is declared champion.

**Reason:** The application must not declare a champion based on an incomplete tournament.

## 8. Data Persistence

TournamentLab uses JSON for data persistence.

The default storage location is:

```text
data/tournament.json
```

The JSON structure contains two top-level sections:

```json
{
    "teams": {},
    "fixtures": {}
}
```

### Saving

The `save_tournament()` function:

1. Builds the tournament data structure.
2. Validates the data.
3. Creates missing parent directories.
4. Writes the data to JSON using UTF-8 encoding and indentation.

Validation happens before the file is opened for writing.

### Loading

The `load_tournament()` function:

1. Opens the JSON file.
2. Reads and parses its contents.
3. Validates the loaded tournament data.
4. Returns the validated data.

The CLI restores the loaded data into the existing team and fixture dictionaries.

**Design Decision: JSON Instead of a Database**

JSON was selected as a lightweight persistence format.

**Reason:**

- No external database dependency.
- Human-readable data.
- Built-in Python support through the `json` module.
- Suitable for the scope and size of the application.

## 9. Data Validation

Tournament data is validated before saving and after loading.

Validation covers:

- Top-level tournament structure.
- Required `teams` and `fixtures` sections.
- Team count and team records.
- Team IDs and names.
- Fixture IDs and references.
- Fixture status.
- Match score types and values.
- Duplicate team pairings.
- Schedule consistency.

The application rejects invalid tournament data rather than silently accepting inconsistent records.

**Reason:** Data integrity must be maintained across application operations and persistence boundaries.

## 10. Error Handling

Expected application errors are handled using Python exceptions.

Examples include:

- Invalid team registration.
- Insufficient teams for fixture generation.
- Invalid match scores.
- Attempts to record an existing result again.
- Missing saved tournament files.
- Invalid tournament data.
- File system errors.

The business logic raises appropriate exceptions, while the CLI catches expected errors and presents understandable messages to the user.

**Reason:** This keeps validation logic separate from presentation and prevents normal user mistakes from terminating the application unexpectedly.

## 11. Testing Strategy

TournamentLab uses Python's built-in `unittest` framework.

Tests are organized by application module:

```text
tests/
├── test_teams.py
├── test_fixtures.py
├── test_standings.py
├── test_storage.py
└── test_cli.py
```

The test suite covers:

- Successful operations.
- Invalid inputs.
- Boundary conditions.
- Duplicate operations.
- Data integrity.
- Persistence behavior.
- CLI output and state changes.

The CLI tests use `unittest.mock` to simulate user input and isolate external operations.

Temporary directories are used where appropriate to avoid modifying actual application data during tests.

**Current test result:** 125 tests passing.

## 12. Future Improvements

Potential improvements beyond the current project scope include:

- More comprehensive CLI integration tests.
- Logging for application events and errors.
- More flexible tournament configuration.
- Exporting standings and fixtures to CSV.
- Additional tournament formats.
- A graphical or web-based interface.
- More robust handling of interrupted file writes.

These improvements are not required for the current implementation.

---

## Conclusion

TournamentLab was designed around simple, focused modules and explicit validation rules.

The implementation emphasizes predictable behavior, reliable data handling, testable business logic, and maintainable Python code.

The project demonstrates the practical application of dictionaries, functions, exception handling, file operations, JSON serialization, modular architecture, and automated testing.