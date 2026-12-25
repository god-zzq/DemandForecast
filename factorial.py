"""Post-hoc crossed delay experiment. Reuse the evaluation dates, fixed penalty 10."""
import csv
import json
import numpy as np
if __package__:
    from . import forecast as f, replay
else:
    import forecast as f
    import replay

POLICIES = ('current','fit_only','inputs_only','both')


def estimate(t,fit,inputs,design,calendar,y):
    # Never pass an unavailable label to the fitting routine.
    observed = y[:t-fit]
    current = f.features(t,inputs,calendar,y[:t-inputs])
    if not np.array_equal(current,design[t-35]):
        raise ValueError('Unavailable feature accessed')
    return float(f.predict(t,fit,design[:t-34],observed,[10])[0])


def experiment():
    h,y = f.read()
    cal,counts = replay.observations()
    if not np.array_equal(cal,h) or not np.array_equal(counts,y):
        raise ValueError('Data disagreement')
    with (f.ROOT/'followup.csv').open(newline='') as stream:
        prior=list(csv.DictReader(stream))
    if len(prior)!=len(f.TEST):
        raise ValueError('Incomplete earlier comparison')
    designs={d:f.design(d,h,y) for d in (0,7)}
    preds={}
    for policy,(fit,inputs) in zip(POLICIES,[(0,0),(7,0),(0,7),(7,7)]):
        vals=[]
        check=replay.History()
        end=35
        for j,t in enumerate(f.TEST):
            pred=estimate(t,fit,inputs,designs[inputs],h,y)
            while end<t-fit:
                check.add(replay.inputs(end,inputs,cal,counts[:end-inputs]),counts[end])
                end+=1
            independent=check.estimate(replay.inputs(t,inputs,cal,counts[:t-inputs]),10)
            if abs(pred-independent)>1e-6 or check.n!=t-fit-35:
                raise ValueError((policy,t,pred,independent))
            if policy!='inputs_only':
                key={'current':'fresh','fit_only':'lagged_fit','both':'both_lagged'}[policy]
                if prior[j]['date']!=f.DATES[t] or abs(float(prior[j][key])-pred)>1e-6:
                    raise ValueError('Previous comparison changed')
            vals.append(pred)
        preds[policy]=np.array(vals)
    return preds,y[f.TEST]


def summarize(preds,actual):
    errors={k:abs(v-actual) for k,v in preds.items()}
    a,b,c,d=(errors[k] for k in POLICIES)
    contrasts={'fit_first':b-a,'fit_second':d-c,'inputs_first':c-a,'inputs_second':d-b,
               'interaction':(d-c)-(b-a),'overall':d-a}
    if not np.allclose(contrasts['interaction'],(d-b)-(c-a)):
        raise ValueError('Interaction mismatch')
    return dict(mae={k:float(v.mean()) for k,v in errors.items()},
                comparisons={k:dict(mean=float(v.mean()),interval=f.interval(v),
                                     positive_days=int((v>0).sum())) for k,v in contrasts.items()})


def main():
    preds,actual=experiment()
    result=summarize(preds,actual)
    with (f.ROOT/'factorial.csv').open('w',newline='') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(['date','actual',*POLICIES])
        for j,t in enumerate(f.TEST):
            w.writerow([f.DATES[t],int(actual[j]),*[round(preds[k][j],8) for k in POLICIES]])
    (f.ROOT/'factorial.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main()
