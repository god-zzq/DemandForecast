"""Seoul replication. Run extract(path) only when rebuilding the daily file."""
import csv
import hashlib
import io
import json
import zipfile
from datetime import date,datetime,timedelta
from pathlib import Path
import numpy as np
if __package__:
    from . import forecast as f, replay
else:
    import forecast as f
    import replay

ROOT=Path(__file__).resolve().parent
START=date(2017,12,1)
DATES=[START+timedelta(days=i) for i in range(365)]
VALID=range(DATES.index(date(2018,4,1)),DATES.index(date(2018,5,25)))
TEST=range(DATES.index(date(2018,6,1)),len(DATES))
POLICIES={'current':(0,0),'labels':(7,0),'features':(0,7),'both':(7,7)}
GRID=(0.1,1,10,100,1000)


def aggregate(rows):
    days={day:{} for day in DATES}
    for row in rows:
        day=datetime.strptime(row['Date'],'%d/%m/%Y').date()
        hour=int(row['Hour'])
        total=int(row['Rented Bike Count'])
        holiday=row['Holiday']
        active=row['Functioning Day']
        if (day not in days or hour not in range(24) or hour in days[day] or total<0
            or holiday not in ('Holiday','No Holiday') or active not in ('Yes','No')):
            raise ValueError((day,hour))
        days[day][hour]=(total,int(holiday=='Holiday'),int(active=='Yes'))
    daily=[]
    for day,observations in days.items():
        if len(observations)!=24 or len({h for _,h,_ in observations.values()})!=1:
            raise ValueError(('Invalid calendar',day))
        daily.append((day.isoformat(),sum(x[0] for x in observations.values()),observations[0][1],
                      sum(x[2] for x in observations.values())))
    return daily


def extract(path):
    with zipfile.ZipFile(path) as z:
        raw=z.read('SeoulBikeData.csv')
    if hashlib.sha256(raw).hexdigest()!='373339b71a8935d69e9af0abf26a70744632119862eeb3919efb389a7b749c60':
        raise ValueError('Unexpected Seoul dataset')
    data=aggregate(csv.DictReader(io.StringIO(raw.decode('latin1'))))
    with (ROOT/'seoul-daily.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['date','rentals','holiday','hours'])
        writer.writerows(data)


def read():
    with (ROOT/'seoul-daily.csv').open() as stream:
        data=list(csv.DictReader(stream))
    if [r['date'] for r in data]!=list(map(str,DATES)):
        raise ValueError('Seoul dates')
    y,h,hours=(np.array([int(r[k]) for r in data]) for k in ('rentals','holiday','hours'))
    if np.any(y<0) or not set(h)<=set([0,1]) or not set(hours)<=set(range(25)):
        raise ValueError('Daily input bounds')
    return y,h,hours


def fits(y,h,period,labels,features,grid):
    matrix=np.array([f.features(t,features,h,y[:t-features],START)
                     for t in range(35,period.stop)])
    direct=[]
    alt=[]
    history=replay.History()
    cursor=35
    baseline=[]
    for t in period:
        while cursor<t-labels:
            x=replay.inputs(cursor,features,h,y[:cursor-features],START)
            history.add(x,int(y[cursor]))
            cursor+=1
        row=replay.inputs(t,features,h,y[:t-features],START)
        if history.n!=t-labels-35 or not np.allclose(row,matrix[t-35],rtol=0,atol=1e-10):
            raise ValueError('Input mismatch')
        direct.append(f.predict(t,labels,matrix[:t-34],y[:t-labels],grid))
        alt.append([history.estimate(row,a) for a in grid])
        same=t-7 if features==0 else t-14
        if row[-2]!=y[same] or DATES[t].weekday()!=DATES[same].weekday():
            raise ValueError('Baseline')
        baseline.append(row[-2])
    a,b=np.array(direct),np.array(alt)
    if not np.allclose(a,b,rtol=0,atol=1e-6):
        raise ValueError('Independent forecasts differ')
    return a,b,np.array(baseline)


def tune(y,h,labels,features):
    history=y[:VALID.stop]
    a,b,_=fits(history,h[:VALID.stop],VALID,labels,features,GRID)
    errors=[abs(pred-history[VALID,None]).mean(0) for pred in (a,b)]
    if not np.allclose(*errors,rtol=0,atol=1e-6) or errors[0].argmin()!=errors[1].argmin():
        raise ValueError('Selection mismatch')
    return GRID[errors[0].argmin()],dict(zip(GRID,errors[0]))


def summary(predictions,observed):
    errs={name:abs(p-observed) for name,p in predictions.items()}
    a,b,c,d=(errs[k] for k in POLICIES)
    return dict(mae={k:v.mean() for k,v in errs.items()},
                rmse={k:np.sqrt((v**2).mean()) for k,v in errs.items()},
                contrasts={k:dict(delta=v.mean(),interval=f.interval(v)) for k,v in
                           [('total',d-a),('features_minus_labels',c-b),('interaction',d-b-c+a)]})


def run():
    y,h,hours=read()
    results={'fixed':{},'tuned':{}}
    chosen={}
    baselines={}
    scores={}
    for name,(labels,features) in POLICIES.items():
        alpha,table=tune(y,h,labels,features)
        chosen[name]=alpha
        scores[name]=table
        a,_,base=fits(y,h,TEST,labels,features,[10,alpha])
        results['fixed'][name]=a[:,0]
        results['tuned'][name]=a[:,1]
        baselines[features]=base
    actual=y[TEST]
    full=hours[TEST]==24
    report={name:summary(pred,actual) for name,pred in results.items()}
    report['chosen']=chosen
    report['validation']=scores
    report['weekday_mae']={d:abs(b-actual).mean() for d,b in baselines.items()}
    subset={k:abs(v[full]-actual[full]).mean() for k,v in results['fixed'].items()}
    report['full_days']=dict(n=int(full.sum()),excluded=int((~full).sum()),mae=subset,
                             delta=subset['both']-subset['current'])
    with (ROOT/'seoul-predictions.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['date','actual','hours','weekday0','weekday7']+
                        [mode+'_'+k for mode in results for k in POLICIES])
        for j,t in enumerate(TEST):
            writer.writerow([DATES[t],y[t],hours[t],baselines[0][j],baselines[7][j]]+
                            [round(results[mode][k][j],8) for mode in results for k in POLICIES])
    (ROOT/'seoul-results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    print({k:v for k,v in run().items() if k!='validation'})
