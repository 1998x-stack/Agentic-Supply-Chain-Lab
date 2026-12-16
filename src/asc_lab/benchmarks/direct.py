"""A2: paired direct-decision benchmark with offline and explicit live modes."""
import argparse,json,os
from dataclasses import asdict
from pathlib import Path
from statistics import mean
from asc_lab.agents.adapters import DeterministicAdapter
from asc_lab.agents.harness import Budget
from asc_lab.agents.prompts import PROMPT_ID,fingerprint
from asc_lab.agents.provider import ProviderConfig,Ledger,ChatAdapter
from asc_lab.agents.runtime import run_episode,replay
from asc_lab.benchmarks.unified import Case,run_case,paired_interval
from asc_lab.environments.beer_game import Observation,POLICIES,Config
from asc_lab.environments.stress import PROFILES,scenario,cvar
from asc_lab.policies.inventory import AdaptiveConfig,make_policies

LOCAL=('fixed','demand_match','base_stock','ses')
BUDGET=Budget(model_calls=1,tool_calls=0,order_cap=60,history_size=8)

class RuleAdapter:
    def __init__(self,method,role):
        self.name='rule:'+method
        self.policy=(make_policies(AdaptiveConfig(method='ses',alpha=.1,gain=.25,z=1),Config())[('retailer','wholesaler','distributor','factory').index(role)] if method=='ses' else POLICIES[method])
    def complete(self,request):
        c=json.loads(request);obs=c['observation']
        o=Observation(**{k:obs[k] for k in Observation.__dataclass_fields__})
        return json.dumps({'order':min(c['order_cap'],self.policy(o))})

