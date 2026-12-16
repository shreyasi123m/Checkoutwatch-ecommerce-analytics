"""Run with Python 3.10+. All data and incidents are fictional."""
import csv, datetime as dt, json, random, sqlite3, statistics, os, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
rng=random.Random(41)
start=dt.date(2026,8,3)
truth={61:'UPI timeout surge',74:'fewer payment starts',88:'mild payment deterioration'}
def save(name, rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def generate():
    rows=[]
    for i in range(98):
        day=start+dt.timedelta(days=i)
        # Weekend shoppers are more likely to start payment.
        intent=(.075 if day.weekday()>4 else .055)+rng.gauss(0,.002)
        if i==74: intent=.029
        for method,share in [('UPI',.6),('Card',.4)]:
            n=int(share*(180 if i==80 else rng.randint(9500,11000)))
            attempts=round(n*intent)
            success=.93+rng.gauss(0,.008)
            if i==61 and method=='UPI': success=.48
            if i==88: success-=.032
            paid=round(attempts*success)
            timeout=round((attempts-paid)*(.85 if i==61 and method=='UPI' else .2))
            rows.append(dict(day=str(day),method=method,sessions=n,attempts=attempts,paid=paid,timeouts=timeout))
    save('funnel',rows)
if not Path('funnel.csv').exists(): generate()
db=sqlite3.connect(':memory:')
db.row_factory=sqlite3.Row
db.execute("""CREATE TABLE funnel(day TEXT,method TEXT,sessions INTEGER,attempts INTEGER,
 paid INTEGER,timeouts INTEGER, PRIMARY KEY(day,method),
 CHECK(sessions>=attempts AND attempts>=paid+timeouts AND paid>=0 AND timeouts>=0))""")
with open('funnel.csv') as f:
    for r in csv.DictReader(f):
        db.execute('INSERT INTO funnel VALUES(?,?,?,?,?,?)',[r['day'],r['method']]+[int(r[k]) for k in ('sessions','attempts','paid','timeouts')])
daily=[dict(r) for r in db.execute(Path('kpis.sql').read_text())]
if len(daily)!=98: raise ValueError('Expected 98 days')
for i,r in enumerate(daily):
    if r['day']!=str(start+dt.timedelta(days=i)) or {x[0] for x in db.execute('SELECT method FROM funnel WHERE day=?',(r['day'],))}!={'Card','UPI'}:
        raise ValueError('Missing date or method')
save('daily',daily)
scores=[]
alerts=[]
for i,r in enumerate(daily):
    if i<56 or r['business_rule']=='review volume': continue
    history=[daily[i-j] for j in range(7,57,7) if daily[i-j]['business_rule']!='review volume']
    if len(history)<6: continue
    signals=[]
    for metric,floor,gap in [('conversion',.04,.005),('payment',.85,.02)]:
        values=[h[metric] for h in history]
        avg=statistics.mean(values)
        sd=statistics.stdev(values)
        actual=r[metric]
        z=(actual-avg)/sd if sd else None
        unusual=z is not None and abs(z)>2
        flag=actual<floor or (unusual and actual<avg and avg-actual>=gap)
        row=dict(day=r['day'],metric=metric,actual=actual,baseline=avg,sd=sd,z=z,
                 outlier=unusual,alert=flag,history_days=len(values))
        scores.append(row)
        if flag: signals.append(row)
    if signals:
        segments=[dict(x) for x in db.execute('SELECT * FROM funnel WHERE day=?',(r['day'],))]
        alerts.append(dict(today=r,signals=signals,methods=segments,
                           typical_attempt_rate=statistics.mean(h['attempt_rate'] for h in history)))
save('scores',scores)
Path('evidence.json').write_text(json.dumps(alerts,indent=2))
expected={str(start+dt.timedelta(days=i)) for i in truth}
found={a['today']['day'] for a in alerts}
print('Detected',sorted(found),'False positives',sorted(found-expected),'Missed',sorted(expected-found))
print('Rows',len(scores),'Raw two-sided outliers',sum(x['outlier'] for x in scores))
for a in alerts:
    r=a['today']
    print(r,[(s['metric'],round(s['baseline'],4),s['z']) for s in a['signals']])
    print(a['methods'])
    lines=['SIMULATION | '+r['day']+' | Cause unconfirmed']
    for s in a['signals']:
        lines.append(f"{s['metric']}: {s['actual']:.2%} vs {s['baseline']:.2%} typical")
    lines.append(f"Payment starts: {r['attempt_rate']:.2%} vs {a['typical_attempt_rate']:.2%} typical")
    for m in a['methods']:
        lines.append(f"{m['method']}: {m['paid']}/{m['attempts']} paid, {m['timeouts']} timeouts")
    lines.append('Check gateway logs and response codes.' if any(s['metric']=='payment' for s in a['signals']) else 'Check traffic mix, checkout events and recent releases.')
    folder=Path('drafts')
    if '--ai' in sys.argv:
        from openai import OpenAI
        folder=Path('ai_drafts')
        folder.mkdir(exist_ok=True)
        if (folder/(r['day']+'.txt')).exists(): continue
        result=OpenAI().responses.create(model=os.environ['OPENAI_MODEL'],store=False,
            instructions=Path('prompt.txt').read_text(),input=json.dumps(a))
        if not result.output_text.strip(): raise ValueError('No AI text')
        lines.append('AI draft for review\n'+result.output_text)
    folder.mkdir(exist_ok=True)
    (folder/(r['day']+'.txt')).write_text('\n'.join(lines),encoding='utf8')
