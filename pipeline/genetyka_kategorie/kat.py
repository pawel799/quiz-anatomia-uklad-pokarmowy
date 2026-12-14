# Przypisanie 200 haseł genetyki do kategorii i 4 dni nauki (źródło PDF jest alfabetyczne, bez działów).
import json, collections
C = [
 ('k1', 'Podstawowe pojęcia genetyki'),
 ('k2', 'DNA i RNA – budowa kwasów nukleinowych'),
 ('k3', 'Chromatyna, chromosomy i podziały komórkowe'),
 ('k4', 'Replikacja DNA i enzymy kwasów nukleinowych'),
 ('k5', 'Transkrypcja, translacja i regulacja genów'),
 ('k6', 'Mutacje'),
 ('k7', 'Dziedziczenie mendlowskie i cechy'),
 ('k8', 'Dziedziczenie pozajądrowe, sprzężone z płcią i epigenetyka'),
 ('k9', 'Zmienność i cechy ilościowe'),
 ('k10', 'Genetyka populacyjna i ewolucja'),
]
T = {
 'k1': 'Dziedziczenie|Gen|Genetyka|Genetyka klasyczna|Genom|Genom jądrowy|Genomika|Sekwencjonowanie genomu|Pseudogen|Rodzina genów|Materiał genetyczny',
 'k2': 'Adenina (A)|Antyrównoległość nici DNA|Cytozyna (C)|Deoksyryboza|Genom chloroplastowy|Genom mitochondrialny (mtDNA)|Grupa fosforanowa|Guanina (G)|Komplementarność par zasad|Kwas deoksyrybonukleinowy (DNA)|Kwas nukleinowy|Kwas rybonukleinowy (RNA)|Nukleotyd|Nukleozyd|Pirymidyny|Polinukleotyd|Puryny|rRNA (rybosomowy RNA)|Ryboza|Struktura drugorzędowa DNA|Struktura pierwszorzędowa DNA|Tymina (T)|Uracyl (U)|Polarność nici DNA|mRNA (matrycowy/informacyjny RNA)|tRNA (transportujący RNA)',
 'k3': 'Autosomy|Białka histonowe|Białka niehistonowe|Centromer|Chromatosom|Chromatyda siostrzana|Chromatyna|Chromosom|Chromosom akrocentryczny|Chromosom metacentryczny|Chromosom submetacentryczny|Chromosom telocentryczny|Chromosomy homologiczne|Crossing-over|Cytokineza|Diploid (2n)|Euchromatyna|Gameta|Haploid (n)|Heterochromatyna|Heterochromatyna centromerowa|Heterochromatyna fakultatywna|Heterochromatyna interkalarna|Heterochromatyna konstytutywna|Heterochromatyna telomerowa|Heterosomy (allosomy)|Histony|Kariokineza|Kariotyp|Kinetochor|Komórka somatyczna|Oktamer histonowy|Organizator jąderka (NOR)|Przewężenie pierwotne|Przewężenie wtórne|Ramiona chromosomu|Satelita chromosomowy (trabant)|Sekwencje tandemowe|Solenoid|Telomer|Telomeraza|Nukleosom|Cytogenetyka|Kariogram',
 'k4': 'Fragmenty Okazaki|Helikaza|Matryca DNA|Nić opóźniona|Nić wiodąca|Nukleaza|Odwrotna transkrypcja|Odwrotna transkryptaza|Polimeraza|Replikacja DNA|Replikon|Widełki replikacyjne',
 'k5': 'Aminoacylo-tRNA|Antykodon|Ekson (egzon)|Ekspresja genów|Enhancer (wzmacniacz)|Intron|Kod genetyczny|Kodon (triplet)|Obróbka potranskrypcyjna|Ogon poli-A|Operon|Poliadenylacja|Polipeptyd|Pre-mRNA|Promotor|Redagowanie RNA|Silencer (wyciszacz)|Splicing|Terminator|Transkrypcja|Transkrypt RNA|Translacja',
 'k6': 'Aberracja chromosomowa|Delecja|Duplikacja|Insercja|Inwersja|Karcynogen|Klastogen|Mutacja|Mutacja chromosomowa liczbowa|Mutacja chromosomowa strukturalna|Mutacja generatywna|Mutacja genowa|Mutacja indukowana|Mutacja punktowa|Mutacja somatyczna|Mutacja spontaniczna|Mutagen|Mutageneza|Mutant|Promotor nowotworu|Retrotranspozon|Substytucja|Teratogen|Translokacja|Transpozon|Transpozycja|Transwersja|Tranzycja',
 'k7': 'Allel|Allel dominujący|Allel recesywny|Chromosomowa teoria dziedziczności|Epistaza|Fenotyp Bombay|Fenotyp pośredni|Gen niesprzężony|Gen sprzężony|Genotyp|Heterozygota|Homozygota|Homozygota dominująca|Homozygota recesywna|Kodominacja|Krzyżówka testowa|Krzyżówka wsteczna|Locus|Niepełna dominacja (dominacja niezupełna)|Plejotropizm|Prawa Mendla|Szachownica Punnetta|Mapowanie genetyczne',
 'k8': 'Dziedziczenie matczyne|Dziedziczenie sprzężone z płcią|Epigenetyka|Imprinting genomowy|Inaktywacja chromosomu X|Metylacja DNA',
 'k9': 'Cecha kumulatywna|Cechy ilościowe|Cechy jakościowe|Fenotyp|Plastyczność fenotypowa|Zmienność|Zmienność ciągła|Zmienność fluktuacyjna|Zmienność genetyczna|Zmienność mutacyjna|Zmienność nieciągła|Zmienność osobnicza|Zmienność rekombinacyjna|Zmienność środowiskowa (fluktuacyjna)',
 'k10': 'Dobór naturalny (selekcja naturalna)|Dobór sztuczny (selekcja sztuczna)|Dryft genetyczny|Efekt wąskiego gardła|Efekt założyciela|Ewolucja|Gatunek|Genetyka populacyjna|Polimorfizm|Populacja|Populacja mendlowska|Populacja panmiktyczna|Prawo Hardy’ego-Weinberga|Pula genowa',
}
DAY = {1:['k1','k2','k4'], 2:['k3'], 3:['k5','k6'], 4:['k7','k8','k9','k10']}
src = '/workspace/anatomia-quiz/app/data/genetyka.json'
G = json.load(open(src, encoding='utf-8'))
kof = {}
for k, s in T.items():
    for t in s.split('|'):
        assert t not in kof, ('dup', t); kof[t] = k
terms = [e['termin'] for e in G['hasla']]
assert set(kof) == set(terms), (set(terms)-set(kof), set(kof)-set(terms))
names = dict(C); dof = {k:d for d,ks in DAY.items() for k in ks}
for e in G['hasla']:
    k = kof[e['termin']]; e['kat'] = k; e['kategoria'] = names[k]; e['dzien'] = dof[k]
G['kategorie'] = [{'id':k,'nazwa':n,'dzien':dof[k]} for k,n in C]
G['dni'] = [{'dzien':d,'kategorie':ks} for d,ks in DAY.items()]
json.dump(G, open(src,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
cnt = collections.Counter(e['kategoria'] for e in G['hasla'])
for k,n in C: print(k, n, cnt[n])
print(sorted(collections.Counter(e['dzien'] for e in G['hasla']).items()))
