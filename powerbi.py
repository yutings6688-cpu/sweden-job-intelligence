import csv,json,base64,zlib,hashlib
from pathlib import Path
base='https://developer.microsoft.com/json-schemas/fabric/'
root=Path('PowerBI')
def dump(path,d):
    f=root/path;f.parent.mkdir(exist_ok=True,parents=True);f.write_text(json.dumps(d,indent=2,ensure_ascii=False))
def meta(path,s,**d):dump(path,{'$schema':base+s+'/schema.json',**d})
def report(path,s,**d):meta('Market.Report/definition/'+path,'item/report/definition/'+s,**d)
meta('Market.pbip','pbip/pbipProperties/1.0.0',version='1.0',artifacts=[dict(report=dict(path='Market.Report'))],settings=dict(enableAutoRecovery=True))
meta('Market.Report/definition.pbir','item/report/definitionProperties/2.0.0',version='4.0',datasetReference=dict(byPath=dict(path='../Market.SemanticModel')))
meta('Market.SemanticModel/definition.pbism','item/semanticModel/definitionProperties/1.0.0',version='1.0',settings={})
import sqlite3
db=sqlite3.connect('market.sqlite')
measures={
 'Ads':'COUNTROWS(FactAds)',
 'Employers':'DISTINCTCOUNT(FactAds[EmployerID])',
 'Matching ads':'COALESCE(DISTINCTCOUNT(BridgeSkills[AdID]),0)',
 'Mention rate':'DIVIDE([Matching ads],[Ads])',
 'SQL ads':'CALCULATE([Matching ads], DimSkill[Skill]="SQL")',
 'BI ads':'CALCULATE([Matching ads], DimSkill[Skill]="Power BI")',
 'Joint ads':'VAR ids = CALCULATETABLE(VALUES(BridgeSkills[AdID]),DimSkill[Skill]="SQL") RETURN CALCULATE([BI ads],KEEPFILTERS(ids))',
 'SQL given BI':'DIVIDE([Joint ads],[BI ads])',
 'Extra beyond SQL':'VAR baseline = CALCULATETABLE(VALUES(BridgeSkills[AdID]),DimSkill[Skill]="SQL") RETURN COALESCE(COUNTROWS(EXCEPT(VALUES(BridgeSkills[AdID]),baseline)),0)',
 'High access':'COALESCE(CALCULATE([Ads],KEEPFILTERS(FactAds[Accessibility]="High")),0)',
 'Potential access':'COALESCE(CALCULATE([Ads],KEEPFILTERS(FactAds[Accessibility]="Potential")),0)',
 'High share':'DIVIDE([High access],[Ads])',
 'Unclear ads':'COALESCE(CALCULATE([Ads],KEEPFILTERS(DimLanguage[LanguageGroup] IN {"English ad · unclear","Swedish ad · unclear"})),0)',
 'No skill match':'[Ads]-CALCULATE([Matching ads],REMOVEFILTERS(DimSkill))',
 'Summary ads':'COALESCE(CALCULATE([Ads],KEEPFILTERS(DimSource[Source]="JobAd Links")),0)',
 'High per employer':'AVERAGEX(VALUES(FactAds[EmployerID]),[High share])'
}
tables=[]
owners={k:'FactAds' for k in measures}
dims=['DimEmployer','DimRole','DimSource','DimLocation','DimLanguage','DimSkill']
for t in ['FactAds']+dims+['BridgeSkills']:
    cur=db.execute('SELECT * FROM '+t+' ORDER BY 1,2')
    cols=[x[0] for x in cur.description]
    rows=[list(r) for r in cur]
    payload=base64.b64encode(zlib.compress(json.dumps(rows,ensure_ascii=False).encode(),9)[2:-4]).decode()
    def kind(x):
        return 'int64' if x.endswith('ID') and x!='AdID' else 'dateTime' if x in ('Posted','Snapshot') else 'string'
    types={'string':'type text','dateTime':'type datetime','int64':'Int64.Type'}
    expr='Table.TransformColumnTypes(Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("'+payload+'",BinaryEncoding.Base64),Compression.Deflate)),{'+','.join(json.dumps(x) for x in cols)+'}),{'+','.join('{"'+x+'",'+types[kind(x)]+'}' for x in cols)+'},"en-US")'
    columns=[]
    for x in cols:
        owners.setdefault(x,t)
        col=dict(name=x,dataType=kind(x),sourceColumn=x,summarizeBy='none',isHidden=kind(x)=='int64')
        if kind(x)=='dateTime':col['formatString']='yyyy-MM-dd'
        if x=='URL':col['dataCategory']='WebUrl'
        columns.append(col)
    table=dict(name=t,columns=columns,partitions=[dict(name=t,mode='import',source=dict(type='m',expression=expr))])
    if t=='FactAds':
        table['measures']=[dict(name=k,expression=v,formatString='0.0%' if k in ['Mention rate','SQL given BI','High share','High per employer'] else '#,0') for k,v in measures.items()]
    tables.append(table)
