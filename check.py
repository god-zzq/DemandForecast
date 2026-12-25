"""Independent, standard-library-only replay of the headline metrics."""
import csv
import json
from datetime import date, timedelta
from pathlib import Path
from math import isclose, sqrt
from statistics import mean

ROOT = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(folder=ROOT):
    with (folder/'daily.csv').open() as f:
        actual = {date.fromisoformat(r['dteday']): int(r['cnt']) for r in csv.DictReader(f)}
    scores = json.loads((folder/'scores.json').read_text())
    with (folder/'predictions.csv').open() as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == 736, 'Missing forecasts')
    for i, d in enumerate((0, 1, 3, 7)):
        series = []
        for j, r in enumerate(rows[184*i:184*(i+1)]):
            day = date(2012, 7, 1) + timedelta(days=j)
            last = day - timedelta(days=d+1)
            require(r['date'] == str(day) and int(r['delay']) == d and r['last_seen'] == str(last), 'Cutoff')
            while last.weekday() != day.weekday():
                last -= timedelta(days=1)
            require(int(r['weekday']) == actual[last] and int(r['actual']) == actual[day], 'Counts')
            require(float(r['ridge']) >= 0, 'Negative prediction')
            series.append((day.month, abs(actual[day]-float(r['ridge'])), abs(actual[day]-actual[last])))
        s = scores[str(d)]
        for m in [None, *range(7, 13)]:
            e = [(a,b) for month,a,b in series if not m or m == month]
            target = s if not m else s['monthly'][str(m)]
            values = dict(mae=mean(a for a,b in e), baseline=mean(b for a,b in e),
                          rmse=sqrt(mean(a*a for a,b in e)))
            for k,v in values.items():
                require(isclose(v,target[k],rel_tol=0,abs_tol=1e-7), f'{d} {m} {k}')
    require(isclose(scores['7']['mae']-scores['0']['mae'],scores['delta']), 'Delta')
    print('736 forecasts, cutoffs, counts, 84 metrics and paired change verified')


if __name__ == '__main__':
    verify()
