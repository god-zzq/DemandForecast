import unittest
import numpy as np
if __package__:
    from . import forecast as f
else:
    import forecast as f


class DemandTest(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual((len(f.VALID), len(f.TEST)), (175, 184))
        self.assertEqual(max(f.VALID), min(f.TEST)-8)

    def test_lag(self):
        for d in f.DELAYS:
            indicator = np.arange(100.)
            row = f.features(70, d, indicator*0, indicator)
            latest = 69-d
            same = 56 if d == 7 else 63
            self.assertEqual(row[-5:], [latest, latest-3, latest-13.5, same, same-7])
            self.assertEqual(sum(row[:7]), 1)

    def test_hidden_outcomes(self):
        h,y = f.read()
        for d in f.DELAYS:
            x = f.design(d,h,y)
            for t in (min(f.VALID), min(f.TEST), max(f.TEST)):
                hidden = y.copy()
                hidden[t-d:] += 1000000
                other = f.design(d,h,hidden)
                np.testing.assert_array_equal(x[:t-34],other[:t-34])
                np.testing.assert_array_equal(f.predict(t,d,x,y,f.GRID),
                                              f.predict(t,d,other,hidden,f.GRID))

    def test_reference_solver(self):
        h,y = f.read()
        for d in f.DELAYS:
            t = min(f.TEST)
            x = f.design(d,h,y)
            train = x[:t-d-35]
            z = (train-train.mean(0))/train.std(0)
            a = np.column_stack([np.ones(len(z)),z])
            stacked = np.vstack([a,np.diag([0]+[10]*z.shape[1])])
            labels = np.r_[y[35:t-d],np.zeros(a.shape[1])]
            weights = np.linalg.lstsq(stacked,labels,rcond=None)[0]
            query = np.r_[1,(x[t-35]-train.mean(0))/train.std(0)]
            self.assertAlmostEqual(f.predict(t,d,x,y,[100])[0], max(0,query@weights))

    def test_constant(self):
        y = np.full(731,17.)
        x = f.design(7,y*0,y)
        np.testing.assert_array_equal(f.predict(600,7,x,y,f.GRID), np.full(5,17.))

    def test_resampling(self):
        np.testing.assert_array_equal(f.interval(np.ones(184)), [1,1])
