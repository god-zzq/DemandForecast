import csv
import json
from unittest import TestCase
import numpy as np
if __package__:
    from . import seoul as s
else:
    import seoul as s


class SeoulTests(TestCase):
    def test_aggregate(self):
        rows=[{'Date':day.strftime('%d/%m/%Y'),'Hour':str(hour),'Rented Bike Count':str(hour),
               'Holiday':'No Holiday','Functioning Day':'No' if hour==0 else 'Yes'}
              for day in s.DATES for hour in range(24)]
        self.assertEqual(s.aggregate(reversed(rows))[0],('2017-12-01',276,0,23))
        for invalid in (rows[:-1],rows+[rows[0]],[dict(rows[0],Holiday='Holiday')]+rows[1:]):
            with self.assertRaises(ValueError):
                s.aggregate(invalid)

    def test_calendar(self):
        y,h,_=s.read()
        self.assertEqual((len(s.VALID),len(s.TEST),s.VALID.stop+7),(54,183,s.TEST.start))
        for t in (35,s.VALID.start,s.TEST.start,s.TEST.stop-1):
            self.assertEqual(s.f.features(t,0,h,y,s.START)[:7].index(1),s.DATES[t].weekday())
        for d in (0,7):
            row=s.f.features(s.TEST.start,d,h,y,s.START)
            self.assertEqual(row[-2],y[s.TEST.start-(7 if d==0 else 14)])
        self.assertEqual(s.DATES[s.TEST.start-8].isoformat(),'2018-05-24')

    def test_hidden_data(self):
        y,h,_=s.read()
        t=s.TEST.start
        for lag,features in s.POLICIES.values():
            v=y.copy()
            v[s.VALID.stop:]+=100000
            self.assertEqual(s.tune(y,h,lag,features),s.tune(v,h,lag,features))
            v=y.copy()
            v[t-min(lag,features):]+=100000
            for a,b in zip(s.fits(y,h,range(t,t+1),lag,features,[10]),
                           s.fits(v,h,range(t,t+1),lag,features,[10])):
                np.testing.assert_array_equal(a,b)

    def test_predictions(self):
        y,h,hours=s.read()
        saved=json.loads((s.ROOT/'seoul-results.json').read_text())
        with (s.ROOT/'seoul-predictions.csv').open() as stream:
            rows=list(csv.DictReader(stream))
        self.assertEqual([r['date'] for r in rows],[str(s.DATES[t]) for t in s.TEST])
        self.assertEqual([int(r['actual']) for r in rows],list(y[s.TEST]))
        self.assertEqual([int(r['hours']) for r in rows],list(hours[s.TEST]))
        self.assertEqual(sum(hours[s.TEST]==24),172)
        for name,(fit,inputs) in s.POLICIES.items():
            alpha,table=s.tune(y,h,fit,inputs)
            self.assertEqual(alpha,saved['chosen'][name])
            for a,v in table.items():
                self.assertAlmostEqual(v,saved['validation'][name][str(a)],places=6)
            predictions,_,baseline=s.fits(y,h,s.TEST,fit,inputs,[10,alpha])
            self.assertEqual(list(baseline),[int(r['weekday'+str(inputs)]) for r in rows])
            for i,mode in enumerate(('fixed','tuned')):
                np.testing.assert_allclose(predictions[:,i],[float(r[mode+'_'+name]) for r in rows],
                                           atol=1e-6,rtol=0)

    def test_contrasts(self):
        with (s.ROOT/'seoul-predictions.csv').open() as stream:
            rows=list(csv.DictReader(stream))
        actual=np.array([int(r['actual']) for r in rows])
        for mode,expected in [('fixed',[(1027.6,298.4,1800.2),(313.8,-64.5,657.7),(218.4,18.9,441.9)]),
                              ('tuned',[(1438.3,515.0,2431.1),(122.0,-261.6,480.4),(346.8,87.6,617.9)])]:
            preds={name:np.array([float(r[mode+'_'+name]) for r in rows]) for name in s.POLICIES}
            stats=s.summary(preds,actual)
            for row,target in zip(stats['contrasts'].values(),expected):
                self.assertEqual(tuple(round(v,1) for v in [row['delta'],*row['interval']]),target)
