"""Exploratory comparison of a delayed fitting pipeline with stale features."""
import csv
import json
import numpy as np
if __package__:
    from . import forecast as f
else:
    import forecast as f


def run():
    h,y = f.read()
    scores = json.loads((f.ROOT/'scores.json').read_text())
    if scores['0']['alpha'] != 10 or scores['7']['alpha'] != 10:
        raise ValueError('Reassess shared penalty')
    fresh, old = (f.design(d,h,y) for d in (0,7))
    rows = []
    with (f.ROOT/'predictions.csv').open() as stream:
        original = list(csv.DictReader(stream))
    for i,t in enumerate(f.TEST):
        # The middle policy withholds a week of labels from fitting only.
        # The feature service still sees usage through yesterday.
        if not np.array_equal(fresh[t-35], f.features(t,0,h,y[:t])):
            raise ValueError('Missing feature input')
        a,b,c = [float(f.predict(t,lag,x,y[:t-lag],[10])[0])
                 for lag,x in ((0,fresh),(7,fresh),(7,old))]
        for pred,num in ((a,i),(c,i+552)):
            if abs(pred-float(original[num]['ridge'])) > 1e-7:
                raise ValueError('Endpoint mismatch')
        rows.append([f.DATES[t],f.DATES[t-8],f.DATES[t-1],int(y[t]),a,b,c])
    with (f.ROOT/'followup.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['date','middle_fit_end','middle_feature_end','actual','fresh','lagged_fit','both_lagged'])
        writer.writerows(rows)
    errors=abs(np.array([r[-3:] for r in rows])-y[f.TEST,None])
    print('MAE',errors.mean(0))
    for v in np.diff(errors,axis=1).T:
        print('change',v.mean(),f.interval(v),'days worse',sum(v>0))


if __name__ == '__main__':
    run()
