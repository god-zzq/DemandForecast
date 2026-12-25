import unittest
import numpy as np
if __package__:
    from . import factorial as model, replay
else:
    import factorial as model
    import replay


class FactorialTests(unittest.TestCase):
    def test_independent_validation(self):
        h,y=replay.observations()
        baseline=replay.tune(h,y)
        stop=(replay.VALID_END-replay.START).days+1
        for x in (h,y):
            x[stop:]=[1000000]*(len(x)-stop)
        self.assertEqual(replay.tune(h,y),baseline)
        self.assertEqual({d:min(scores,key=scores.get) for d,scores in baseline.items()},replay.PENALTIES)

    def test_interaction(self):
        actual=np.zeros(184)
        preds={key:np.full(184,value) for key,value in zip(model.POLICIES,[1,3,5,10])}
        result=model.summarize(preds,actual)['comparisons']
        self.assertEqual(result['interaction']['mean'],3)
        self.assertEqual(result['interaction']['interval'],[3,3])
        self.assertEqual(result['overall']['mean'],9)

    def test_crossed_policies(self):
        preds,actual=model.experiment()
        result=model.summarize(preds,actual)
        self.assertEqual([round(result['mae'][k],1) for k in model.POLICIES],[778.9,798.0,991.7,1023.4])
        for name,expected in zip(('fit_first','fit_second','inputs_first','inputs_second','interaction'),
                                [(19.1,0.4,47.9,110),(31.7,14.7,51.6,128),(212.8,96.0,366.1,125),
                                 (225.4,109.1,375.0,131),(12.6,-3.7,29.9,103)]):
            row=result['comparisons'][name]
            self.assertEqual(tuple(round(v,1) for v in [row['mean'],*row['interval'],row['positive_days']]),expected)
