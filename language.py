import re
def classify(j):
 text=(j.get('description') or {}).get('text') or ''
 ads={'sv':'Swedish','en':'English'}.get(j.get('identified_language'))
 if not ads:
  sv,en=[len(re.findall(r'\b('+p+r')\b',text.lower())) for p in ['och|att|som|är|du|din|vi|för|med','the|and|we|you|your|our|for|with|are']]
  ads='Swedish' if sv>en else 'English' if en>sv else 'Unknown'
 langs={x['label'] for x in (j.get('must_have') or {}).get('languages',[])}
 fields=langs & {'Svenska','Engelska'}
 hits=set()
 for line in re.split(r'[.!?;\n•]|,?\s+(?:but|men|while|whereas)\s+',text.lower()):
  for m in re.finditer(r'\b(swedish|svenska|english|engelska)\b',line):
   ctx=line[max(0,m.start()-68):m.end()+68]
   if re.search(r'meriter|plus|bonus|advantage|preferred|nice to|not required|optional|inget krav|inte ett krav|behöver inte|no swedish|no english|swedish or english|english or swedish|svenska eller engelska|engelska eller svenska|cv in|ansökan på|citizenship|medborgarskap|swedish (company|market|office|authorit|university|law)',ctx):continue
   if re.search(r'fluen|proficien|proficient|command of|communication skills|communicat[ei]|spoken|written|speaking|speak\b|native|verbal|excellent|strong english|language skills|is required|mandatory|flytande|obehindr|tal och skrift|muntligt|skriftligt|behärskar|goda kunskap|kommunicera|uttrycka|talar|skriver|språkkra|är ett krav|\b[cC][12]\b',ctx):
    hits.add('Svenska' if m[0] in ('swedish','svenska') else 'Engelska')
 found=hits|fields
 group=['Not specified','English only','Swedish only','Both'][2*('Svenska' in found)+('Engelska' in found)]
 evidence='Fields + text' if fields and hits-fields else 'Fields' if fields else 'Text match' if hits else 'Check full ad' if j['src']=='JobAd Links' else 'Unconfirmed'
 return group,ads,evidence

def accessibility(group, ad_language, evidence):
    """Prioritisation only. This score is not a probability of employment."""
    if group in ('Swedish only', 'Both'):
        return 'Swedish required'
    if evidence == 'Client dependent':
        return 'Uncertain'
    if group == 'English only' or evidence == 'Swedish optional':
        return 'High'
    return 'Potential' if ad_language == 'English' else 'Uncertain'
