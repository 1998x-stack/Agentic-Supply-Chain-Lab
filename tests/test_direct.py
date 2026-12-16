import json,tempfile,threading,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from asc_lab.agents.provider import ProviderConfig,Ledger,ChatAdapter,usage_of
from asc_lab.agents.prompts import messages
from asc_lab.agents.harness import Harness,Budget
from asc_lab.environments.beer_game import Observation
from asc_lab.benchmarks.direct import benchmark

class FakeHandler(BaseHTTPRequestHandler):
    requests=[]
    missing=False
    redirect=False
    def do_POST(self):
        self.__class__.requests.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
        if self.redirect:
            self.send_response(302);self.send_header('Location','http://127.0.0.1:1/');self.end_headers();return
        data=dict(model='fake',choices=[dict(finish_reason='stop',message=dict(content='{"order":5}'))])
        if not self.missing:data['usage']=dict(prompt_tokens=100,completion_tokens=10,total_tokens=110)
        b=json.dumps(data).encode();self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def log_message(self,*args):pass

class DirectTests(unittest.TestCase):
    def setUp(self):
        FakeHandler.requests=[];FakeHandler.missing=False;FakeHandler.redirect=False
        self.server=ThreadingHTTPServer(('127.0.0.1',0),FakeHandler)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.thread.join);self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.c=ProviderConfig('http://127.0.0.1:'+str(self.server.server_port)+'/v1/chat/completions','fake',2,1000,1,1,2)
        self.obs=Observation('retailer',8,5,0,8,24,4,12)
    def test_http_and_budget(self):
        ledger=Ledger(self.c);a=ChatAdapter(self.c,'fake-key',ledger,enabled=True);h=Harness('retailer',a,Budget(model_calls=1,tool_calls=0))
        self.assertEqual(h.decide(self.obs,1)[0],5);self.assertEqual(h.decide(self.obs,2)[0],5)
        q,e=h.decide(self.obs,3);self.assertEqual(q,8);self.assertEqual(e['fallback'],'adapter_error')
        self.assertEqual(len(FakeHandler.requests),2);self.assertEqual(ledger.tokens,220);self.assertAlmostEqual(ledger.usd,.00024)
        request=FakeHandler.requests[0];local=json.loads(request['messages'][1]['content'])
        self.assertEqual(set(local),{'week','observation','demand_history','order_cap'});self.assertNotIn('tools',request);self.assertEqual(request['max_completion_tokens'],256)
    def test_missing_usage_stops(self):
        FakeHandler.missing=True;ledger=Ledger(self.c);h=Harness('retailer',ChatAdapter(self.c,'fake',ledger,enabled=True),Budget(model_calls=1,tool_calls=0))
        self.assertEqual(h.decide(self.obs,1)[0],5);self.assertEqual(h.decide(self.obs,2)[0],8);self.assertEqual(ledger.stopped,'unknown_usage');self.assertEqual(len(FakeHandler.requests),1)
    def test_redirect_and_optin(self):
        self.assertRaises(ValueError,ChatAdapter,self.c,'fake',Ledger(self.c))
        FakeHandler.redirect=True;ledger=Ledger(self.c);h=Harness('retailer',ChatAdapter(self.c,'fake',ledger,enabled=True))
        self.assertEqual(h.decide(self.obs,1)[0],8);self.assertEqual(ledger.events[0]['status'],'http_302');self.assertEqual(ledger.stopped,'unknown_usage')
    def test_usage_validation(self):
        self.assertIsNone(usage_of({'prompt_tokens':True,'completion_tokens':1}));self.assertIsNone(usage_of({'prompt_tokens':2,'completion_tokens':1,'total_tokens':99}))
    def test_offline_pairing(self):
        with tempfile.TemporaryDirectory() as d:
            r=benchmark(d,14,1,('compound',));self.assertEqual(r['episodes'],5);self.assertEqual(r['local_decisions'],280);self.assertIsNone(r['provider_usage'])
            row=next(x for x in r['summary'] if x['method']=='stub_direct');self.assertEqual(row['cost_delta'],0);self.assertEqual(row['fill_delta'],0)
            self.assertRaises(ValueError,benchmark,d,14,1,('compound',))
    def test_live_preflight(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertRaises(ValueError,benchmark,d,14,1,('normal',),self.c,'fake');self.assertEqual(FakeHandler.requests,[])
    def test_live_mock_run(self):
        from dataclasses import replace
        config=replace(self.c,max_calls=56,max_total_tokens=10000)
        with tempfile.TemporaryDirectory() as d:
            r=benchmark(d,14,1,('normal',),config,'fake');self.assertEqual(r['provider_usage']['calls'],56);self.assertEqual(r['provider_usage']['known_tokens'],6160)
            self.assertEqual(r['episodes'],5);self.assertEqual(len(Path(d,'provider-events.jsonl').read_text().splitlines()),56)

if __name__=='__main__':unittest.main()
