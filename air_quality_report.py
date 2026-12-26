"""Persist a synthetic sensor stream, calculate rolling averages and compare configurable demonstration thresholds on each observation."""
from sensor_monitor import Monitor
from collections import deque

def base_run(data):
    monitor = Monitor(':memory:')
    samples = data['samples']
    monitor.ingest(((i, r['pm'], r['co2']) for i, r in enumerate(samples)))
    window = data.get('window', 3)
    if window < 1:
        raise ValueError('Positive window')
    buffer = deque(maxlen=window)
    rows = []
    for i, r in enumerate(samples):
        buffer.append(r)
        pm = sum((x['pm'] for x in buffer)) / len(buffer)
        co2 = sum((x['co2'] for x in buffer)) / len(buffer)
        rows.append({'index': i, 'rolling_pm': round(pm, 2), 'rolling_co2': round(co2, 2), 'demo_alert': pm > data['pm_threshold'] or co2 > data['co2_threshold']})
    return {'summary': monitor.report(), 'timeline': rows, 'threshold_exceedances': sum((r['demo_alert'] for r in rows))}


from exposure_integrator import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