def benchmark(output,weeks=14,seeds=2,profiles=PROFILES,provider=None,key=None,include_global=False):
    if type(weeks) is not int or not 14<=weeks<=52 or type(seeds) is not int or not 1<=seeds<=20 or not profiles or len(set(profiles))!=len(profiles) or any(p not in PROFILES for p in profiles):raise ValueError('invalid experiment dimensions')
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    # Never overwrite a previous paid run or lose partial traces.
    if any((out/p).exists() for p in ('episodes.jsonl','provider-events.jsonl','report.json','manifest.json')):raise ValueError('choose a fresh output directory')
    ledger=Ledger(provider) if provider else None
    if provider and (not key or provider.max_estimated_usd<=0 or provider.model=='REPLACE_WITH_PROVIDER_MODEL_ID' or provider.input_usd_per_million+provider.output_usd_per_million<=0):raise ValueError('live run requires key, explicit model, positive spend threshold and configured token rates')
    model_label='llm_direct' if provider else 'stub_direct'
    methods=(*LOCAL,model_label)
    cases=[Case(p,k,tuple(d),tuple(s)) for p in profiles for k in range(600,600+seeds) for d,s in [scenario(p,weeks,k)]]
    planned_calls=len(cases)*weeks*4
    if provider and planned_calls>provider.max_calls:raise ValueError(f'planned {planned_calls} calls exceed max_calls')
    manifest=dict(schema_version='2',mode='live' if provider else 'offline_stub',prompt_id=PROMPT_ID,prompt_sha256=fingerprint(),budget=asdict(BUDGET),provider=asdict(provider) if provider else None,planned_model_calls=planned_calls,cases=[c.record() for c in cases],include_global=include_global)
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    episodes=[];completed=0
    with (out/'episodes.jsonl').open('x',encoding='utf-8') as f,(out/'provider-events.jsonl').open('x',encoding='utf-8') as usage:
        for case in cases:
            if ledger and not ledger.permit():break
            for method in methods:
                start=len(ledger.events) if ledger else 0
                if method in LOCAL:factory=lambda role:RuleAdapter(method,role)
                elif provider:factory=lambda role:ChatAdapter(provider,key,ledger,enabled=True)
                else:factory=lambda role:DeterministicAdapter('direct')
                record=run_episode(case,factory,BUDGET);replay(case,record)
                actual=ledger.events[start:] if ledger else []
                for e in actual:usage.write(json.dumps(dict(case=case.id,**e),allow_nan=False)+'\n')
                usage.flush()
                valid_usage=[e['usage'] for e in actual if e['usage'] is not None]
                metrics=dict(**record['metrics'],provider_calls=len(actual),
                             unknown_usage=sum(e['usage'] is None for e in actual),
                             prompt_tokens=sum(u['prompt_tokens'] for u in valid_usage),
                             completion_tokens=sum(u['completion_tokens'] for u in valid_usage),
                             latency_ms=sum(e['latency_ms'] for e in actual),
                             estimated_usd=sum((u['prompt_tokens']*provider.input_usd_per_million+u['completion_tokens']*provider.output_usd_per_million)/1e6 for u in valid_usage))
                # Missing usage must not be misreported as a complete zero-cost run.
                row=dict(case=case.id,profile=case.profile,method=method,scope='local',**metrics)
                episodes.append(row);f.write(json.dumps(dict(summary=row,record=record),allow_nan=False)+'\n');f.flush()
            if include_global:
                for method in ('mean_service','central_mpc12'):
                    if method=='central_mpc12' and case.profile!='normal':continue
                    metrics,trace=run_case(case,method)
                    row=dict(case=case.id,profile=case.profile,method=method,scope='global_reference',**{k:v for k,v in metrics.items() if k not in ('case','profile','policy')},cap_violations=sum(r['order']>BUDGET.order_cap for r in trace))
                    episodes.append(row);f.write(json.dumps(dict(summary=row,trace=trace),allow_nan=False)+'\n');f.flush()
            completed+=1
    summary=[]
    for p in profiles:
        ref={r['case']:r for r in episodes if r['profile']==p and r['method']=='demand_match'}
        for method in (*methods,'mean_service','central_mpc12'):
            rs=[r for r in episodes if r['profile']==p and r['method']==method]
            if not rs:continue
            base=[ref[r['case']] for r in rs]
            d,lo,hi=paired_interval([r['cost'] for r in rs],[r['cost'] for r in base])
            fd,fl,fh=paired_interval([r['fill'] for r in rs],[r['fill'] for r in base])
            summary.append(dict(profile=p,method=method,scope=rs[0]['scope'],n=len(rs),cost=mean(r['cost'] for r in rs),fill=mean(r['fill'] for r in rs),cvar75=cvar([r['cost'] for r in rs]),cost_delta=d,cost_interval=[lo,hi] if len(rs)>1 else None,fill_delta=fd,fill_interval=[fl,fh] if len(rs)>1 else None,fallbacks=sum(r['fallbacks'] for r in rs),provider_calls=sum(r.get('provider_calls',0) for r in rs),unknown_usage=sum(r.get('unknown_usage',0) for r in rs)))
    report=dict(mode=manifest['mode'],planned_cases=len(cases),completed_cases=completed,episodes=len(episodes),local_decisions=sum(weeks*4 for r in episodes if r['scope']=='local'),summary=summary,provider_usage=None if not ledger else dict(calls=len(ledger.events),known_tokens=ledger.tokens,known_estimated_usd=ledger.usd,unknown_usage=sum(e['usage'] is None for e in ledger.events),stop_reason=ledger.stopped,planned_calls=planned_calls))
    (out/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',default='results/direct');p.add_argument('--weeks',type=int,default=14);p.add_argument('--seeds',type=int,default=2);p.add_argument('--profiles',nargs='+',choices=PROFILES,default=list(PROFILES));p.add_argument('--include-global',action='store_true');p.add_argument('--live',action='store_true');p.add_argument('--provider-config',type=Path)
    a=p.parse_args()
    if a.live!=bool(a.provider_config):p.error('--live and --provider-config must be supplied together')
    provider=ProviderConfig(**json.loads(a.provider_config.read_text())) if a.live else None
    print(json.dumps(benchmark(a.output,a.weeks,a.seeds,a.profiles,provider,os.environ.get('ASC_MODEL_API_KEY') if a.live else None,a.include_global),indent=2))
if __name__=='__main__':main()
