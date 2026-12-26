# Air Quality Telemetry Monitor

The monitor highlights why a single sensor exceedance and persistent exposure are different. It processes supplied PM and CO2 values and summarizes the readings.

[![Tests](https://github.com/Ykpern/air-quality-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/air-quality-monitor/actions/workflows/tests.yml)

## One rolling alert, two raw exceedances

Three synthetic PM and CO2 readings are evaluated with a two-sample window. The rolling report has one alert; raw readings in each channel exceed the supplied threshold twice and PM's longest run is two.

| Measurement | Result | Report field |
| --- | --- | --- |
| Main exceedance summary | `1` | `threshold_exceedances` |
| Longest PM exceedance run | `2` | `engineering_analysis.channels.pm.longest_run` |
| CO2 exceedance count | `2` | `engineering_analysis.channels.co2.exceedances` |

`window` is the consecutive sample count; `pm_threshold` and `co2_threshold` are illustrative limits and `samples` supplies both measurements.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `window`: integer; `pm_threshold`: integer; `co2_threshold`: integer; `samples`: array (3 items; object).

## Rolling values and consecutive flags differ

The monitoring workflow aggregates stored sample measurements and rolling reports. The independent exposure module counts threshold exceedances, sums positive excess and tracks consecutive runs; a sample alert is marked when its run reaches the configured window.

A smoothed threshold and a consecutive raw threshold measure different things. These configurable demonstration values are not health exposure guidance or calibrated environmental measurements.

### Consecutive threshold exposure

The exposure integrator processes PM and CO2 separately, resetting a streak on a normal reading and accumulating positive excess.

```mermaid
flowchart TD
    A["Sample series and channel thresholds"] --> B["Select a channel"]
    B --> C["Read next sample value"]
    C --> D{"Above channel threshold?"}
    D -->|Yes| E["Increase exceedance count, streak and excess sum"]
    D -->|No| F["Reset streak"]
    E --> G["Update longest observed run"]
    F --> G
    G --> H{"Streak reaches configured window?"}
    H -->|Yes| I["Mark sample alert"]
    H -->|No| J["Mark no sample alert"]
    I --> K{"More samples for this channel?"}
    J --> K
    K -->|Yes| C
    K -->|No| L["Store channel-level exposure metrics"]
    L --> M{"Another channel?"}
    M -->|Yes| B
    M -->|No| N["Return PM and CO2 report"]
```

## Interpretation limits

The thresholds are demo settings, not health guidance. Measurements are synthetic with no sensor validation or time-weighted exposure model.

Further work: Add timestamp columns, calibrated sensors, retention and appropriate validated interpretation.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/air-quality-monitor.git
cd air-quality-monitor
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Generate sample readings and insert them into a local SQLite file. Use a fresh filename if you want exactly twenty records.

```sh
python sensor_monitor.py --db air.db --samples 20
```

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`sensor_monitor.py`](sensor_monitor.py) | Aggregate stored telemetry | `readings`, `Monitor` |
| [`air_quality_report.py`](air_quality_report.py) | Air sensor exposure report (scenario orchestration) | `base_run`, `run` |
| [`exposure_integrator.py`](exposure_integrator.py) | Track consecutive exceedances | `analyze` |

## Follow-up experiment

Insert a normal reading between elevated samples and inspect the run length.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_exposure_integrator.py`](test_exposure_integrator.py) checks the sample invariants, including:

```python
self.assertEqual(report['channels']['pm']['longest_run'], 2)
self.assertTrue(report['channels']['co2']['samples'][-1]['alert'])
```

Core checks: Empty monitor, deterministic numeric aggregate and sample count.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_sensor_monitor.py
python test_air_quality_report.py
python test_server.py
python test_exposure_integrator.py
python test_client.py
python test_batch_runner.py
```
