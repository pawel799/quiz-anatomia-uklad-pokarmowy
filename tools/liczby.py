# Generuje app/liczby.js: liczba struktur w każdym dziale (kafelki strony głównej).
import json, os, re
APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app')
src = open(os.path.join(APP, 'app.js'), encoding='utf-8').read()
tabs = re.findall(r"\['(\w+)', '[^']+', \[([^\]]*)\], '\w+', '[^']*'\]", src)
out = {}
for tid, systems in tabs:
    ss = re.findall(r"'(\w+)'", systems)
    if not ss:
        if tid == 'genetyka': out[tid] = json.load(open(os.path.join(APP, 'data', 'genetyka.json'), encoding='utf-8'))['liczba']
        if tid == 'zdjecia':
            z = json.load(open(os.path.join(APP, 'data', 'zdjecia.json'), encoding='utf-8'))
            out[tid] = sum(len(p['items']) for p in z['photos']); out['zdjecia_n'] = len(z['photos'])
        continue
    names = set(); n = 0
    for s in ss:
        f = os.path.join(APP, 'data', s + '.json')
        if os.path.exists(f): n += len(json.load(open(f, encoding='utf-8')))
    out[tid] = n
open(os.path.join(APP, 'liczby.js'), 'w', encoding='utf-8').write('// wygenerowane przez tools/liczby.py\nexport const COUNTS = ' + json.dumps(out) + ';\n')
print(out)
