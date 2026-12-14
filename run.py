"""Rebuild the frozen case study from derived data. No external dependencies."""
import csv, json, sqlite3, os, subprocess, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def read(file):
    with open('snapshot/'+file+'.csv',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

rows=read('SwedenAds')
from language import accessibility
assert all(accessibility(r['LanguageGroup'],r['AdLanguage'],r['Evidence'])==r['Accessibility'] for r in rows)
db=sqlite3.connect(':memory:')
names=list(rows[0])
db.execute('CREATE TABLE raw('+','.join('"'+k+'" '+('INT' if k in names[7:11] else 'TEXT') for k in names)+')')
db.executemany('INSERT INTO raw VALUES('+','.join('?'*len(names))+')',[tuple(r.values()) for r in rows])
db.commit()
db.executescript(Path('analysis.sql').read_text())
def query(q):
    return db.execute(q).fetchall()
assert query('PRAGMA foreign_key_check')==[]
assert query('SELECT * FROM totals')==[(584,271,176,91,56,236)]
assert query('SELECT count(*) FROM raw r JOIN ads a USING(AdID) WHERE r."SQL"<>a."SQL" OR r.Python<>a.Python OR r."Power BI"<>a."Power BI" OR r."Both tools"<>a."Both tools"')==[(0,)]
assert dict(query('SELECT LanguageGroup,count(*) FROM ads GROUP BY 1'))=={'Both':149,'English only':122,'Swedish only':74,'English ad · unclear':132,'Swedish ad · unclear':107}
assert dict(query('SELECT Accessibility,count(*) FROM ads GROUP BY 1'))=={'High':142,'Potential':111,'Uncertain':108,'Swedish required':223}
assert {r['source']:int(r['selected']) for r in read('sources') if int(r['selected'])}==dict(query('SELECT Source,count(*) FROM ads GROUP BY 1'))
assert all(r['URL'].startswith('https://') and r['Snapshot']=='2026-12-13' for r in rows)
Path('results').mkdir(exist_ok=True)
for view,order in [('totals','1'),('segments','1'),('skill_lift','1,7,2'),('sensitivity','1'),('quality','2 DESC,1')]:
    cur=db.execute(f'SELECT * FROM {view} ORDER BY {order}')
    with open(f'results/{view}.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow([c[0] for c in cur.description])
        w.writerows(cur)
print(query('SELECT count(*) FROM BridgeSkills'),query('SELECT count(*) FROM DimSkill'))
with sqlite3.connect('market.sqlite') as out:
    db.backup(out)
subprocess.run([sys.executable,'powerbi.py'],check=True)
import base64,zlib,re
model=json.loads(Path('PowerBI/Market.SemanticModel/model.bim').read_text())['model']
fields=set()
for table in model['tables']:
    name=table['name']
    fields.update((name,c['name']) for c in table['columns']+table.get('measures',[]))
    payload=re.search(r'FromText\("([^"]+)',table['partitions'][0]['source']['expression'])[1]
    assert json.loads(zlib.decompress(base64.b64decode(payload),-15))==[list(r) for r in query('SELECT * FROM '+name+' ORDER BY 1,2')]
for r in model['relationships']:
    for side in ['from','to']:
        assert (r[side+'Table'],r[side+'Column']) in fields
for f in Path('PowerBI').rglob('visual.json'):
    for v in json.loads(f.read_text())['visual']['query']['queryState'].values():
        for item in v['projections']:
            assert tuple(item['queryRef'].split('.')) in fields
print('Validated all model rows, relationship keys and visual references.')
for r in rows:
    for k in names[7:11]:
        r[k]=int(r[k])
signals=json.loads(Path('job-signals.json').read_text())
areas=json.loads(Path('metro.json').read_text())
metro={city:area for area,cities in areas.items() for city in cities}
assert len(metro)==sum(map(len,areas.values()))==51
geo=json.loads(Path('sweden.json').read_text())
assert len(signals)==len(rows) and set(signals)=={r['AdID'] for r in rows}
for r in rows:
    label=signals[r['AdID']]
    assert set(label['Hints'])<=set(r['Skills'].split(', '))
    assert set(label['Hints'].values())<={'Optional','Required'}
    assert r['Municipality']=='Unknown' or r['Municipality'] in geo['cities']
    r['Metro']=metro.get(r['Municipality'],'Unknown' if r['Municipality']=='Unknown' else 'Other Sweden')
    r.update(label)
html=Path('explorer.html').read_text().replace('__GEO__',json.dumps(geo,ensure_ascii=False).replace('<',r'<')).replace('__DATE__',rows[0]['Snapshot']).replace('__ROWS__',json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c'))
Path('dashboard.html').write_text(html)
subprocess.run([sys.executable,'scripts/preview.py'],check=True)
