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
