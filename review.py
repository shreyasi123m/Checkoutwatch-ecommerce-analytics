"""Generate local, unsent incident drafts from the CheckoutWatch replay."""
import json
import math
from datetime import date
from pathlib import Path

def facts(record):
    d, methods = record['today'], record['methods']
    day = date.fromisoformat(d['day']).isoformat()
    def check(condition, field):
        if not condition:
            raise ValueError(f'{day} | Check {field}')
    check({m['method'] for m in methods} == {'Card','UPI'} and len(methods)==2, 'methods')
    check(all(m['day']==day for m in methods), 'method dates')
    for source, total in [('sessions','visits'),('attempts','tries'),('paid','orders'),('timeouts','errors')]:
        check(sum(m[source] for m in methods)==d[total], total)
    for name,num,den in [('conversion','orders','visits'),('payment','orders','tries'),('attempt_rate','tries','visits')]:
        check(math.isclose(d[name], d[num]/d[den]), name)
    lines = [f'# CheckoutWatch | {day} | Simulated data', '',
             f"Sessions {d['visits']} | Attempts {d['tries']} | Orders {d['orders']} | Timeouts {d['errors']}",
             f"Checkout attempt rate {d['attempt_rate']:.2%} (typical {record['typical_attempt_rate']:.2%})",
             f"Conversion {d['conversion']:.2%} | Payment success {d['payment']:.2%}",
             '', '## Alerts']
    seen = set()
    for s in record['signals']:
        if not s['alert']:
            continue
        k = s['metric']
        check(k in ('conversion','payment') and k not in seen and s['day']==day, 'alert key')
        check(math.isclose(s['actual'], d[k]), k)
        seen.add(k)
        lines.append(f"- {k.title()} {d[k]:.2%} vs {s['baseline']:.2%} baseline ({100*(d[k]-s['baseline']):+.2f} percentage points)")
    check(seen, 'missing alert')
    lines += ['', '## Payment methods']
    for m in methods:
        lines.append(f"- {m['method']} | {m['paid']} of {m['attempts']} paid | {m['timeouts']} timeouts")
    return day, '\n'.join(lines), len(seen)

import hashlib, html, webbrowser
from email.message import EmailMessage
from email.policy import SMTP

root = Path(__file__).resolve().parent
NOTES = {
    "2026-10-03": [
        "Payments Engineering",
        "UPI accounted for 196 of 201 timeouts",
        "Customers reached payment at slightly above the typical rate, but many attempts failed to complete. A delay in the UPI payment path could explain the pattern. Compare provider response times for UPI and cards. Match timeout records against late confirmations before estimating lost orders."
    ],
    "2026-10-16": [
        "Product Analytics",
        "Fewer sessions reached payment",
        "Only 284 of 9,775 sessions reached payment. Of those attempts, 92.61% succeeded. The drop appears earlier in the funnel. A checkout issue or a change in traffic mix could explain it. Compare checkout events with server logs to check tracking, then break down attempt rates by device and traffic source."
    ],
    "2026-10-30": [
        "Payments Operations",
        "Payment success fell despite clearing the 85% floor",
        "Payment success was 2.37 percentage points below the previous eight Fridays’ average. The decline cleared the two-point alert threshold. A change in decline patterns is one possibility. Compare response codes with earlier Fridays, then check each method against its own baseline before attributing the decline to a provider."
    ]
}
def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()

def run(source, launch=False):
    read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
    data = read(source)
    sample = {'2026-10-03': '562c0ecc4e64377a3132c1ab97e2bb4d50289032b8b3b01668dd4896ab322815', '2026-10-16': 'f9118c330887ac71ac0982fd2b92621e0c86d3058929bdef201a1fcc1d595c28', '2026-10-30': '7725f43acbb973cc1cd93a85f81707f547c693d598639322f6f972c8d404416c'}
    notes = NOTES
    items = [facts(r) for r in data]
    if len({x[0] for x in items}) != len(items):
        raise ValueError('Duplicate dates')
    output = Path.home()/'CheckoutWatch_Reports'/digest([data,notes])[:16]
    page = output/'index.html'
    if not page.exists():
        output.mkdir(exist_ok=True,parents=True)
        cards = []
        for r,(day,body,count) in zip(data,items):
            if sample.get(day)==digest(r):
                owner,title,note = notes[day]
                origin='ChatGPT draft prepared from this simulation'
            else:
                pay=any(s['metric']=='payment' and s['alert'] for s in r['signals'])
                owner='Payments Engineering' if pay else 'Product Analytics'
                title='Review payment completion' if pay else 'Review conversion'
                note='Compare response codes and timeouts by method.' if pay else 'Compare checkout events and traffic mix.'
                origin='Rule-based draft for new evidence'
            report=f'{body}\n\n## {title}\n\n{note}\n\nSuggested owner — {owner}\n\n{origin}. Cause unconfirmed. Human review required.\n'
            (output/(day+'.md')).write_text(report,encoding='utf8')
            msg=EmailMessage(policy=SMTP)
            msg['Subject']=f'[Simulation | Review] {day} — {title}'
            msg['X-Unsent']='1'
            msg.set_content(report)
            (output/(day+'.eml')).write_bytes(msg.as_bytes())
            cards.append(f'<article><small>{day} · {owner}</small><h2>{html.escape(title)}</h2><p>{html.escape(note)}</p><details><summary>Inspect evidence</summary><pre>{html.escape(body)}</pre></details><p>{origin} · <a download href="{day}.eml">Email draft</a></p></article>')
        page.write_text('''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>CheckoutWatch | Review</title>
<style>body{background:#edf4f6;color:#163349;font:17px/1.55 system-ui;margin:5% auto;padding:0 4%;max-width:880px}article{background:white;border-left:5px solid #00776e;padding:24px;margin:20px 0;border-radius:10px}small,a,summary{color:#00655e;font-weight:bold}summary{cursor:pointer}h2{margin:8px 0;line-height:1.25}pre{white-space:pre-wrap;font-size:14px}article p:last-child{font-size:14px}</style>
<small>GLOWCART / SIMULATED DATA</small><h1>CheckoutWatch · Incident review</h1>''' + f'{len(items)} incident days · {sum(i[2] for i in items)} alerts · Causes unconfirmed. Review before sharing.'+''.join(cards),encoding='utf8')
    print(page)
    if launch:
        webbrowser.open(page.as_uri())
    return page

if __name__=='__main__':
    import sys
    source = root/'pipeline'/'evidence.json'
    if not source.exists():
        raise SystemExit("Run python pipeline/monitor.py first.")
    run(source, '--no-browser' not in sys.argv)
