import csv, subprocess, sys, tempfile, shutil, pathlib
root=pathlib.Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    p=pathlib.Path(temp)
    for name in ('monitor.py','funnel.csv','kpis.sql'):
        shutil.copy(root/name,p)
    def run():
        return subprocess.run([sys.executable,str(p/'monitor.py')],capture_output=True,text=True)
    assert run().returncode==0
    with open(p/'scores.csv') as f: rows=list(csv.DictReader(f))
    assert len(rows)==82
    assert {r['day'] for r in rows if r['alert']=='True'}=={'2026-10-03','2026-10-16','2026-10-30'}
    assert all(r['day']!='2026-10-22' for r in rows)
    data=(p/'funnel.csv').read_text()
    (p/'funnel.csv').write_text(data+data.splitlines()[1]+'\n')
    assert 'UNIQUE constraint' in run().stderr
    (p/'funnel.csv').write_text('\n'.join(data.splitlines()[:-1]))
    assert 'Missing date or method' in run().stderr
    print('PASS: replay, dates, low volume, duplicate rejection and missing method')
