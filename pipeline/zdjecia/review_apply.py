# notes_r8/ops.json + notes_r8/ann_before_r9.json -> zdjecia_src/ann.json (+ notes_r8/review.md)
# ops[pid] = {"<1-based idx>": ["keep", why] | ["del", why] | ["move", name, x, y, why]}, ops[pid]["add"] = [[name,x,y,why],...], ops[pid]["cover"]=[...]
import json, os
D = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(D, '..', 'notes_r8')
A = json.load(open(os.path.join(N, 'ann_before_r9.json'), encoding='utf-8'))
O = json.load(open(os.path.join(N, 'ops.json'), encoding='utf-8'))
log = ['# Review markerów – r9 (10.12.2026)', '', 'Legenda: KEEP = zostaje, MOVE = przesunięty/zmieniona nazwa, DEL = usunięty, ADD = dodany.', '']
tot = {}
for pid, a in A.items():
    o = O.get(pid, {}); new = []; t = tot.setdefault(a['section'], {'keep': 0, 'move': 0, 'del': 0, 'add': 0})
    log.append(f'## {pid} ({a["section"]})' + ('' if o else ' – NIE SPRAWDZONE'))
    for i, it in enumerate(a['items'], 1):
        op = o.get(str(i), ['keep', '']); k = op[0]
        if k == 'keep': new.append(it); t['keep'] += 1; log.append(f'- {i}. KEEP {it["name"]} ({it["x"]},{it["y"]}) {op[1] if len(op)>1 else ""}')
        elif k == 'del': t['del'] += 1; log.append(f'- {i}. DEL {it["name"]} ({it["x"]},{it["y"]}) – {op[1]}')
        elif k == 'move':
            n = dict(it); n['name'], n['x'], n['y'] = op[1], op[2], op[3]
            if op[1] != it['name']: n.pop('syn', None)
            new.append(n); t['move'] += 1
            log.append(f'- {i}. MOVE {it["name"]} ({it["x"]},{it["y"]}) -> {op[1]} ({op[2]},{op[3]}) – {op[4]}')
    for nm, x, y, why in o.get('add', []):
        new.append({'name': nm, 'x': x, 'y': y}); t['add'] += 1; log.append(f'- ADD {nm} ({x},{y}) – {why}')
    if 'cover' in o: a['cover'] = o['cover']; log.append(f'- cover: {o.get("cover_why","")}')
    a['items'] = new; log.append('')
log += ['## Podsumowanie (dział: keep / move / del / add -> nowa liczba)']
for s, t in tot.items(): log.append(f'- {s}: {t["keep"]} / {t["move"]} / {t["del"]} / {t["add"]} -> {t["keep"]+t["move"]+t["add"]}')
json.dump(A, open(os.path.join(D, 'ann.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(N, 'review.md'), 'w', encoding='utf-8').write('\n'.join(log) + '\n'); print('\n'.join(log[-12:]))
