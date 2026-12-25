"""Worst contiguous deletion sensitivity of the mean absolute error contrast."""
import csv,json
from pathlib import Path
from statistics import mean
def contrast(row):
    errors={k:abs(float(row[k])-int(row['actual'])) for k in ('current','fit_only','inputs_only','both')}
    inputs=(errors['inputs_only']-errors['current']+errors['both']-errors['fit_only'])/2
    fit=(errors['fit_only']-errors['current']+errors['both']-errors['inputs_only'])/2
    return inputs-fit
def delete(rows,n):
    diffs=list(map(contrast,rows))
    if not 0<n<len(diffs):raise ValueError(n)
    results=[(mean(diffs[:i]+diffs[i+n:]),rows[i]['date'],rows[i+n-1]['date']) for i in range(len(diffs)-n+1)]
    return dict(days_removed=n,windows=len(results),full=mean(diffs),minimum=min(results),maximum=max(results),positive=sum(r[0]>0 for r in results))
if __name__=='__main__':
    with (Path(__file__).parent/'factorial.csv').open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==184
    print(json.dumps([delete(rows,n) for n in [1,7,14,28,56]],indent=2))
