import unittest
from asc_lab.environments.beer_game import Config, Observation
from asc_lab.policies.inventory import AdaptiveConfig, AdaptivePolicy, make_policies
from asc_lab.benchmarks.inventory import run, candidates, demand_path

class InventoryTests(unittest.TestCase):
    def test_equilibrium(self):
        for method in ('ma','ses'):
            m,rows=run(AdaptiveConfig(method=method,gain=.5,z=2),[4]*25,include_trace=True)
            self.assertEqual(m['cost'],600)
            self.assertTrue(all(r['order']==4 and r['forecast']==4 for r in rows))
    def test_forecast_math_and_causality(self):
        o=Observation('retailer',8,8,0,8,24,4,12)
        for method,expected in [('ma',5),('ses',5.2)]:
            p=AdaptivePolicy(AdaptiveConfig(method=method),Config(),'retailer');p(o)
            self.assertAlmostEqual(p.forecast,expected)
            self.assertEqual(p.last['forecast_error'],4)
        _,a=run(AdaptiveConfig(),[4,5,6,99],include_trace=True)
        _,b=run(AdaptiveConfig(),[4,5,6,0],include_trace=True)
        self.assertEqual(a[:12],b[:12])
    def test_lead_role_and_local_memory(self):
        ps=make_policies(AdaptiveConfig(),Config(order_delay=2,ship_delay=3))
        self.assertEqual([p.lead for p in ps],[5,5,5,3]);self.assertEqual(len({id(p.history) for p in ps}),4)
    def test_nonnegative_and_repeatable(self):
        d=demand_path('bursts',52,101)
        for _,p in candidates():
            a,rows=run(p,d,include_trace=True)
            self.assertEqual(a,run(p,d));self.assertTrue(all(type(r['order']) is int and r['order']>=0 for r in rows))
    def test_safety_and_gain(self):
        o=Observation('retailer',8,8,0,8,24,4,12)
        p=AdaptivePolicy(AdaptiveConfig(z=1),Config(),'retailer');p(o)
        self.assertAlmostEqual(p.last['safety'],12+4*3**.5)
        p=AdaptivePolicy(AdaptiveConfig(gain=.5),Config(),'retailer');p(o)
        self.assertEqual(p.last['order'],8)
    def test_invalid(self):
        for kw in ({'window':0},{'alpha':0},{'gain':2},{'z':-1},{'buffer':float('nan')}):
            with self.assertRaises(ValueError): AdaptiveConfig(**kw)
    def test_grid(self):
        g=dict(candidates());self.assertEqual(len(g),54)

if __name__=='__main__': unittest.main()
