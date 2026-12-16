import unittest
from dataclasses import replace
from asc_lab.benchmarks.unified import registry,run_case,paired_interval,Controller
from asc_lab.environments.stress import Shock,StressGame

class BenchmarkTests(unittest.TestCase):
    def test_registry(self):
        a=registry(14,2);self.assertEqual(a,registry(14,2));self.assertEqual(len({c.id for c in a}),8);self.assertEqual(a[0].demand,a[2].demand)
    def test_causal_prefix(self):
        c=registry(14,2)[-1];b=replace(c,demand=c.demand[:5]+(99,)*9,shocks=c.shocks[:5]+(Shock(),)*9)
        for p in ('demand_match','mean_service','cvar'):
            self.assertEqual(run_case(c,p,3,2)[1][:20],run_case(b,p,3,2)[1][:20])
    def test_planner_isolation(self):
        e=StressGame();before=repr(vars(e));Controller('mean','normal',400,14,3,2).prepare(e,4,Shock());self.assertEqual(before,repr(vars(e)))
    def test_paired(self):
        self.assertEqual(paired_interval([3,4,5],[1,2,3]),(2,2,2));self.assertRaises(ValueError,paired_interval,[1],[1,2])
    def test_unsupported_mpc(self):
        with self.assertRaises(ValueError):run_case(registry(14,2)[-1],'central_mpc12')
    def test_repeatability(self):
        c=registry(14,2)[0];self.assertEqual(run_case(c,'cvar_service',3,2),run_case(c,'cvar_service',3,2))

if __name__=='__main__':unittest.main()
