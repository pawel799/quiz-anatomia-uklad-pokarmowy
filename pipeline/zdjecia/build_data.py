# ann.json + nazwy/synonimy z app/data/<dział>.json -> app/data/zdjecia.json
import json, os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(D, '..', 'app')
A = json.load(open(os.path.join(D, 'ann.json'), encoding='utf-8'))
SECTIONS = [['moczowy', 'Układ moczowy'], ['nerka', 'Nerka'], ['nefron', 'Nefron (K13)'], ['pecherz', 'Pęcherz moczowy'], ['zenski', 'Rozrodczy żeński'],
            ['meski', 'Rozrodczy męski'], ['oddechowy', 'Układ oddechowy'], ['pecherzyki', 'Pęcherzyki płucne'], ['serce', 'Serce']]
TITLES = {
 'mocz_karta': 'Karta pracy – nerki, nadnercza i duże naczynia (model)', 'mocz_ryc51': 'Ryc. 5.1 – nerki i nadnercza',
 'nerka_ryc52': 'Ryc. 5.2 – budowa nerki (przekrój)', 'pecherz_szkic': 'Pęcherz moczowy i gruczoł krokowy – szkic z zajęć',
 'zenski_karta': 'Karta pracy – miednica żeńska, przekrój pośrodkowy', 'meski_karta': 'Karta pracy – miednica męska, przekrój pośrodkowy',
 'meski_ryc56': 'Ryc. 5.6 – męskie narządy moczowo-płciowe', 'oddech_karta': 'Karta pracy – krtań, tchawica i drzewo oskrzelowe (model)',
 'krtan_ryc41': 'Ryc. 4.1 – chrząstki krtani (widok od tyłu)', 'krtan_ryc42': 'Ryc. 4.2 – jama krtani',
 'oddech_ryc43': 'Ryc. 4.3 – krtań, tchawica i płuca', 'pluca_karta': 'Karta pracy – płuca i naczynia śródpiersia (model)',
 'segmenty_netter': 'Segmenty oskrzelowo-płucne – widok z boku', 'pecherzyki_karta_a': 'Karta pracy – pęcherzyki płucne (model, ujęcie 1)',
 'pecherzyki_karta_b': 'Karta pracy – pęcherzyki płucne (model, ujęcie 2)', 'serce_karta': 'Karta pracy – serce w klatce piersiowej (model)',
 # zdjęcia modeli fizycznych
 'retro_model': 'Model – przestrzeń zaotrzewnowa: nerki, nadnercza i duże naczynia',
 'nerka_model_przekroj': 'Model nerki – przekrój (kora, rdzeń, piramidy)',
 'nefron_model_blok': 'Model K13 – przód: strefa A (nerka), strefa C i strefa F (ciałko nerkowe)',
 'nefron_model_tablica': 'Model K13 – tył: strefy B, C i D (nefrony i naczynia)',
 'nerka_model_kora': 'Model K13 – bok: kora i rdzeń z pętlą nefronu i przekrojami kanalików',
 'k13_strefa_E': 'Model K13 – strefa E: ciałko nerkowe, pętla nefronu i przekroje kanalików',
 'pecherz_model_polowki': 'Model pęcherza moczowego – dwie połówki z gruczołem krokowym',
 'nefron_model_cialko': 'Model ciałka nerkowego 3B (powiększenie): kłębuszek, torebka, bieguny',
 'zenski_netter342': 'Netter, tablica 342 – narządy miednicy u kobiety, przekrój pośrodkowy',
 'zenski_model_reka': 'Model żeński – przekrój pośrodkowy miednicy (w ręce)',
 'zenski_model_przekroj': 'Model miednicy żeńskiej 3B – ciąża, przekrój pośrodkowy',
 'zenski_model_miednica': 'Model miednicy żeńskiej 3B – widok z boku',
 'meski_model_reka': 'Model męski – przekrój prącia, jądro i moszna (w ręce, ujęcie 1)',
 'meski_model_reka2': 'Model męski – prącie, jądro i moszna (w ręce, ujęcie 2)',
 'meski_model_reka3': 'Model męski – prącie i jądro (w ręce, ujęcie 3)',
 'meski_model_miednica': 'Model miednicy męskiej 3B – widok z boku',
 'serce_model_przod': 'Model serca – widok od tyłu, otwarte komory',
 'serce_model_przekroj': 'Model serca – przekrój czołowy (jamy serca)',
 'serce_model': 'Model serca – widok od tyłu (przedsionki)',
}
# kolejność: w każdym dziale najpierw zdjęcia modeli fizycznych, potem karty pracy i ryciny
ORDER = ['retro_model', 'mocz_karta', 'mocz_ryc51',
         'nerka_model_przekroj', 'nerka_ryc52',
         'nefron_model_blok', 'nefron_model_tablica', 'nerka_model_kora', 'k13_strefa_E', 'nefron_model_cialko',
         'pecherz_model_polowki', 'pecherz_szkic',
         'zenski_model_reka', 'zenski_model_przekroj', 'zenski_model_miednica', 'zenski_karta', 'zenski_netter342',
         'meski_model_reka', 'meski_model_reka2', 'meski_model_reka3', 'meski_model_miednica', 'meski_karta', 'meski_ryc56',
         'oddech_karta', 'krtan_ryc41', 'krtan_ryc42', 'oddech_ryc43', 'pluca_karta', 'segmenty_netter',
         'pecherzyki_karta_a', 'pecherzyki_karta_b',
         'serce_model_przekroj', 'serce_model_przod', 'serce_model', 'serce_karta']
syn = {}
for s, _ in SECTIONS:
    f = os.path.join(APP, 'data', s + '.json')
    if os.path.exists(f):
        for e in json.load(open(f, encoding='utf-8')): syn.setdefault(e['name'], set()).update(e.get('syn', []))
photos, missing = [], []
assert sorted(ORDER) == sorted(A), set(A) ^ set(ORDER)
for pid in ORDER:
    a = A[pid]; w, h = Image.open(os.path.join(APP, 'zdjecia', pid + '.webp')).size
    if not a['items']: continue
    items = []
    for it in a['items']:
        s = set(it.get('syn', [])) | syn.get(it['name'], set())
        if it['name'] not in syn and not it.get('syn'): missing.append((pid, it['name']))
        items.append({'name': it['name'], 'syn': sorted(s), 'x': round(it['x'] / w, 4), 'y': round(it['y'] / h, 4)})
    photos.append({'id': pid, 'section': a['section'], 'title': TITLES[pid], 'src': f'zdjecia/{pid}.webp', 'w': w, 'h': h, 'items': items})
out = {'sections': SECTIONS, 'photos': photos}
json.dump(out, open(os.path.join(APP, 'data', 'zdjecia.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for s, t in SECTIONS:
    ps = [p for p in photos if p['section'] == s]
    print(f"{t}: {len(ps)} zdj., {sum(len(p['items']) for p in ps)} znaczników, {len({i['name'] for p in ps for i in p['items']})} różnych nazw")
print('razem', sum(len(p['items']) for p in photos), 'znaczników; bez synonimów w działach:', missing)
