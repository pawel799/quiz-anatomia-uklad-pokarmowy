# Eksport zakładek: pokarmowy (całość), watroba, trzustka, jama  →  t_<nazwa>.glb + ../app/data/<nazwa>.json
import pickle, json, numpy as np, trimesh, fast_simplification
S = pickle.load(open('S4.pkl', 'rb'))
def dec(m, n):
    if len(m.faces) <= n: return m
    v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=1-n/len(m.faces))
    return trimesh.Trimesh(v, f)
def parts(k):
    v = S[k]; return {'C': v['mesh']} if v.get('parts') is None else v['parts']
def export(name, entries, cap_default, caps={}, context=()):
    allv = np.vstack([m.vertices for e in entries for ms in e['meshes'].values() for m in ms])
    center = (allv.max(0) + allv.min(0))/2
    def tf(m):
        vv = (m.vertices - center)/1000.0; return trimesh.Trimesh(np.c_[vv[:, 0], vv[:, 2], -vv[:, 1]], m.faces, process=False)
    sc = trimesh.Scene(); meta = []; tot = 0
    for e in entries:
        sides = []
        for s, ms in e['meshes'].items():
            m = trimesh.util.concatenate(ms) if len(ms) > 1 else ms[0].copy()
            cap = caps.get(e['id'], cap_default)
            if not e.get('nodec'): m = dec(m, cap)
            m.remove_unreferenced_vertices(); m = tf(m); tot += len(m.faces)
            nn = e['id'] if s == 'C' else f"{e['id']}__{s}"; sc.add_geometry(m, node_name=nn, geom_name=nn); sides.append(s)
        d = {k: e[k] for k in ('id', 'name', 'syn', 'parents', 'region', 'group', 'color', 'approx', 'hidden', 'muscle', 'src', 'alt')}
        d['sides'] = sides
        for k in ('view', 'opt', 'sideNames', 'info'):
            if e.get(k): d[k] = e[k]
        meta.append(d)
    sc.export(f't_{name}.glb')
    if context:
        sc2 = trimesh.Scene()
        for i, (k, glass) in enumerate(context):
            m = trimesh.util.concatenate(list(parts(k).values())); m = tf(dec(m, 8000))
            nm = f'ctx{i}' + ('_glass' if glass else ''); sc2.add_geometry(m, node_name=nm, geom_name=nm); tot += len(m.faces)
        sc2.export(f't_{name}_ctx.glb')
    json.dump(meta, open(f'../app/data/{name}.json', 'w'), ensure_ascii=False, indent=1)
    print(name, 'struktur', len(meta), 'ścian', tot)
def E(k, **kw):
    """pozycja z S4 (k = id albo lista id do połączenia; albo dict strona→lista id)"""
    if isinstance(k, dict): src = k; base = list(k.values())[0][0]
    else:
        ids = [k] if isinstance(k, str) else k; base = ids[0]; src = None
    v = S[base]
    if src is None:
        meshes = {}
        for i in ids:
            for s, m in parts(i).items(): meshes.setdefault(s, []).append(m)
    else:
        meshes = {s: [m for i in lst for m in parts(i).values()] for s, lst in src.items()}
    e = dict(id=kw.pop('id', base), name=v['name'], syn=list(v['syn']), parents=list(v.get('parents', [])), region=v['region'], group=v['group'],
             color=v['color'], approx=v['approx'], hidden=False, muscle=v['muscle'], src=v['src'], alt=None, nodec=v.get('nodec'), meshes=meshes)
    e.update(kw); return e

# ---------------- 1. układ pokarmowy (całość) ----------------
ent = []
for k, v in S.items():
    e = E(k); e['hidden'] = v['hidden']; e['alt'] = v.get('alt'); ent.append(e)
caps = {k: (24000 if k.startswith('watroba_prawy') else 12000 if (k.startswith('siec_') or k.startswith('krezka_jel') or k.startswith('okreznica') or k.startswith('jelito')) else 6000 if S[k]['muscle'] else 10000) for k in S}
export('pokarmowy', ent, 10000, caps)

# ---------------- 2. wątroba ----------------
LOBE = dict(view='lobe'); SEG = dict(view='seg')
W = [E('watroba_prawy', region='platy', **LOBE), E('watroba_lewy', region='platy', **LOBE), E('watroba_czworoboczny', region='platy', **LOBE), E('watroba_ogoniasty', region='platy', **LOBE)]
for s in ['I', 'II', 'III', 'IVa', 'IVb', 'V', 'VI', 'VII', 'VIII']:
    W.append(E('segment_'+s, region='platy', **SEG))
W += [E(k, region='wiezadla') for k in ['wiezadlo_sierpowate', 'wiezadlo_oble', 'wiezadlo_wiencowe', 'wiezadlo_trojkatne_r', 'wiezadlo_trojkatne_l']]
W += [E(k, region='naczynia') for k in ['zyla_wrotna', 'zyla_glowna_dolna', 'zyly_watrobowe', 't_watrobowa_wspolna', 't_watrobowa_wlasciwa']]
W += [E(k, region='drogi') for k in ['przew_watrobowy_prawy', 'przew_watrobowy_lewy', 'przew_watrobowy_wspolny']]
W.append(E(['pecherzyk_szyjka', 'pecherzyk_trzon', 'pecherzyk_dno'], id='pecherzyk', name='Pęcherzyk żółciowy', syn=['pęcherzyk', 'woreczek żółciowy'], parents=[], region='drogi', group='Drogi żółciowe', approx=False, nodec=False))
W += [E(k, region='drogi') for k in ['przew_pecherzykowy', 'przew_zolciowy_wspolny']]
for e in W:
    e['parents'] = [p for p in e['parents'] if p in ('Wątroba', 'Segment IV wątroby', 'Więzadło trójkątne wątroby', 'Tętnica wątrobowa')]
    if e['id'].startswith('segment_') or e['id'].startswith('watroba_'):
        if 'Wątroba' not in e['parents']: e['parents'].append('Wątroba')
