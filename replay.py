"""Replay a daily ridge forecast from raw counts using the standard library only."""
import csv
import json
from datetime import date, timedelta
from math import cos, sin, tau, sqrt, isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START = date(2011, 1, 1)
VALID_START = date(2012,1,1)
VALID_END = date(2012,6,23)
FIRST = date(2012, 7, 1)
LAST = date(2012, 12, 31)
PENALTIES = {0:10, 1:10, 3:1, 7:10}


def observations():
    with (ROOT/'daily.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows)!=731 or any(r['dteday']!=str(START+timedelta(days=i)) for i,r in enumerate(rows)):
        raise ValueError('Expected complete daily history')
    return [int(r['holiday']) for r in rows], [int(r['cnt']) for r in rows]


def inputs(t,d,calendar,counts,start=START):
    # Walk backwards from the arrival cutoff to find a matching weekday.
    last = t-1-d
    same = last
    while (t-same)%7:
        same -= 1
    if min(last-27,same-7)<0 or last>=len(counts):
        raise ValueError('Insufficient history')
    weekday = (start+timedelta(days=t)).weekday()
    angle = tau*t/365.25
    return [int(j==weekday) for j in range(7)] + [
        calendar[t],t,sin(angle),cos(angle),counts[last],
        sum(counts[last-6:last+1])/7,sum(counts[last-27:last+1])/28,
        counts[same],counts[same-7]]


def solve(matrix,rhs):
    # Cholesky factorization and two triangular solves.
    n = len(rhs)
    L = [[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            v = matrix[i][j]-sum(L[i][k]*L[j][k] for k in range(j))
            L[i][j] = sqrt(v) if i==j else v/L[j][j]
    b = list(rhs)
    for i in range(n):
        b[i] = (b[i]-sum(L[i][j]*b[j] for j in range(i)))/L[i][i]
    for i in reversed(range(n)):
        b[i] = (b[i]-sum(L[j][i]*b[j] for j in range(i+1,n)))/L[i][i]
    return b


class History:
    """Accumulate raw moments, then solve ridge in original feature units."""
    def __init__(self):
        self.n = self.sy = 0
        self.sx = [0.0]*16
        self.cross = [0.0]*16
        self.gram = [[0.0]*16 for _ in self.sx]

    def add(self,x,y):
        self.n += 1
        self.sy += y
        for i,u in enumerate(x):
            self.sx[i] += u
            self.cross[i] += u*y
            for j in range(i+1):
                self.gram[i][j] += u*x[j]

    def estimate(self,x,alpha):
        means = [v/self.n for v in self.sx]
        m = [[cell-means[i]*self.sx[j] for j,cell in enumerate(row[:i+1])]
             for i,row in enumerate(self.gram)]
        for i,row in enumerate(m):
            # Standardizing the columns corresponds to a variance-weighted penalty.
            variance = row[i]/self.n
            row[i] += alpha*(variance if variance>0 else 1)
        beta = solve(m,[v-a*self.sy for v,a in zip(self.cross,means)])
        return max(0, self.sy/self.n+sum(w*(v-a) for w,v,a in zip(beta,x,means)))


def forecasts(day,last_day,d,alpha,calendar,counts):
    allowed = FIRST<=day<=last_day<=LAST or VALID_START<=day<=last_day<=VALID_END
    if d not in PENALTIES or not allowed or alpha<=0:
        raise ValueError('Unexpected policy or date')
    history = History()
    next_label = 35
    for t in range((day-START).days,(last_day-START).days+1):
        while next_label<t-d:
            history.add(inputs(next_label,d,calendar,counts),counts[next_label])
            next_label += 1
        x = inputs(t,d,calendar,counts)
        yield history.estimate(x,alpha),x[-2],history.n


def tune(calendar,counts):
    """Recompute all validation scores with the last seven June dates removed."""
    stop=(VALID_END-START).days+1
    if stop!=(FIRST-START).days-max(PENALTIES):
        raise ValueError('Gap')
    h,y=calendar[:stop],counts[:stop]
    targets=y[(VALID_START-START).days:]
    if len(targets)!=175:
        raise ValueError('Missing validation date')
    scores={}
    for d in PENALTIES:
        scores[d]={}
        for alpha in (0.1,1,10,100,1000):
            fits=list(forecasts(VALID_START,VALID_END,d,alpha,h,y))
            if len(fits)!=len(targets):
                raise ValueError('Incomplete validation')
            scores[d][alpha]=sum(abs(pred-target) for (pred,_,_),target in zip(fits,targets))/len(fits)
    return scores


def check():
    h,y = observations()
    grid=tune(h,y)
    saved=json.loads((ROOT/'scores.json').read_text())
    for d,scores in grid.items():
        best=min(scores,key=lambda a:(scores[a],a))
        if best!=PENALTIES[d] or best!=saved[str(d)]['alpha']:
            raise ValueError('Wrong penalty')
        for a,score in scores.items():
            if abs(score-saved[str(d)]['validation'][str(a)])>1e-6:
                raise ValueError((d,a,score))
    print('Validation: 3500 fits, 20 MAEs and 4 selections verified.')
    with (ROOT/'predictions.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows)!=736:
        raise ValueError('Forecast count')
    errors = []
    for i,(d,alpha) in enumerate(PENALTIES.items()):
        for j,(pred,base,n) in enumerate(forecasts(FIRST,LAST,d,alpha,h,y)):
            r = rows[184*i+j]
            day = FIRST+timedelta(days=j)
            if (str(day)!=r['date'] or int(r['delay'])!=d or int(r['weekday'])!=base or
                    n!=(day-START).days-d-35 or not isclose(pred,float(r['ridge']),abs_tol=1e-6,rel_tol=0)):
                raise ValueError((day,d,pred,r))
            errors.append(abs(pred-float(r['ridge'])))
    print(f'Independent fits: {len(errors)}. Maximum absolute difference: {max(errors):.3g}.')


if __name__=='__main__':
    check()
