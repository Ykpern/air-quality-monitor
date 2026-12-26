import argparse
import json
import random
import sqlite3

def readings(n, seed=7):
    rng = random.Random(seed)
    for i in range(n):
        yield (i, round(rng.uniform(3, 65), 1), round(rng.uniform(400, 1400), 1))

class Monitor:

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS reading(id INTEGER PRIMARY KEY,pm REAL,co2 REAL)')

    def ingest(self, values):
        with self.db:
            self.db.executemany('INSERT INTO reading(pm,co2) VALUES (?,?)', [(pm, co2) for _, pm, co2 in values])

    def report(self):
        count, avg_pm, max_pm, avg_co2, max_co2 = self.db.execute('SELECT count(*),avg(pm),max(pm),avg(co2),max(co2) FROM reading').fetchone()
        return {'count': count, 'avg_pm': round(avg_pm, 2) if count else None, 'max_pm': max_pm, 'avg_co2': round(avg_co2, 2) if count else None, 'max_co2': max_co2}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--db', default='air.db')
    p.add_argument('--samples', type=int, default=20)
    a = p.parse_args()
    m = Monitor(a.db)
    m.ingest(readings(a.samples))
    print(json.dumps(m.report(), indent=2))
