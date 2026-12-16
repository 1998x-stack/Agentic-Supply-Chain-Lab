import json
import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from asc_lab.api.server import Handler, simulate
from asc_lab.agents.protocol import validate_orders
from asc_lab.environments.beer_game import ROLES

class ApiTests(unittest.TestCase):
    def test_simulation(self):
        a = simulate({'profile':'normal','policy':'demand_match','weeks':14})
        self.assertEqual(len(a['trace']),56)
        self.assertEqual(a,simulate(a['config']))
    def test_reject(self):
        for p in ({'weeks':True},{'seed':-1},{'policy':'central_mpc12'},{'extra':1},[],'x',{'profile':[]}):
            with self.assertRaises(ValueError): simulate(p)
    def test_contract(self):
        self.assertEqual(validate_orders(dict.fromkeys(ROLES,4)),(4,4,4,4))
        for v in (True,4.0,-1,61):
            with self.assertRaises(ValueError): validate_orders(dict.fromkeys(ROLES,v))
    def test_http(self):
        with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory='docs')) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base=f'http://127.0.0.1:{server.server_port}'
            try:
                with urlopen(base+'/api/v1/health') as r: self.assertEqual(json.load(r)['status'],'ok')
                req=Request(base+'/api/v1/simulate',data=b'{"policy":"fixed","weeks":14}',headers={'Content-Type':'application/json'})
                with urlopen(req) as r: self.assertEqual(len(json.load(r)['trace']),56)
                with self.assertRaises(HTTPError) as e: urlopen(Request(base+'/api/v1/simulate',data=b'{}',headers={'Content-Type':'text/plain'}))
                self.assertEqual(e.exception.code,415)
            finally: server.shutdown();thread.join()

if __name__=='__main__': unittest.main()
