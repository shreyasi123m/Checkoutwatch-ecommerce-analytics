"""Compare the displayed Excel values with daily SQLite output from monitor.py."""
import csv
from pathlib import Path
here = Path(__file__).resolve().parent

def read(path):
    with path.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    result = {r['day']: r for r in rows}
    assert len(rows) == len(result) == 98, 'Missing or duplicate dates'
    return result

excel = read(here/'excel_snapshot.csv')
sql = read(here.parent/'pipeline'/'daily.csv')
assert sql.keys() == excel.keys()
for day, r in sql.items():
    payment = float(r['payment'])
    rates = [float(r['conversion']), payment, float(r['attempt_rate']),
             1-payment, int(r['errors'])/int(r['tries'])]
    target = [r[k] for k in ('visits','tries','orders','errors')]
    target.extend(f'{v:.2%}' for v in rates)
    target.append(r['business_rule'])
    actual = list(excel[day].values())[1:]
    actual[-1] = actual[-1].lower()
    assert actual == target, (day, actual, target)
print('PASS | 98 dates x 10 fields = 980 matching comparisons at Excel display precision')
