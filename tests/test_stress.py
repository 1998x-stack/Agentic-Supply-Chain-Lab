import unittest
from random import Random
from asc_lab.environments.beer_game import BeerGame,Config,POLICIES
from asc_lab.environments.stress import StressGame,Shock,scenario,run,choose,cvar,draw_shock,recovery

class StressTests(unittest.TestCase):
    def test_no_shock_parity(self):
        for c in (Config(),Config(order_delay=2,ship_delay=3)):
            for p in POLICIES.values():
                a,b=BeerGame(c),StressGame(c)
                for d in [4]*4+[8,0,9,6]*5:
                    x=a.step(d,[p]*4);y=b.step(d,Shock(),[p]*4)
                    self.assertEqual(x,[{k:r[k] for k in x[0]} for r in y])
    def test_capacity_and_conservation(self):
        env=StressGame();rng=Random(6)
        for t in range(60):
            before=env.stock[:];b=env.backlog[:]
            rows=env.step(rng.randrange(20),draw_shock('compound',rng,t%5==0),[lambda o:rng.randrange(30)]*4)
            env.validate()
            for i,r in enumerate(rows):
                self.assertEqual(r['stock'],before[i]+r['received']-r['shipped']);self.assertEqual(r['backlog'],b[i]+r['demand']-r['shipped']);self.assertLessEqual(r['stock'],24);self.assertLessEqual(r['shipped'],10)
            self.assertLessEqual(rows[3]['production_release'],0 if t%5==0 else 8)
    def test_outage_pending_and_delay(self):
        e=StressGame(Config(initial_stock=0,initial_demand=0));ps=[lambda o:0]*3+[lambda o:4]
        e.step(0,Shock(production=0),ps);self.assertEqual(e.pending,4)
        e.step(0,Shock(extra=(0,0,0,2),production=3),ps);self.assertEqual(e.pending,5);self.assertEqual(e.goods[3][6],3)
    def test_causality(self):
        d,s=scenario('compound',14,300);d2=d[:5]+[99]*9;s2=s[:5]+[Shock()]*9
        for method in ('mean_plan','worst_plan','cvar_service'):
            _,a,x=run(method,'compound',d,s,5,horizon=4,samples=3);_,b,y=run(method,'compound',d2,s2,5,horizon=4,samples=3)
            self.assertEqual(a[:20],b[:20]);self.assertEqual(x[:5],y[:5])
    def test_planner_does_not_mutate(self):
        e=StressGame();before=repr(vars(e));choose(e,4,Shock(),'normal',4,Random(1),'mean_plan',horizon=3,samples=3);self.assertEqual(before,repr(vars(e)))
    def test_cvar(self):
        self.assertEqual(cvar([1,2,3,4],.5),3.5);self.assertEqual(cvar([1,2,3,4],.75),4);self.assertAlmostEqual(cvar([1,2,3],.5),8/3)
    def test_invalid_atomic(self):
        e=StressGame();before=repr(vars(e))
        with self.assertRaises(ValueError):e.step(4,Shock(),[lambda o:-1]*4)
        self.assertEqual(before,repr(vars(e)))
    def test_recovery(self):
        shocks=[Shock(production=0)]+[Shock()]*3
        trace=[dict(demand=4,immediate_fill=4)]*16
        self.assertEqual(recovery(trace,shocks),(3,False));self.assertEqual(recovery(trace[:8],shocks[:2]),(1,True))

if __name__=='__main__':unittest.main()
