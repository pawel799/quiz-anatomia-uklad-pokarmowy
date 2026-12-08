# A. Układ moczowy – topografia (BodyParts3D 4.0)
from lib5 import *
RA = {'R': ['FJ2038', 'FJ3576', 'FJ2042', 'FJ2043', 'FJ2045', 'FJ3558', 'FJ3559', 'FJ3560', 'FJ3561', 'FJ3562', 'FJ3563', 'FJ3573', 'FJ3574', 'FJ3575'],
      'L': ['FJ2046', 'FJ3476', 'FJ2049', 'FJ2052', 'FJ2053', 'FJ2054', 'FJ3458', 'FJ3459', 'FJ3460', 'FJ3461', 'FJ3462', 'FJ3463', 'FJ3473', 'FJ3474', 'FJ3475']}
RV = {'R': ['FJ3577', 'FJ3578'], 'L': ['FJ3477', 'FJ3478']}
kid = {'R': bp('FJ3147'), 'L': bp('FJ3145')}
allk = cat(list(kid.values()))
C = np.r_[(allk.bounds[0] + allk.bounds[1]) / 2][:3]; C[2] = 1000   # środek ~ okolica L3
T = lambda m: bp2t(m, C)
def clipz(m, z0, z1):
    m = slice_keep(m, [0, 0, z0], [0, 0, 1]); return slice_keep(m, [0, 0, z1], [0, 0, -1])
S = Sec('moczowy', src='BodyParts3D 4.0 (DBCLS, CC BY 4.0)', cap=7000)
LR = {'R': 'prawa strona', 'L': 'lewa strona'}
S.add('nerka_prawa', 'Nerka prawa', T(kid['R']), '#9c3b2e', ['prawa nerka'], region='nerki', group='Nerki i nadnercza')
S.add('nerka_lewa', 'Nerka lewa', T(kid['L']), '#9c3b2e', ['lewa nerka'], region='nerki', group='Nerki i nadnercza')
S.add('nadnercze_prawe', 'Nadnercze prawe', T(bp('FJ3130')), '#e0a63a', ['prawe nadnercze', 'gruczoł nadnerczowy prawy'], region='nerki', group='Nerki i nadnercza')
S.add('nadnercze_lewe', 'Nadnercze lewe', T(bp('FJ3129')), '#e0a63a', ['lewe nadnercze', 'gruczoł nadnerczowy lewy'], region='nerki', group='Nerki i nadnercza')
S.add('moczowod', 'Moczowód', {'R': T(bp('FJ3146')), 'L': T(bp('FJ3144'))}, '#efd77c', ['moczowody', 'moczowód prawy', 'moczowód lewy'], region='drogi', group='Drogi moczowe', side_names=LR)
S.add('pecherz', 'Pęcherz moczowy', T(bp('FJ3149')), '#d98a6a', ['pęcherz'], region='drogi', group='Drogi moczowe')
S.add('cewka', 'Cewka moczowa', T(bp('FJ3148')), '#e9b77f', ['cewka'], region='drogi', group='Drogi moczowe', info='Model męski (BodyParts3D).')
ivc = clipz(bp('FJ3441'), 930, 1200)
S.add('aorta', 'Aorta – część brzuszna', T(clipz(bp('FJ1932'), 900, 1230)), '#c0392b', ['aorta', 'aorta brzuszna', 'część brzuszna aorty', 'aorta zstępująca', 'aorta zstępująca część brzuszna'], region='naczynia', group='Naczynia')
S.add('zyla_glowna_dolna', 'Żyła główna dolna', T(ivc), '#2f5fa8', ['żyła czcza dolna'], region='naczynia', group='Naczynia')
S.add('t_nerkowa', 'Tętnica nerkowa', {k: T(bp(*v)) for k, v in RA.items()}, '#e0473c', ['tętnice nerkowe', 'tętnica nerkowa prawa', 'tętnica nerkowa lewa'], region='naczynia', group='Naczynia', side_names=LR)
S.add('z_nerkowa', 'Żyła nerkowa', {k: T(bp(*v)) for k, v in RV.items()}, '#3d6fd1', ['żyły nerkowe', 'żyła nerkowa prawa', 'żyła nerkowa lewa'], region='naczynia', group='Naczynia', side_names=LR)
S.add('pien_trzewny', 'Pień trzewny', T(bp('FJ3421')), '#ef6b5a', ['tętnica trzewna'], region='naczynia', group='Naczynia')
S.add('t_krezkowa_gorna', 'Tętnica krezkowa górna', T(bp('FJ1928', 'FJ3644')), '#d9534f', ['krezkowa górna'], region='naczynia', group='Naczynia')
S.add('t_krezkowa_dolna', 'Tętnica krezkowa dolna', T(bp('FJ3442')), '#d9534f', ['krezkowa dolna'], region='naczynia', group='Naczynia')
# tło: kręgosłup L1–L5, Th11–Th12, żebra XI–XII, kości miedniczne, kość krzyżowa, naczynia biodrowe
bone = cat([bp(f) for f in ['FJ3155', 'FJ3156', 'FJ3157', 'FJ3159', 'FJ3162', 'FJ3165', 'FJ3168', 'FJ3393', 'FJ3288', 'FJ3152', 'FJ3226', 'FJ3227', 'FJ3331', 'FJ3332']])
S.context(T(bone), '#e6dcc4', cap=24000)
S.context(T(bp('FJ3464', 'FJ3466', 'FJ3565', 'FJ3567')), '#b8574e', cap=4000)
S.context(T(bp('FJ3465', 'FJ3484', 'FJ3566', 'FJ3568')), '#56719e', cap=4000)
S.export()
