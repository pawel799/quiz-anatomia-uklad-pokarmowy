# H. Gruczoły dokrewne i hormony – BodyParts3D 4.0 / Z-Anatomy; jajniki i gruczoły sutkowe – modele uproszczone.
from lib5 import *
V = lambda n: za(n, 'visc')
skin = bp('FJ2810'); skin = slice_keep(skin, [0, 0, 640], [0, 0, 1])
def female(m):
    m = m.copy(); v = m.vertices; z = v[:, 2]
    sh = np.exp(-((z - 1390) / 90) ** 2); hp = np.exp(-((z - 900) / 110) ** 2); ws = np.exp(-((z - 1080) / 60) ** 2)
    v[:, 0] *= (1 - 0.10 * sh) * (1 + 0.10 * hp) * (1 - 0.05 * ws)
    return slice_keep(m, [0, 0, 880], [0, 0, 1])
# gruczoły sutkowe: półelipsoidy wychodzące z przedniej ściany klatki (model uproszczony)
def breast(x):
    e = ell([x, -175, 1235], [62, 34, 58]); e = slice_keep(e, [0, -185, 0], [0, -1, 0])
    nip = ell([x, -213, 1232], [7, 5, 7])
    return cat([e, nip])
ov = {s: ell([sx * 60, -55, 866], [16, 9, 11]) for s, sx in (('R', -1), ('L', 1))}
allm = skin; C = (allm.bounds[0] + allm.bounds[1]) / 2
T = lambda m: bp2t(m, C)
H = {
 'szyszynka': 'Hormon: melatonina – reguluje rytm dobowy (sen i czuwanie).',
 'przysadka': 'Hormony: GH (hormon wzrostu), TSH, ACTH, FSH, LH, prolaktyna; z tylnego płata uwalniane są oksytocyna i wazopresyna (wytwarzane w podwzgórzu).',
 'tarczyca': 'Hormony: tyroksyna (T4), trójjodotyronina (T3), kalcytonina.',
 'przytarczyce': 'Hormon: parathormon (PTH) – podnosi stężenie wapnia we krwi.',
 'grasica': 'Hormon: tymozyna – wpływa na dojrzewanie limfocytów T; grasica zanika po okresie dojrzewania.',
 'nadnercza': 'Hormony: adrenalina i noradrenalina (rdzeń), kortyzol i aldosteron (kora).',
 'trzustka': 'Hormony (wyspy trzustkowe): insulina, glukagon.',
 'jadra': 'Hormon: testosteron.',
 'jajniki': 'Hormony: estrogeny, progesteron.',
 'sutki': 'Gruczoł sutkowy nie jest gruczołem dokrewnym – to narząd docelowy hormonów (prolaktyna pobudza wytwarzanie mleka, oksytocyna jego wypływ).',
}
S = Sec('hormony', src='BodyParts3D 4.0 (CC BY-SA 2.1 JP) / Z-Anatomy (CC BY-SA 4.0)', cap=5000)
LR = {'R': 'prawy', 'L': 'lewy'}
S.add('szyszynka', 'Szyszynka', T(bp('FJ1795')), '#b07cc6', ['gruczoł szyszynkowy', 'epifiza'], region='glowa', group='Głowa i szyja', info=H['szyszynka'])
S.add('przysadka', 'Przysadka', T(bp('FJ1796')), '#7f63c9', ['przysadka mózgowa', 'hipofiza'], region='glowa', group='Głowa i szyja', info=H['przysadka'])
S.add('tarczyca', 'Tarczyca', T(V('Thyroid gland')), '#c9544a', ['gruczoł tarczowy'], region='szyja', group='Głowa i szyja', info=H['tarczyca'])
S.add('przytarczyce', 'Przytarczyce', {'R': T(cat([V('Superior parathyroid gland.r'), V('Inferior parathyroid gland.r')])), 'L': T(cat([V('Superior parathyroid gland.l'), V('Inferior parathyroid gland.l')]))},
      '#e8b04a', ['gruczoły przytarczyczne', 'przytarczyca'], region='szyja', group='Głowa i szyja', info=H['przytarczyce'], side_names={'R': 'prawe', 'L': 'lewe'})
S.add('grasica', 'Grasica', T(bp('FJ3150', 'FJ3151')), '#d9a58f', [], region='tulow', group='Klatka piersiowa', info=H['grasica'])
S.add('sutki', 'Gruczoły sutkowe (sutki)', {s: T(breast(sx * 95)) for s, sx in (('R', -1), ('L', 1))}, '#efb3a6', ['sutki', 'sutek', 'gruczoł sutkowy', 'pierś', 'piersi'],
      region='tulow', group='Klatka piersiowa', approx=True, view='f', info=H['sutki'] + ' Model uproszczony.', side_names={'R': 'prawy', 'L': 'lewy'})
S.add('nadnercza', 'Nadnercza', {'R': T(bp('FJ3130')), 'L': T(bp('FJ3129'))}, '#e0a63a', ['nadnercze', 'gruczoły nadnerczowe'], region='brzuch', group='Jama brzuszna', info=H['nadnercza'], side_names={'R': 'prawe', 'L': 'lewe'})
S.add('trzustka', 'Trzustka', T(bp('FJ1895')), '#e7c07a', ['wyspy trzustkowe', 'wyspy Langerhansa'], region='brzuch', group='Jama brzuszna', info=H['trzustka'])
S.add('jajniki', 'Jajniki', {k: T(v) for k, v in ov.items()}, '#e48fb0', ['jajnik'], region='miednica', group='Gonady', approx=True, view='f', info=H['jajniki'] + ' Model uproszczony.', side_names=LR)
S.add('jadra', 'Jądra', {'R': T(bp('FJ3142')), 'L': T(bp('FJ3138'))}, '#6fa0d8', ['jądro'], region='miednica', group='Gonady', view='m', info=H['jadra'], side_names=LR)
S.context(T(skin), '#c9b6a8', glass=True, cap=14000, view='m')
S.context(T(female(skin)), '#d7b5ad', glass=True, cap=14000, view='f')
S.context(T(cat([bp('FJ1932')])), '#c0392b', cap=1500)
S.export()
