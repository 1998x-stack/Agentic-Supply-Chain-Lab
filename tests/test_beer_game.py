import unittest
from random import Random
from asc_lab.environments.beer_game import BeerGame, Config, POLICIES, run, demand_path

class TestBeerGame(unittest.TestCase):
    def test_steady_equilibrium(self):
        for policy in POLICIES:
            rows, m = run(policy, [4]*25)
            self.assertTrue(all(r['stock']==12 and r['backlog']==0 and r['order']==4 for r in rows))
            self.assertEqual(m['cost'], 600)
            self.assertEqual(m['fill_rate'], 1)
            self.assertIsNone(m['bullwhip'])

    def test_order_and_transport_delay(self):
        env = BeerGame(Config(order_delay=2, ship_delay=3))
        policies = [lambda o: 9] + [lambda o: 4]*3
        rows = [env.step(4, policies) for _ in range(6)]
        self.assertEqual([r[1]['demand'] for r in rows[:3]], [4, 4, 9])
        self.assertEqual([r[0]['received'] for r in rows], [4, 4, 4, 4, 4, 9])

    def test_conservation_random(self):
        rng = Random(12)
        for delay in (1, 2, 4):
            env = BeerGame(Config(order_delay=delay, ship_delay=delay+1))
            for _ in range(100):
                before_stock, before_backlog = env.stock[:], env.backlog[:]
                rows = env.step(rng.randrange(20), [lambda o: rng.randrange(25)]*4)
                for i, r in enumerate(rows):
                    self.assertEqual(r['stock'], before_stock[i]+r['received']-r['shipped'])
                    self.assertEqual(r['backlog'], before_backlog[i]+r['demand']-r['shipped'])
                env.validate()

    def test_invalid_policy_atomic(self):
        env = BeerGame()
        before = repr(vars(env))
        with self.assertRaises(ValueError):
            env.step(4, [lambda o: -1]*4)
        self.assertEqual(repr(vars(env)), before)

    def test_reproducibility(self):
        d = demand_path('random', 25, 42)
        self.assertEqual(run('reactive', d), run('reactive', demand_path('random', 25, 42)))

    def test_fifo(self):
        env = BeerGame(Config(initial_stock=0, initial_demand=4))
        env.step(10, [lambda o: 0]*4)
        r = env.step(5, [lambda o: 0]*4)[0]
        self.assertEqual(r['backlog'], 7)
        self.assertEqual(r['immediate_fill'], 0)

if __name__ == '__main__':
    unittest.main()
