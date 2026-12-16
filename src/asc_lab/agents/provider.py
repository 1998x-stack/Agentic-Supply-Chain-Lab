"""Explicit opt-in Chat Completions-compatible adapter; no SDK or auto-retry."""
from dataclasses import dataclass
from math import isfinite
from time import monotonic
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.parse import urlsplit
from urllib.error import HTTPError
import json
from asc_lab.agents.prompts import messages
from asc_lab.agents.harness import strict_json


@dataclass(frozen=True)
class ProviderConfig:
    endpoint: str
    model: str
    max_calls: int
    max_total_tokens: int
    max_estimated_usd: float
    input_usd_per_million: float
    output_usd_per_million: float
    max_completion_tokens: int = 256
    timeout: float = 30
    completion_limit_field: str = 'max_completion_tokens'

    def __post_init__(self):
        p=urlsplit(self.endpoint)
        if not p.hostname or p.username or p.password or p.fragment or p.query or not (p.scheme=='https' or (p.scheme=='http' and p.hostname in ('localhost','127.0.0.1','::1'))):
            raise ValueError('HTTPS endpoint (or loopback HTTP) required; no URL credentials/query')
        if not self.model.strip(): raise ValueError('explicit model required')
        for k in ('max_calls','max_total_tokens','max_completion_tokens'):
            if type(getattr(self,k)) is not int or getattr(self,k)<1:raise ValueError('invalid '+k)
        for k in ('max_estimated_usd','input_usd_per_million','output_usd_per_million','timeout'):
            v=getattr(self,k)
            if type(v) not in (int,float) or not isfinite(v) or v<0:raise ValueError('invalid '+k)
        if self.timeout<=0 or self.completion_limit_field not in ('max_tokens','max_completion_tokens'):raise ValueError('invalid transport configuration')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


class Ledger:
    """Sequential run-wide budget. Token/USD thresholds are observed-usage stops, not hard billing caps."""
    def __init__(self,config):
        self.config=config;self.events=[];self.tokens=0;self.usd=0.;self.stopped=None
    def permit(self):
        c=self.config
        if self.stopped: return False
        if len(self.events)>=c.max_calls:self.stopped='call_limit'
        elif self.tokens>=c.max_total_tokens:self.stopped='token_limit'
        elif self.usd>=c.max_estimated_usd:self.stopped='estimated_cost_limit'
        return self.stopped is None
    def record(self,event):
        self.events.append(event)
        if event['usage'] is None:
            self.stopped='unknown_usage'
            return
        u=event['usage'];self.tokens+=u['prompt_tokens']+u['completion_tokens']
        self.usd+=(u['prompt_tokens']*self.config.input_usd_per_million+u['completion_tokens']*self.config.output_usd_per_million)/1e6


def usage_of(value):
    if not isinstance(value,dict):return None
    a,b=value.get('prompt_tokens'),value.get('completion_tokens')
    if any(type(v) is not int or v<0 for v in (a,b)):return None
    if 'total_tokens' in value and (type(value['total_tokens']) is not int or value['total_tokens']!=a+b):return None
    return dict(prompt_tokens=a,completion_tokens=b)


class ChatAdapter:
    def __init__(self,config,key,ledger,*,enabled=False):
        if not enabled or not isinstance(key,str) or not key.strip():raise ValueError('explicit provider opt-in and API key required')
        if ledger.config!=config:raise ValueError('ledger configuration mismatch')
        self.config,self.key,self.ledger=config,key,ledger
        self.name='chat:'+config.model
        self.opener=build_opener(ProxyHandler({}),NoRedirect())
    def complete(self,request):
        if not self.ledger.permit():raise RuntimeError('provider budget stopped')
        c=self.config;ctx=json.loads(request);event=dict(week=ctx['week'],role=ctx['observation']['role'],model_requested=c.model,model_returned=None,usage=None,status='transport_error',latency_ms=0)
        body=json.dumps(dict(model=c.model,messages=messages(request),**{c.completion_limit_field:c.max_completion_tokens}),allow_nan=False).encode()
        req=Request(c.endpoint,data=body,headers={'Content-Type':'application/json','Authorization':'Bearer '+self.key},method='POST')
        started=monotonic()
        try:
            with self.opener.open(req,timeout=c.timeout) as res:
                raw=res.read(262145)
            if len(raw)>262144:raise ValueError('response too large')
            data=strict_json(raw.decode('utf-8'))
            if not isinstance(data,dict):raise ValueError('invalid response')
            event['usage']=usage_of(data.get('usage'))
            event['model_returned']=data.get('model') if isinstance(data.get('model'),str) else None
            choice=data['choices'][0]
            content=choice['message']['content']
            if choice.get('finish_reason')!='stop' or not isinstance(content,str):
                event['status']='incomplete_response';raise ValueError('incomplete decision')
            event['status']='ok' if event['usage'] is not None else 'unknown_usage'
            return content
        except HTTPError as e:
            event['status']='http_'+str(e.code)
            raise RuntimeError('provider HTTP failure') from None
        except Exception:
            if event['status']=='transport_error':event['status']='request_or_response_error'
            raise RuntimeError('provider call failed') from None
        finally:
            event['latency_ms']=round((monotonic()-started)*1000,3)
            self.ledger.record(event)
