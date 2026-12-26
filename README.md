# Air Quality Telemetry Monitor

[![Tests](https://github.com/Ykpern/air-quality-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/air-quality-monitor/actions/workflows/tests.yml)

The monitor highlights why a single sensor exceedance and persistent exposure are different. It processes supplied PM and CO2 values and summarizes the readings.

## How it works

The monitoring workflow aggregates stored sample measurements and rolling reports. The independent exposure module counts threshold exceedances, sums positive excess and tracks consecutive runs; a sample alert is marked when its run reaches the configured window.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/air-quality-monitor.git
cd air-quality-monitor
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Generate sample readings and insert them into a local SQLite file. Use a fresh filename if you want exactly twenty records.

```sh
python sensor_monitor.py --db air.db --samples 20
```

## Input and sample results

`window` is the consecutive sample count; `pm_threshold` and `co2_threshold` are illustrative limits and `samples` supplies both measurements.

| Field | Shape in the fixture |
| --- | --- |
| `window` | integer |
| `pm_threshold` | integer |
| `co2_threshold` | integer |
| `samples` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "window": 2,
  "pm_threshold": 25,
  "co2_threshold": 1000,
  "samples": [
    {
      "pm": 10,
      "co2": 500
    },
    {
      "pm": 40,
      "co2": 1200
    },
    {
      "pm": 50,
      "co2": 1300
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `threshold_exceedances` | Main exceedance summary | `1` |
| `engineering_analysis.channels.pm.longest_run` | Longest PM exceedance run | `2` |
| `engineering_analysis.channels.co2.exceedances` | CO2 exceedance count | `2` |

The `engineering_analysis` section comes from `exposure_integrator.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Insert a normal reading between elevated samples and inspect the run length.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`sensor_monitor.py`](sensor_monitor.py) | Aggregate stored telemetry. |
| [`air_quality_report.py`](air_quality_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`exposure_integrator.py`](exposure_integrator.py) | Track consecutive exceedances. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Empty monitor, deterministic numeric aggregate and sample count.

The scenario and `exposure_integrator.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_exposure_integrator.py`](test_exposure_integrator.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['channels']['pm']['longest_run'], 2)
self.assertTrue(report['channels']['co2']['samples'][-1]['alert'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_sensor_monitor.py
python test_air_quality_report.py
python test_server.py
python test_exposure_integrator.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The thresholds are demo settings, not health guidance. Measurements are synthetic with no sensor validation or time-weighted exposure model.

A natural next step would be to add timestamp columns, calibrated sensors, retention and appropriate validated interpretation.
