import json
import unittest
from copy import deepcopy
from dataclasses import replace
from asc_lab.agents.adapters import DeterministicAdapter
from asc_lab.agents.harness import Budget,Harness
from asc_lab.agents.runtime import run_episode,replay
from asc_lab.benchmarks.unified import Case
from asc_lab.environments.beer_game import Observation
from asc_lab.environments.stress import Shock,scenario


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.obs=Observation('retailer',8,5,0,8,24,4,12)
    def decision(self,mode,budget=Budget()):
        return Harness('retailer',DeterministicAdapter(mode),budget).decide(self.obs,1)
    def test_direct_tool(self):
        for mode,calls,tools in [('direct',1,0),('tool',2,1)]:
            q,e=self.decision(mode);self.assertEqual(q,8);self.assertIsNone(e['fallback']);self.assertEqual((e['model_calls'],e['tool_calls']),(calls,tools))
    def test_failures(self):
        for mode,reason in [('invalid','invalid_order'),('error','adapter_error'),('loop','tool_budget')]:
            q,e=self.decision(mode);self.assertEqual(q,8);self.assertEqual(e['fallback'],reason)
    def test_budget(self):
        for budget,reason in [(Budget(model_calls=1),'model_budget'),(Budget(request_bytes=1),'request_budget'),(Budget(response_bytes=1),'response_budget')]:
            q,e=self.decision('tool',budget);self.assertEqual(q,8);self.assertEqual(e['fallback'],reason)
        q,e=self.decision('invalid',Budget(order_cap=3));self.assertEqual(q,3)
    def test_strict_actions(self):
        class Adapter:
            name='custom'
            def complete(self,request):return self.raw
        a=Adapter()
        for raw,reason in [('{"order":1,"order":2}','invalid_json'),('{"order":NaN}','invalid_json'),('{"order":4.0}','invalid_order'),('{"tool":"shell","args":{}}','tool_error'),('{"order":4,"extra":1}','invalid_action')]:
            a.raw=raw;q,e=Harness('retailer',a).decide(self.obs,1);self.assertEqual(e['fallback'],reason);self.assertEqual(q,8)
    def test_history_and_role(self):
        h=Harness('retailer',DeterministicAdapter(),Budget(history_size=2))
        for t in range(4): h.decide(self.obs,t+1)
        self.assertEqual(h.history,[8,8]);self.assertRaises(ValueError,h.decide,replace(self.obs,role='factory'),5)
    def test_replay_and_tamper(self):
        d,s=scenario('compound',14,500);c=Case('compound',500,tuple(d),tuple(s))
        record=run_episode(c,lambda role:DeterministicAdapter('tool'))
        record=json.loads(json.dumps(record));self.assertEqual(replay(c,record),record['trace'])
        bad=deepcopy(record);bad['decisions'][0]['observation']['stock']+=1
        self.assertRaises(ValueError,replay,c,bad)
        bad=deepcopy(record);bad['trace'][0]['stock']+=1
        self.assertRaises(ValueError,replay,c,bad)
    def test_causality_and_isolation(self):
        d,s=scenario('compound',14,500);c=Case('compound',500,tuple(d),tuple(s));other=replace(c,demand=c.demand[:5]+(99,)*9,shocks=c.shocks[:5]+(Shock(),)*9)
        factory=lambda role:DeterministicAdapter('tool')
        a,b=run_episode(c,factory),run_episode(other,factory)
        self.assertEqual(a['decisions'][:20],b['decisions'][:20]);self.assertEqual(a['trace'][:20],b['trace'][:20])
        for e in a['decisions']:
            self.assertEqual(len(e['history']),min(8,e['week']-1));self.assertEqual(e['role'],e['observation']['role'])

if __name__=='__main__':unittest.main()
