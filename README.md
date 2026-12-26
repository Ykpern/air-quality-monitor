# Air Quality Telemetry Monitor

Simulate particulate matter and CO2 sensor streams, persist measurements in SQLite and display average and maximum readings. Educational thresholds are illustrative sensor alerts, not health guidance.

## Run

```sh
python app.py --db air.db --samples 20
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Sensor telemetry storage

Generate synthetic PM and CO2 measurements, insert them into SQLite and aggregate count, averages and maxima.

## Data contract and behavior

Reading IDs are assigned by the database. Input triples contain sample index, particulate and CO2 values.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Empty monitor, deterministic numeric aggregate and sample count.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add timestamp columns, calibrated sensors, retention and appropriate validated interpretation.
