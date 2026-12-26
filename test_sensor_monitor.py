from sensor_monitor import Monitor, readings
m = Monitor(':memory:')
assert m.report()['count'] == 0
m.ingest([(0, 10, 500), (1, 20, 900)])
assert m.report() == {'count': 2, 'avg_pm': 15.0, 'max_pm': 20.0, 'avg_co2': 700.0, 'max_co2': 900.0}
assert len(list(readings(5))) == 5
print('3 checks passed')