export('watroba', W, 16000, {'zyla_wrotna': 16000})

# ---------------- 3. trzustka ----------------
T = [E(k, region='trzustka') for k in ['trzustka_glowa', 'trzustka_hak', 'trzustka_szyjka', 'trzustka_trzon', 'trzustka_ogon']]
T[1]['name'] = 'Wyrostek haczykowaty trzustki'
T += [E(k, region='przewody') for k in ['przew_trzustkowy', 'przew_trzustkowy_dod', 'przew_zolciowy_wspolny', 'banka_watrobowo_trzustkowa', 'brodawka_wieksza', 'brodawka_mniejsza']]
T += [E(k, region='dwunastnica') for k in ['opuszka_dwunastnicy', 'dwunastnica_gorna', 'dwunastnica_zstepujaca', 'dwunastnica_pozioma', 'dwunastnica_wstepujaca', 'zgiecie_dwunastniczo_czcze']]
T.append(E('sledziona', region='dwunastnica'))
T[5]['syn'] = ['przewód trzustkowy główny', 'przewód Wirsunga', 'przewód trzustkowy (Wirsunga)']; T[5]['name'] = 'Przewód trzustkowy'
for e in T: e['parents'] = [p for p in e['parents'] if p in ('Trzustka', 'Dwunastnica')]
export('trzustka', T, 20000, {}, context=[('pecherzyk_trzon', True)] if False else ())

# ---------------- 4. jama ustna i język ----------------
J = [E('warga_gorna', region='jama'), E('warga_dolna', region='jama'), E('podniebienie_twarde', region='jama'), E('podniebienie_miekkie', region='jama'),
     E('jezyczek', name='Języczek podniebienny', syn=['języczek'], region='jama'),
     E('luk_podniebienno_jezykowy', region='jama'), E('luk_podniebienno_gardlowy', region='jama'),
     E({'L': ['migdalek_l'], 'R': ['migdalek_p']}, id='migdalek_podniebienny', name='Migdałek podniebienny', syn=['migdał podniebienny', 'migdałki podniebienne'], parents=['Migdałek'], region='jama', group='Jama ustna'),
     E('m_zuchwowo_gnykowy', id='dno_jamy_ustnej', name='Dno jamy ustnej', syn=['przepona jamy ustnej', 'mięsień żuchwowo-gnykowy', 'żuchwowo-gnykowy'], region='jama', group='Jama ustna', muscle=False),
     E('wedzidelko_jezyka', region='jama'), E('mieso_podjezykowe', region='slinianki'),
     E('fald_podjezykowy', region='slinianki'),
     E({'L': ['sl_przyuszna_l', 'sl_przyuszna_dod_l'], 'R': ['sl_przyuszna_p', 'sl_przyuszna_dod_p']}, id='sl_przyuszna', name='Ślinianka przyuszna', syn=['gruczoł przyuszny'], parents=[], region='slinianki', group='Ślinianki'),
     E({'L': ['przew_przyuszniczy_l'], 'R': ['przew_przyuszniczy_p']}, id='przew_przyuszny', name='Przewód przyuszny', syn=['przewód przyuszniczy', 'przewód ślinianki przyusznej', 'przewód Stenona'], parents=[], region='slinianki', group='Ślinianki'),
     E({'L': ['sl_podzuchwowa_l'], 'R': ['sl_podzuchwowa_p']}, id='sl_podzuchwowa', name='Ślinianka podżuchwowa', syn=['gruczoł podżuchwowy'], parents=[], region='slinianki', group='Ślinianki'),
     E({'L': ['przew_podzuchwowy_l'], 'R': ['przew_podzuchwowy_p']}, id='przew_podzuchwowy', name='Przewód podżuchwowy', syn=['przewód ślinianki podżuchwowej', 'przewód Whartona'], parents=[], region='slinianki', group='Ślinianki'),
     E({'L': ['sl_podjezykowa_l'], 'R': ['sl_podjezykowa_p']}, id='gruczol_podjezykowy', name='Gruczoł podjęzykowy', syn=['ślinianka podjęzykowa'], parents=[], region='slinianki', group='Ślinianki'),
     E('jezyk_wierzcholek', name='Koniuszek języka', syn=['wierzchołek języka', 'szczyt języka'], region='jezyk'),
     E('jezyk_trzon', region='jezyk'), E('jezyk_korzen', region='jezyk'), E('brodawki_okolone', region='jezyk'), E('migdalek_jezykowy', region='jezyk')]
for k in ['m_brodkowo_jezykowy', 'm_gnykowo_jezykowy', 'm_rylcowo_jezykowy', 'm_podniebienno_jezykowy', 'm_brodkowo_gnykowy']:
    J.append(E(k, region='jezyk', opt='musc'))
for e in J:
    e['parents'] = [p for p in e['parents'] if p in ('Język', 'Podniebienie', 'Migdałek')]
    if e['id'].startswith('jezyk_') or e['id'] in ('brodawki_okolone',): e['parents'] = ['Język']
export('jama', J, 12000, {}, context=[('dziaslo_gorne', True), ('dziaslo_dolne', True)])
