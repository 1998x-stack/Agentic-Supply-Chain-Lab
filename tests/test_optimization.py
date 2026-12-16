import unittest
from asc_lab.environments.beer_game import BeerGame, Config
from asc_lab.planning.optimization import oracle, central_plan, mpc, execute, solve_plan
from itertools import product

class OptimizationTests(unittest.TestCase):
    def test_oracle_replay_and_relaxation(self):
        for c in (Config(),Config(order_delay=2,ship_delay=1,initial_stock=3)):
            lp,ip,rows=oracle([4,8,0,5,9,3],c,cap=20)
            self.assertTrue(ip.optimal)
            self.assertAlmostEqual(ip.objective,sum(r['cost'] for r in rows))
            self.assertLessEqual(lp.objective,ip.objective+1e-6)
    def test_bruteforce_tiny(self):
        c=Config(initial_stock=0,initial_demand=0,order_delay=1,ship_delay=1)
        d=[1,2];lp,ip,_=oracle(d,c,cap=1)
        vals=[]
        for q in product(range(2),repeat=8):
            env=BeerGame(c);rows=[r for t in range(2) for r in execute(env,d[t],q[t*4:t*4+4])];vals.append(sum(r['cost'] for r in rows))
        self.assertAlmostEqual(ip.objective,min(vals));self.assertLessEqual(lp.objective,min(vals)+1e-6)
    def test_causal_prefix(self):
        for mode in (True,False):
            a,_=mpc([4,5,6,90,2,7],centralized=mode,horizon=4)
            b,_=mpc([4,5,6,0,9,0],centralized=mode,horizon=4)
            self.assertEqual(a[:12],b[:12])
    def test_zero_and_cap(self):
        c=Config(initial_stock=0,initial_demand=0)
        lp,ip,rows=oracle([0]*5,c,cap=2);self.assertEqual(ip.objective,0)
        rows,_=mpc([50]*6,c,cap=2);self.assertTrue(all(0<=r['order']<=2 for r in rows))
    def test_invalid(self):
        with self.assertRaises(ValueError):central_plan(BeerGame(),[-1])
        with self.assertRaises(ValueError):mpc([4],alpha=0)
        with self.assertRaises(ValueError):solve_plan([0],[0],[[0]],[],[4],local_lead=0)

if __name__=='__main__':unittest.main()
