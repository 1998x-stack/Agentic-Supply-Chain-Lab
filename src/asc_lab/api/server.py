"""Local research HTTP API. Serves the static frontend on the same origin."""
import argparse
import json
from pathlib import Path
from threading import BoundedSemaphore
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from asc_lab.benchmarks.unified import Case, METHODS, run_case
from asc_lab.environments.stress import PROFILES, scenario

POLICIES = tuple(p for p in METHODS if p != 'central_mpc12')
LIMITS = {'weeks': (14, 30, 20), 'seed': (0, 999999, 400), 'horizon': (2, 8, 5), 'samples': (2, 8, 5)}


def simulate(payload):
    if not isinstance(payload, dict) or set(payload) - {'profile', 'policy', *LIMITS}:
        raise ValueError('invalid or unknown request fields')
    profile = payload.get('profile', 'compound')
    policy = payload.get('policy', 'mean_service')
    if profile not in PROFILES or policy not in POLICIES:
        raise ValueError('unsupported profile or policy')
    values = {}
    for key, (lo, hi, default) in LIMITS.items():
        v = payload.get(key, default)
        if type(v) is not int or not lo <= v <= hi:
            raise ValueError(f'{key} must be an integer in [{lo}, {hi}]')
        values[key] = v
    d, shocks = scenario(profile, values['weeks'], values['seed'])
    case = Case(profile, values['seed'], tuple(d), tuple(shocks))
    summary, trace = run_case(case, policy, values['horizon'], values['samples'])
    return {'schema_version': '1', 'config': {'profile': profile, 'policy': policy, **values},
            'summary': summary, 'trace': trace, 'scenario': case.record()}


class Handler(SimpleHTTPRequestHandler):
    slots = BoundedSemaphore(2)
    def setup(self):
        self.request.settimeout(20)
        super().setup()
    def send_json(self, status, payload):
        body = json.dumps(payload, allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)
    def list_directory(self, path):
        self.send_error(404)
        return None
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/api/v1/health':
            self.send_json(200, {'status': 'ok', 'schema_version': '1'})
        elif path == '/api/v1/catalog':
            self.send_json(200, {'profiles': PROFILES, 'policies': POLICIES, 'limits': LIMITS})
        elif path.startswith('/api/'):
            self.send_json(404, {'error': 'unknown endpoint'})
        else:
            super().do_GET()
    def do_POST(self):
        if urlsplit(self.path).path != '/api/v1/simulate':
            return self.send_json(404, {'error': 'unknown endpoint'})
        if self.headers.get_content_type() != 'application/json':
            return self.send_json(415, {'error': 'application/json required'})
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if not 1 <= n <= 8192:
                return self.send_json(413, {'error': 'request size out of range'})
            payload = json.loads(self.rfile.read(n))
        except (ValueError, OSError):
            return self.send_json(400, {'error': 'invalid JSON body'})
        if not self.slots.acquire(blocking=False):
            return self.send_json(503, {'error': 'server busy'})
        try:
            result = simulate(payload)
        except ValueError as e:
            return self.send_json(400, {'error': str(e)})
        except Exception:
            self.log_error('simulation failure')
            return self.send_json(500, {'error': 'simulation failed'})
        finally:
            self.slots.release()
        self.send_json(200, result)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int, default=8000)
    p.add_argument('--docs', type=Path, default=Path('docs'))
    a = p.parse_args()
    if not (a.docs / 'index.html').is_file():
        p.error('build the static site first')
    from functools import partial
    with ThreadingHTTPServer(('127.0.0.1', a.port), partial(Handler, directory=str(a.docs.resolve()))) as server:
        print(f'http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()

if __name__ == '__main__':
    main()
