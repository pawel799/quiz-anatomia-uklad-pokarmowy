# ann.json + nazwy/synonimy z app/data/<dział>.json -> app/data/zdjecia.json
import json, os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(D, '..', 'app')
A = json.load(open(os.path.join(D, 'ann.json'), encoding='utf-8'))
SECTIONS = [['moczowy', 'Układ moczowy'], ['nerka', 'Nerka'], ['pecherz', 'Pęcherz moczowy'], ['zenski', 'Rozrodczy żeński'],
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
}
ORDER = ['mocz_karta', 'mocz_ryc51', 'nerka_ryc52', 'pecherz_szkic', 'zenski_karta', 'meski_karta', 'meski_ryc56', 'oddech_karta', 'krtan_ryc41',
         'krtan_ryc42', 'oddech_ryc43', 'pluca_karta', 'segmenty_netter', 'pecherzyki_karta_a', 'pecherzyki_karta_b', 'serce_karta']
syn = {}
for s, _ in SECTIONS:
    f = os.path.join(APP, 'data', s + '.json')
    if os.path.exists(f):
        for e in json.load(open(f, encoding='utf-8')): syn.setdefault(e['name'], set()).update(e.get('syn', []))
photos, missing = [], []
assert sorted(ORDER) == sorted(A), set(A) ^ set(ORDER)
for pid in ORDER:
    a = A[pid]; w, h = Image.open(os.path.join(APP, 'zdjecia', pid + '.webp')).size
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
