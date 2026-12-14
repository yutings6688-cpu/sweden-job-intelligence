"""Generate derived labels locally from the private snapshot. No ad text is exported."""
import csv, json, re
from collections import Counter
from pathlib import Path

TITLES = [
 ('Internship / Graduate',r'\b(intern(ship)?|trainee|graduate programme?|summer intern|praktik\w*|examensarbete|exjobb|master.?s thesis)\b'),
 ('Lead / Manager',r'\b(lead|manager|head of|director|chef|teamledare|team lead|chief)\b|enhetschef|gruppchef'),
 ('Senior',r'\b(senior|sr|principal|staff engineer|staff data|experienced|erfaren|specialist senior)\b'),
 ('Junior',r'\b(junior|jr|juniora)\b'),
 ('Entry-level',r'\b(entry.level|nyexaminerad\w*|new grad|recent graduate)\b'),
 ('Mid-level',r'\b(mid.level|intermediate|medior)\b')]
NUM=r'(?<![\d.,])(\d{1,2})(?:\s*[-–]\s*\d{1,2})?\s*\+?\s*(?:years?[’\x27]?|yrs|års?)\b'
YEARS=re.compile(NUM+r'\s+(?:(?:of|av|relevant|professional|work|working|hands.on|praktisk|documented|documenterad|yrkesmässig|industry|technical|combined|previous|proven)\s+){0,5}(?:experience|erfarenhet|arbetslivserfarenhet|yrkeserfarenhet)|(?:experience|erfarenhet)\s+(?:of at least|på minst|i minst|of|på)\s+'+NUM)
OPTIONAL=r'preferred|a plus|nice.to.have|meriterande|bonus|advantage|önskvärt|optional'
REQUIRED=r'must have|required|mandatory|krav\b|krävs|ska ha|essential'
def extract(row, text):
    title=row['Title'].lower()
    text=' '.join((text or '').lower().split())
    level=next((k for k,p in TITLES if re.search(p,title)),None)
    years=set()
    for m in YEARS.finditer(text):
        before=text[max(0,m.start()-45):m.start()]
        if re.search(r'we have|company has|our team|vi har|tillsammans|meriterande|preferred|combined|more than a century',before):continue
        y=int(m[1] or m[2])
        if y<=20:years.add(y)
    basis='Title' if level else 'Unconfirmed'
    if not level and re.search(r'no (?:prior |previous )?(?:work )?experience (?:is )?(?:needed|required)|ingen tidigare erfarenhet krävs|nyexaminerad',text):
        level,basis='Entry-level','Text'
    if not level and len(years)==1:
        n=next(iter(years))
        level,basis=('Entry-level' if n==0 else 'Junior' if n<=2 else 'Mid-level' if n<=4 else 'Senior'),'Years proxy'
    hints={}
    for skill in row['Skills'].split(', '):
        if skill=='No match':continue
        cues=set()
        pattern=r'(?<!\w)'+re.escape(skill.lower())+r'(?!\w)'
        for m in re.finditer(pattern,text):
            clause=re.split(r'[.;!?•]',text[max(0,m.start()-65):m.start()])[-1]+' '+re.split(r'[.;!?•]',text[m.end():m.end()+45])[0]
            if re.search(OPTIONAL+r'|not required|inget krav',clause):cues.add('Optional')
            elif re.search(REQUIRED,clause):cues.add('Required')
        if len(cues)==1:hints[skill]=next(iter(cues))
    return dict(Level=level or 'Unconfirmed',Basis=basis,Years=sorted(years),Hints=hints)

if __name__=='__main__':
    raw=json.loads(Path('data/raw/expanded/ads.json').read_text())
    rows=csv.DictReader(open('snapshot/SwedenAds.csv',encoding='utf-8-sig'))
    labels={j['AdID']:extract(j,raw[j['AdID']]['description']['text']) for j in rows}
    print(Counter(x['Level'] for x in labels.values()),Counter(x['Basis'] for x in labels.values()),sum(bool(x['Years']) for x in labels.values()))
    print(Counter(y for j in labels.values() for y in j['Hints'].values()))
    Path('job-signals.json').write_text(json.dumps(labels,indent=1,ensure_ascii=False)+'\n')
