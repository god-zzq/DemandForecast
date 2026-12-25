import unittest,csv
from pathlib import Path
from influence import delete,contrast
class InfluenceTest(unittest.TestCase):
    def test_identity_and_bounds(self):
        with (Path(__file__).parent/'factorial.csv').open() as f:rows=list(csv.DictReader(f))
        for row in rows:
            error=lambda k:abs(float(row[k])-int(row['actual']))
            self.assertAlmostEqual(contrast(row),error('inputs_only')-error('fit_only'))
        self.assertEqual(delete(rows,7)['positive'],178)
        with self.assertRaises(ValueError):delete(rows,len(rows))
