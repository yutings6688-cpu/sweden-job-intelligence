"""Generate a GitHub-safe SVG directly from SQL outputs."""
from pathlib import Path
import csv,html
rows=list(csv.DictReader(open('results/segments.csv')))
t=next(csv.DictReader(open('results/totals.csv')))
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="552" viewBox="0 0 1120 552" role="img" aria-label="Sweden job snapshot and skill overlap by role"><rect width="1120" height="552" rx="20" fill="#102e48"/>']
def label(x,y,text,size=18,color='#f4f8fc',bold=500):
    s.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{bold}">{html.escape(str(text))}</text>')
mint='#83e2ca'
muted='#b5ccde'
label(42,44,'SWEDEN     /     DATA &amp; AI     /     13 DEC 2026'.replace('&amp;','&'),15,mint,700)
label(42,94,'Where do SQL and Power BI overlap?',36,'white',700)
label(42,133,f"{t['ads']} ads     ·     {t['employers']} employers     ·     {t['joint_ads']} of {t['bi_ads']} Power BI ads also mention SQL",20,muted)
for x,name in zip([42,310,423,555,710,854],['ROLE','ADS','SQL','POWER BI','BOTH','SQL GIVEN BI']):
    label(x,191,name,15,mint,700)
for i,r in enumerate(sorted(rows,key=lambda a:-int(a['bi_ads']))):
    y=234+51*i
    s.append(f'<path d="M42 {y-30}H1078" stroke="#34516b"/>')
    for x,k in zip([42,310,423,555,710],['Role','ads','sql_ads','bi_ads','joint_ads']):
        label(x,y,r[k],19)
    if int(r['bi_ads'])>=5:
        label(854,y,r['sql_given_bi_pct']+'%',20,mint,700)
    else:
        label(854,y,'Small base',17,muted)
label(42,513,'Rates hidden below five Power BI ads. Mentions can include optional skills.',16,muted)
Path('preview.svg').write_text(''.join(s)+'</svg>')
