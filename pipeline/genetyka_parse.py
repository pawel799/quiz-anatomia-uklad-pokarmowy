# Parsuje tekst „BAZA POJĘĆ I TERMINÓW Z ZAKRESU GENETYKI” (pdf.txt: hasła „Termin – definicja”, zawijane wiersze;
# docx.txt: sama lista 200 terminów w tej samej kolejności) do app/data/genetyka.json.
# Użycie: python genetyka_parse.py pdf.txt docx.txt ../app/data/genetyka.json [genetyka_prosto.json]
# Opcjonalny 4. argument: uproszczone definicje (id → tekst „Prościej”), napisane prostymi słowami na podstawie
# definicji z bazy, bez dodawania nowych faktów.
import re, json, sys
raw=[re.sub(r'^\s*\d+\|','',l.rstrip('\n')) for l in open(sys.argv[1],encoding='utf-8')]
terms=[t.strip() for t in open(sys.argv[2],encoding='utf-8').read().split('\n') if t.strip()]
if terms[0].startswith('BAZA'): terms=terms[1:]
terms=[re.sub(r'^Chromatosom 4$','Chromatosom',t) for t in terms]
print('docx terms',len(terms))
lines=[l for l in raw if l.strip() and not re.match(r'^-- \d+ of \d+ --$',l.strip()) and not l.startswith('BAZA POJĘĆ')]
ents=[]
for l in lines:
    m=re.match(r'^(.+?) – (.*)$',l)
    if m and len(ents)<len(terms) and m.group(1).strip()==terms[len(ents)]:
        ents.append([m.group(1).strip(),m.group(2).strip()])
    else:
        ents[-1][1]+=' '+l.strip()
print('entries',len(ents))
for i,(t,d) in enumerate(ents):
    if ' – ' in d or '--' in d: print('SUSPECT',i,t,'|',d)
    if not d.rstrip().endswith(('.',')')): print('NOEND',i,t,'|',d)
assert len(ents)==200
PROSTO=json.load(open(sys.argv[4],encoding='utf-8')) if len(sys.argv)>4 else {}
def rec(i,t,d):
    r={'id':i+1,'termin':t,'definicja':d}
    if str(i+1) in PROSTO: r['prosto']=PROSTO[str(i+1)]
    return r
json.dump({'zrodlo':'BAZA POJĘĆ I TERMINÓW Z ZAKRESU GENETYKI','liczba':len(ents),'hasla':[rec(i,t,d) for i,(t,d) in enumerate(ents)]},open(sys.argv[3],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for k in ['Antyrównoległość nici DNA','Białka niehistonowe','Zmienność nieciągła']:
    print([e for e in ents if e[0]==k])
print(ents[-1])
