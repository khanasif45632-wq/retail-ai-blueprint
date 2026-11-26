"""Independent audit of the delivered analysis snapshot; standard library only."""
import json, math
from pathlib import Path
d=json.loads((Path(__file__).parent/'analysis.json').read_text())
def close(a,b):
    assert math.isclose(a,b,rel_tol=0,abs_tol=1e-7),(a,b)
assert len(d['cases'])==12
assert sum(d['weights'])==1
for c in d['cases']:
    close(sum(a*b for a,b in zip(c['scores'],d['weights'])),c['score'])
order=sorted(d['cases'],key=lambda c:(-c['score'],c['id']))
assert [c['id'] for c in order[:5]]==['UC01','UC02','UC03','UC04','UC05']
for opt,summary in d['tco'].items():
    subtotals={p:sum(q*r for o,n,u,q,r,t in d['costs'] if o==opt and t==p) for p in ['setup','annual','exit']}
    close(subtotals['setup']*1.15+subtotals['annual']*(1+1.05+1.05**2)+subtotals['exit'],summary['total'])
f=d['finance']
benefit=f['revenue']*f['stockout']*f['reduction']*f['recapture']*f['contribution']+f['procurement']*f['waste_rate']*f['waste_reduction']+f['inventory']*f['inventory_reduction']*f['noncapital_carry']
close(benefit,f['annual_benefit'])
release=f['inventory']*f['inventory_reduction']
prior=0; flows=[-d['tco']['Custom']['years'][0]]
for i,a in enumerate(f['adoption']):
    flows.append(benefit*a+release*(a-prior)-d['tco']['Custom']['years'][i+1]);prior=a
for actual,expected in zip(flows,f['cashflows']):close(actual,expected)
close(sum(flows),f['net'])
close(sum(v/(1+f['discount'])**i for i,v in enumerate(flows)),f['npv'])
close(sum(flows)-release,f['operating_net'])
print('Analysis verified: 12 scores, ordered shortlist, 3 cost models, benefit bridge and all cash flows reconcile.')
