import unittest
from pathlib import Path
import csv
import numpy as np
from attribution import *

ROOT=Path(__file__).parent
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=read_fx(ROOT/"data"/"fred_fx_2024_2025.csv")
        cls.targets=read_targets(ROOT/"data"/"monthly_weights.csv")
        cls.rows=attribution(cls.data,cls.targets)
        cls.summary=aggregate(cls.rows)
    def test_returns(self): self.assertEqual(len(self.data),250)
    def test_targets(self): self.assertEqual(len(self.targets),12)
    def test_rows(self): self.assertEqual(len(self.rows),750)
    def test_daily_identity(self):
        for r in self.rows: self.assertAlmostEqual(sum(r[6:]),r[2]-r[3],places=12)
    def test_linked_identity(self):
        for s in self.summary: self.assertAlmostEqual(sum(s[3:7]),s[7],places=12)
    def test_reference(self):
        with open(ROOT/"data"/"strategy_reference.csv",newline="") as file:
            reference={r["model"]:float(r["net_return"]) for r in csv.DictReader(file)}
        for s in self.summary:
            self.assertAlmostEqual(s[1],reference[s[0]],places=12)
            self.assertAlmostEqual(s[2],reference[BENCHMARK],places=12)
    def test_same_return_limit(self): self.assertAlmostEqual(carino_coeff(.1,.1),1/1.1)
    def test_cost_free(self):
        for r in attribution(self.data,self.targets,cost_bps=0): self.assertEqual(r[-1],0)
    def test_bad_contributions(self):
        with self.assertRaises(ValueError): link([.02],[.01],[[0.,0.]])
    def test_negative_cost(self):
        with self.assertRaises(ValueError): attribution(self.data,self.targets,cost_bps=-1)
    def test_factor_collapse(self):
        c=link([.02,.04],[.01,.03],[[.01,0],[.01,0]])
        self.assertAlmostEqual(c.sum(),1.02*1.04-1.01*1.03)
if __name__=="__main__":unittest.main()
