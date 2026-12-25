"""Rolling one-day forecasts under simulated reporting delays."""
import csv
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np

ROOT = Path(__file__).resolve().parent
START = dt.date(2011, 1, 1)
DATES = [(START + dt.timedelta(days=i)).isoformat() for i in range(731)]
VALID = range(DATES.index('2012-01-01'), DATES.index('2012-06-24'))
TEST = range(DATES.index('2012-07-01'), len(DATES))
DELAYS = (0, 1, 3, 7)
GRID = (0.1, 1, 10, 100, 1000)


def extract(archive):
    with zipfile.ZipFile(archive) as z:
        raw = z.read('day.csv')
    if hashlib.sha256(raw).hexdigest() != 'a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be':
        raise ValueError('Unexpected day.csv')
    with (ROOT/'daily.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, ['dteday', 'holiday', 'cnt'], extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        writer.writerows(csv.DictReader(io.StringIO(raw.decode('ascii'))))


def read(path=ROOT/'daily.csv'):
    with path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    if [r['dteday'] for r in rows] != DATES:
        raise ValueError('Incomplete or unordered series')
    if any(r['holiday'] not in ('0', '1') or int(r['cnt']) < 0 for r in rows):
        raise ValueError('Invalid observations')
    return tuple(np.array([int(r[k]) for r in rows], float) for k in ('holiday', 'cnt'))


def features(t, delay, holidays, y, start=START):
    stop = t - delay
    if t < 35 or delay not in DELAYS or stop > len(y):
        raise ValueError('Invalid forecast boundary')
    lag = 7 * (1 + delay // 7)
    angle = 2 * np.pi * t / 365.25
    weekday = (start.weekday() + t) % 7
    return [int(i == weekday) for i in range(7)] + [
        holidays[t], t, np.sin(angle), np.cos(angle), y[stop-1],
        y[stop-7:stop].mean(), y[stop-28:stop].mean(), y[t-lag], y[t-lag-7]]


def design(d, h, y):
    return np.array([features(i, d, h, y) for i in range(35, len(h))])


def predict(t, d, x, y, grid):
    stop = t - d
    train = x[:stop-35]
    labels = y[35:stop]
    mu, sd = train.mean(0), train.std(0)
    sd[sd == 0] = 1
    z = (train - mu) / sd
    query = (x[t-35] - mu) / sd
    center = labels.mean()
    gram, rhs = z.T @ z, z.T @ (labels - center)
    return np.maximum(0, [center + query @ np.linalg.solve(gram + a*np.eye(len(mu)), rhs)
                          for a in grid])


def interval(diff):
    rng = np.random.default_rng(419)
    n = len(diff)
    starts = rng.integers(n, size=(5000, (n+6)//7))
    indices = (starts[:, :, None] + np.arange(7)).reshape(5000, -1)[:, :n] % n
    return np.percentile(diff[indices].mean(1), [2.5, 97.5]).tolist()


def main():
    h, y = read()
    summary, records, errors = {}, [], {}
    for d in DELAYS:
        x = design(d, h, y)
        val = np.array([predict(t, d, x, y, GRID) for t in VALID])
        losses = abs(val - y[VALID, None]).mean(0)
        alpha = GRID[losses.argmin()]
        preds = np.array([predict(t, d, x, y, [alpha])[0] for t in TEST])
        baseline = x[np.array(TEST)-35, -2]
        errors[d] = abs(preds - y[TEST])
        base_errors = abs(baseline - y[TEST])
        def metrics(mask):
            e = errors[d][mask]
            return dict(mae=e.mean(), rmse=np.sqrt((e**2).mean()), baseline=base_errors[mask].mean())
        summary[str(d)] = dict(alpha=alpha, validation=dict(zip(GRID, losses)),
                               **metrics(slice(None)), monthly={
                                   m: metrics([int(DATES[t][5:7]) == m for t in TEST])
                                   for m in range(7, 13)})
        for t, p, b in zip(TEST, preds, baseline):
            records.append((DATES[t], d, DATES[t-d-1], int(y[t]), int(b), round(float(p), 8)))
    diff = errors[7] - errors[0]
    summary.update(delta=diff.mean(), interval=interval(diff))
    with (ROOT/'predictions.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['date', 'delay', 'last_seen', 'actual', 'weekday', 'ridge'])
        w.writerows(records)
    (ROOT/'scores.json').write_text(json.dumps(summary, indent=2)+'\n')
    for k, v in summary.items():
        print(k, {a: b for a, b in v.items() if a != 'monthly'} if isinstance(v, dict) else v)


if __name__ == '__main__':
    main()