rels=[]
for t in dims+['FactAds']:
    key='AdID' if t=='FactAds' else t[3:]+'ID'
    rels.append(dict(name='To'+t,fromTable='BridgeSkills' if t in ['DimSkill','FactAds'] else 'FactAds',fromColumn=key,toTable=t,toColumn=key))
dump('Market.SemanticModel/model.bim',dict(name='Market',compatibilityLevel=1567,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=rels)))
Path('docs/measures.dax').write_text('\n\n'.join(k+' = '+v for k,v in measures.items())+'\n')
report('version.json','versionMetadata/1.0.0',version='2.0.0')
report('report.json','report/2.0.0',themeCollection={})
def uid(s):return hashlib.sha1(s.encode()).hexdigest()[:20]
pages=['01 Market overview','02 Skill strategy','03 English access','04 Source quality','05 Explore ads']
report('pages/pages.json','pagesMetadata/1.0.0',pageOrder=list(map(uid,pages)),activePageName=uid(pages[0]))
def field(x):
    t=owners[x]
    return dict(field={('Measure' if x in measures else 'Column'):dict(Expression=dict(SourceRef=dict(Entity=t)),Property=x)},queryRef=t+'.'+x,nativeQueryRef=x)
def visual(kind,x,y,w,h,**groups):
    global seq
    seq+=1
    v=uid(p+str(seq))
    state={k:dict(projections=[field(a) for a in names]) for k,names in groups.items()}
    report(folder+'visuals/'+v+'/visual.json','visualContainer/2.1.0',name=v,position=dict(x=x,y=y,width=w,height=h,z=seq,tabOrder=seq),visual=dict(visualType=kind,query=dict(queryState=state),drillFilterOtherVisuals=True))
layouts=[
 (['Municipality','Accessibility'],['Ads','Employers','High share','SQL given BI'],
 [['Role','Ads','SQL ads','BI ads','Joint ads','SQL given BI','High access','Potential access'],['Municipality','Ads','Employers','High share','Unclear ads']]),
 (['Role','Accessibility'],['SQL ads','BI ads','Joint ads','SQL given BI'],
 [['Skill','Matching ads','Mention rate','Extra beyond SQL'],['Role','Ads','SQL ads','BI ads','Joint ads','SQL given BI']]),
 (['Role','Municipality'],['High access','High share','High per employer','Potential access'],
 [['Accessibility','Ads','Employers','Unclear ads'],['LanguageGroup','AdLanguage','Evidence','Ads']]),
 (['Role','Source'],['Ads','Unclear ads','Summary ads','No skill match'],
 [['Source','Ads','Employers','Summary ads','Unclear ads','No skill match'],['Evidence','Ads','High access','Potential access']]),
 (['Role','Municipality','Accessibility','LanguageGroup'],['Ads','Employers','High access','Potential access'],
 [['AdID','Title','Employer','Municipality','LanguageGroup','Evidence','Accessibility','Posted','URL']])]
for p,(filters,cards,grids) in zip(pages,layouts):
    seq=0
    folder='pages/'+uid(p)+'/'
    report(folder+'page.json','page/2.0.0',name=uid(p),displayName=p,displayOption='FitToPage',width=1280,height=780)
    dx=1240//len(filters)
    for k,c in enumerate(filters):
        visual('slicer',20+k*dx,12,dx-10,134,Values=[c])
    for k,c in enumerate(cards):
        visual('card',20+k*310,156,300,108,Values=[c])
    dy=496//len(grids)
    for k,grid in enumerate(grids):
        visual('tableEx',20,274+k*dy,1230,dy-10,Values=grid)
