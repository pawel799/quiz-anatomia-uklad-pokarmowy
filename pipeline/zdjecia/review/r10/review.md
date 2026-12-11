# Runda 10 – weryfikacja znaczników według opisanych rycin (11.12.2026)

Metoda: dla każdego zdjęcia modelu wybrano opisaną rycinę/kartę z `zdjecia_r4` (tabela niżej). Każdy znacznik sprawdzono na zestawieniu obok siebie (`notes_r10/sbs/<id>.jpg`: model z krzyżykiem | kontekst | wzór z zaznaczonym opisem). Jeśli dopasowanie nie było pewne, znacznik USUNIĘTO. Na kartach/rycinach znacznik musi leżeć na końcu kreski odnośnika (albo na wydrukowanym numerze).

## Najważniejsze poprawki

- **Model 3B – ciąża, przekrój pośrodkowy (`zenski_model_przekroj`)**: „Pęcherz moczowy” leżał na NIEBIESKIEJ powierzchni – to przecięte **spojenie łonowe** (chrząstka/kość). Przeniesiony na czerwony, pofałdowany pęcherz nad/za spojeniem, pod macicą z płodem (650,770 → 790,625) – zgodnie z Netter 342 (kolejność od przodu: spojenie → pęcherz → macica/pochwa → odbytnica → kość krzyżowa). Dodano znacznik „Spojenie łonowe” na niebieskim (620,795). Usunięto „Odbytnica” (na zdjęciu nie widać światła odbytnicy – niepewne).
- **Dodano Netter tab. 342 (`zenski_netter342`)** – narządy miednicy u kobiety, przekrój pośrodkowy; 9 znaczników na końcach kresek odnośników, kadr bez kolumn z opisami (bez zamalowań).
- **`pecherz_model_3b` był błędnie rozpoznany** – to nie pęcherz z moczowodami, tylko powiększony model **ciałka nerkowego** (tętniczki z prążkami mięśniówki, kłębek naczyń, torebka, kanalik na biegunie moczowym). Przeniesiony do działu nefron jako `nefron_model_cialko`, znaczniki odbudowane.
- Serce: usunięto niepewne znaczniki komór/przedsionka prawego i „żyły płucne” (kikut ma kolor pnia płucnego); w przekroju komory przesunięte z płatka zastawki/strun ścięgnistych na światło komór.
- K13/nefron: poprawione kanaliki proste w strefie E i kanalik bliższy w korze; usunięte 2 niejednoznaczne kanaliki kręte na tablicy nefronu.
- Karty: płuca (płat górny prawy/lewy, płuco prawe), szkic pęcherza (gruczoł krokowy) i karta pęcherzyków (oskrzelik końcowy, oskrzeliki oddechowe) – znaczniki przesunięte na końce kresek.
- Uwaga: na karcie `mocz_karta` odręczny podpis „nadnercze lewe” wskazuje anatomicznie prawe nadnercze – w quizie zostawiono nazwy anatomicznie poprawne.

## Liczby

| Dział | zdjęcia | znaczniki przed r10 | po r10 |
|---|---|---|---|
| moczowy | 3 | 21 | 21 |
| nerka | 2 | 13 | 13 |
| nefron | 5 | 45 | 43 |
| pecherz | 2 | 12 | 12 |
| zenski | 5 | 25 | 33 |
| meski | 6 | 27 | 26 |
| oddechowy | 6 | 52 | 52 |
| pecherzyki | 2 | 16 | 16 |
| serce | 3 | 14 | 11 |
| **razem** | 34 | 225 | 227 |

## Zdjęcie po zdjęciu

### `retro_model` – model
Wzór: `mocz_karta`, `mocz_ryc51`, `nerka_ryc52`
- 1. KEEP Nerka prawa
- 2. KEEP Nerka lewa
- 3. KEEP Nadnercze prawe
- 4. KEEP Nadnercze lewe
- 5. KEEP Aorta – część brzuszna
- 6. KEEP Żyła główna dolna
- 7. KEEP Żyła nerkowa
- 8. KEEP Moczowód
- 9. KEEP Moczowód

### `mocz_karta` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Nadnercze prawe
- 2. KEEP Nerka prawa
- 3. KEEP Żyła główna dolna
- 4. KEEP Aorta – część brzuszna
- 5. KEEP Nadnercze lewe
- 6. KEEP Nerka lewa

### `mocz_ryc51` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Nerka prawa
- 2. KEEP Nerka lewa
- 3. KEEP Nadnercze prawe
- 4. KEEP Nadnercze lewe
- 5. KEEP Aorta – część brzuszna
- 6. KEEP Żyła główna dolna

### `nerka_model_przekroj` – model
Wzór: `nerka_ryc52`; legenda K13 (3B)
- 1. KEEP Kora nerki
- 2. KEEP Promienie rdzeniowe
- 3. KEEP Ciałko nerkowe
- 4. KEEP Ciałko nerkowe
- 5. KEEP Kora nerki
- 6. KEEP Rdzeń nerki (piramidy nerkowe)
- 7. KEEP Rdzeń nerki (piramidy nerkowe)

### `nerka_ryc52` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Kora nerki
- 2. KEEP Rdzeń nerki (piramidy nerkowe)
- 3. KEEP Miedniczka nerkowa
- 4. KEEP Tętnica nerkowa
- 5. KEEP Żyła nerkowa
- 6. KEEP Moczowód

### `nefron_model_blok` – model
Wzór: `nerka_ryc52`; legenda K13 (3B)
- 1. KEEP Kora nerki
- 2. KEEP Rdzeń nerki (piramidy nerkowe)
- 3. KEEP Rdzeń nerki (piramidy nerkowe)
- 4. KEEP Zatoka nerkowa
- 5. KEEP Tętnica nerkowa
- 6. KEEP Moczowód
- 7. KEEP Ciałko nerkowe
- 8. KEEP Kanalik kręty bliższy
- 9. KEEP Tętnica łukowata
- 10. KEEP Żyła łukowata
- 11. KEEP Kłębuszek nerkowy
- 12. KEEP Torebka Bowmana
- 13. KEEP Kanalik bliższy

### `nefron_model_tablica` – model
Wzór: `nerka_ryc52`; legenda K13 (3B)
- 1. KEEP Kora nerki
- 2. KEEP Ciałko nerkowe
- 3. KEEP Rdzeń nerki (piramidy nerkowe)
- 4. KEEP Tętnica łukowata
- 5. KEEP Żyła łukowata
- 6. KEEP Ciałko nerkowe
- 7. **DEL** Kanalik kręty bliższy – na tylnej ścianie K13 kolory kanalików inne niż z przodu (białe kręte łączą się z kanalikiem zbiorczym) – nie da się pewnie odróżnić bliższego od dalszego
- 8. KEEP Kanaliki zbiorcze
- 9. **DEL** Kanalik kręty dalszy – jw. – identyfikacja kanalika dalszego niepewna

### `nerka_model_kora` – model
Wzór: legenda K13 (3B) / opisy
- 1. KEEP Kłębuszek nerkowy
- 2. KEEP Kanalik kręty bliższy
- 3. KEEP Kanalik prosty dalszy
- 4. KEEP Odcinek cienki kanalika
- 5. **MOVE** Kanalik bliższy (745,800) → (735,800) – punkt był na zewnętrznym brzegu przekroju; teraz na nabłonku
- 6. KEEP Kanalik dalszy
- 7. KEEP Odcinek cienki kanalika
- 8. KEEP Kanalik prosty bliższy

### `k13_strefa_E` – model
Wzór: legenda K13 (3B) / opisy
- 1. KEEP Kłębuszek nerkowy
- 2. KEEP Torebka Bowmana
- 3. KEEP Kanalik kręty bliższy
- 4. KEEP Kanalik kręty dalszy
- 5. **MOVE** Kanalik prosty dalszy (392,700) → (408,700) – punkt był obok żółtej rurki (na tle); teraz na środku rurki
- 6. KEEP Odcinek cienki kanalika
- 7. **MOVE** Kanalik prosty bliższy (470,800) → (478,800) – punkt był na lewej krawędzi bladej rurki; teraz na środku
- 8. KEEP Kanalik bliższy
- 9. KEEP Kanalik dalszy
- 10. KEEP Odcinek cienki kanalika

### `nefron_model_cialko` – model
Wzór: `nefron_model_blok`; legenda K13 (3B)
- 1. **MOVE** Błona śluzowa pęcherza (fałdy) → „Kłębuszek nerkowy” (590,770) → (590,770) – to NIE pęcherz: model ciałka nerkowego – środek to kłębek naczyń włosowatych (kłębuszek)
- 2. **DEL** Moczowód – prążkowana rurka to tętniczka bieguna naczyniowego, nie moczowód; nie da się pewnie rozróżnić doprowadzającej/odprowadzającej
- 3. **DEL** Moczowód – jw. – tętniczka, nie moczowód
- 4. **MOVE** Ujście wewnętrzne cewki moczowej → „Biegun moczowy” (600,935) → (598,945) – przejście torebki w kanalik = biegun moczowy (nie ujście cewki)
- 5. **MOVE** Cewka moczowa → „Kanalik kręty bliższy” (600,1030) → (558,1010) – rurka z sześciennym nabłonkiem odchodząca od bieguna moczowego = kanalik kręty bliższy (nie cewka)
- **ADD** Torebka Bowmana (352,850) – zewnętrzna żółtawa ściana ciałka = blaszka ścienna torebki
- **ADD** Kanalik kręty dalszy (488,448) – pętla z komórkami przy biegunie naczyniowym (między tętniczkami) = kanalik dalszy z plamką gęstą

### `pecherz_model_polowki` – model
Wzór: `pecherz_szkic`, `meski_karta`, `meski_ryc56`; legenda K13 (3B)
- 1. KEEP Błona śluzowa pęcherza (fałdy)
- 2. KEEP Błona mięśniowa pęcherza
- 3. KEEP Gruczoł krokowy
- 4. KEEP Cewka moczowa – część sterczowa
- 5. KEEP Moczowód
- 6. KEEP Błona śluzowa pęcherza (fałdy)
- 7. KEEP Błona mięśniowa pęcherza

### `pecherz_szkic` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Moczowód
- 2. KEEP Trójkąt pęcherza
- 3. KEEP Cewka moczowa – część sterczowa
- 4. **MOVE** Gruczoł krokowy (462,310) → (468,314) – przesunięty na koniec kreski odnośnika (haczyk)
- 5. KEEP Ujście zewnętrzne cewki moczowej

### `zenski_model_reka` – model
Wzór: `zenski_netter342`, `zenski_karta`; legenda K13 (3B)
- 1. KEEP Trzon macicy
- 2. KEEP Błona śluzowa macicy
- 3. **DEL** Pęcherz moczowy – prawy narząd modelu nie daje się pewnie dopasować do Nettera 342 (pęcherz czy odbytnica – brak spojenia i cewki na tym fragmencie)

### `zenski_model_przekroj` – model
Wzór: `zenski_netter342`, `zenski_karta`; legenda K13 (3B)
- 1. KEEP Trzon macicy
- 2. KEEP Płód
- 3. **MOVE** Pęcherz moczowy (650,770) → (790,625) – punkt był na NIEBIESKIM spojeniu łonowym; pęcherz to pofałdowana czerwona struktura nad/za spojeniem, pod macicą (jak Netter 342 i karta pracy)
- 4. KEEP Naczynia biodrowe zewnętrzne
- 5. **DEL** Odbytnica – tylna część modelu bez widocznego światła jelita – nie da się pewnie dopasować do odbytnicy z Nettera 342
- **ADD** Spojenie łonowe (620,795) – niebieska chrząstka = spojenie łonowe (jak szare/niebieskie spojenie w Netterze 342 i na karcie)

### `zenski_model_miednica` – model
Wzór: `zenski_karta`, `zenski_netter342`; legenda K13 (3B)
- 1. KEEP Naczynia biodrowe zewnętrzne
- 2. KEEP Kość łonowa

### `zenski_karta` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Naczynia biodrowe zewnętrzne
- 2. KEEP Dno macicy
- 3. KEEP Trzon macicy
- 4. KEEP Macica
- 5. KEEP Esica
- 6. KEEP Pęcherz moczowy
- 7. KEEP Spojenie łonowe
- 8. KEEP Odbytnica
- 9. KEEP Sklepienie przednie pochwy
- 10. KEEP Pochwa
- 11. KEEP Odbyt (kanał odbytu)
- 12. KEEP Żyła grzbietowa głęboka łechtaczki
- 13. KEEP Wargi sromowe mniejsze
- 14. KEEP Ujście zewnętrzne cewki moczowej
- 15. KEEP Ujście pochwy

### `zenski_netter342` – rycina Netter – nowa
- ADD Spojenie łonowe (79,254)
- ADD Pęcherz moczowy (139,241)
- ADD Trzon macicy (170,165)
- ADD Dno macicy (125,178)
- ADD Jajnik (176,113)
- ADD Szyjka macicy (238,222)
- ADD Pochwa (212,264)
- ADD Odbytnica (292,241)
- ADD Wargi sromowe mniejsze (131,345)

### `meski_model_reka` – model
Wzór: `meski_ryc56`, `meski_karta`; legenda K13 (3B)
- 1. KEEP Prącie
- 2. **DEL** Moszna – brak ryciny z moszną; warstwa u podstawy modelu niepewna

### `meski_model_reka2` – model
Wzór: `meski_ryc56`, `meski_karta`
- 1. KEEP Prącie
- 2. KEEP Jądro

### `meski_model_reka3` – model
Wzór: `meski_ryc56`, `meski_karta`
- 1. KEEP Jądro
- 2. KEEP Prącie

### `meski_model_miednica` – model
Wzór: `meski_karta`, `zenski_karta`; legenda K13 (3B)
- 1. KEEP Naczynia biodrowe zewnętrzne
- 2. KEEP Kość łonowa

### `meski_karta` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Esica
- 2. KEEP Pęcherz moczowy
- 3. KEEP Więzadło wieszadłowe prącia
- 4. KEEP Spojenie łonowe
- 5. KEEP Ciało jamiste prącia
- 6. KEEP Ciało gąbczaste prącia
- 7. KEEP Więzadło łonowe dolne
- 8. KEEP Gruczoł krokowy
- 9. KEEP Odbytnica
- 10. KEEP Odbyt (kanał odbytu)
- 11. KEEP Ciało krocza
- 12. KEEP Jądro

### `meski_ryc56` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Pęcherz moczowy
- 2. KEEP Jądro
- 3. KEEP Najądrze
- 4. KEEP Nasieniowód
- 5. KEEP Gruczoł krokowy
- 6. KEEP Pęcherzyk nasienny
- 7. KEEP Prącie

### `oddech_karta` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Nagłośnia (chrząstka nagłośniowa)
- 2. KEEP Chrząstka tarczowata
- 3. KEEP Chrząstka pierścieniowata
- 4. KEEP Błona zewnętrzna tchawicy
- 5. KEEP Tchawica
- 6. KEEP Oskrzele główne prawe
- 7. KEEP Oskrzele główne lewe
- 8. KEEP Oskrzele płatowe górne
- 9. KEEP Oskrzele płatowe środkowe
- 10. KEEP Oskrzele płatowe dolne
- 11. KEEP Oskrzele płatowe górne
- 12. KEEP Oskrzele płatowe dolne

### `krtan_ryc41` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Nagłośnia (chrząstka nagłośniowa)
- 2. KEEP Chrząstka tarczowata
- 3. KEEP Chrząstka tarczowata
- 4. KEEP Chrząstki nalewkowate
- 5. KEEP Chrząstki nalewkowate
- 6. KEEP Chrząstka pierścieniowata
- 7. KEEP Tchawica

### `krtan_ryc42` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Nagłośnia (chrząstka nagłośniowa)
- 2. KEEP Przedsionek krtani
- 3. KEEP Fałd przedsionkowy
- 4. KEEP Fałd głosowy
- 5. KEEP Jama podgłośniowa
- 6. KEEP Tchawica

### `oddech_ryc43` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Krtań
- 2. KEEP Tchawica
- 3. KEEP Płuco prawe
- 4. KEEP Płuco lewe

### `pluca_karta` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Krtań
- 2. KEEP Tętnica i żyła podobojczykowa prawa
- 3. KEEP Tętnica i żyła podobojczykowa lewa
- 4. **MOVE** Płat górny płuca prawego (458,442) → (461,336) – odnośnik "płat górny (szczytowy)" kończy się wyżej; punkt był ~100 px niżej (poprawione po ponownej kontroli wycinkiem)
- 5. KEEP Żyła główna górna
- 6. **MOVE** Płat górny płuca lewego (671,336) → (660,312) – przesunięty na koniec odnośnika (657,307)
- 7. **MOVE** Płuco prawe (432,636) → (440,622) – przesunięty na koniec odnośnika
- 8. KEEP Płuco lewe

### `segmenty_netter` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Segment szczytowy (S1) płuca prawego
- 2. KEEP Segment tylny (S2) płuca prawego
- 3. KEEP Segment przedni (S3) płuca prawego
- 4. KEEP Segment boczny (S4) płuca prawego
- 5. KEEP Segment przyśrodkowy (S5) płuca prawego
- 6. KEEP Segment górny (S6) płuca prawego
- 7. KEEP Segment podstawny przedni (S8) płuca prawego
- 8. KEEP Segment podstawny boczny (S9) płuca prawego
- 9. KEEP Segment szczytowo-tylny (S1+2) płuca lewego
- 10. KEEP Segment przedni (S3) płuca lewego
- 11. KEEP Segment języczkowy górny (S4) płuca lewego
- 12. KEEP Segment języczkowy dolny (S5) płuca lewego
- 13. KEEP Segment górny (S6) płuca lewego
- 14. KEEP Segment podstawny przednio-przyśrodkowy (S7+8) płuca lewego
- 15. KEEP Segment podstawny boczny (S9) płuca lewego

### `pecherzyki_karta_a` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Żyła płucna
- 2. KEEP Woreczki pęcherzykowe
- 3. **MOVE** Oskrzelik końcowy (563,115) → (597,122) – punkt był na żółto-czerwonych gałązkach pod oskrzelikiem; odnośnik "oskrzelik" kończy się na szaroniebieskim walcu – teraz na nim
- 4. KEEP Tętnica płucna (gałęzie)
- 5. **MOVE** Oskrzeliki oddechowe (606,245) → (614,262) – punkt był na czerwonym naczyniu; teraz na żółtym oskrzeliku
- 6. KEEP Pęcherzyki płucne
- 7. KEEP Sploty naczyń włosowatych
- 8. **MOVE** Makrofagi pęcherzykowe → (546,1222) – dosunięty do końca kreski przy narysowanym makrofagu (był ~15 px na kresce)
- 9. KEEP Pęcherzyki płucne
- 10. KEEP Woreczki pęcherzykowe

### `pecherzyki_karta_b` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Żyła płucna
- 2. KEEP Tętnica płucna (gałęzie)
- 3. KEEP Oskrzeliki oddechowe
- 4. KEEP Woreczki pęcherzykowe
- 5. KEEP Pęcherzyki płucne
- 6. KEEP Woreczki pęcherzykowe

### `serce_model_przekroj` – model
Wzór: `pluca_karta`, `serce_karta`
- 1. KEEP Żyła główna górna
- 2. KEEP Aorta
- 3. KEEP Przedsionek prawy
- 4. **MOVE** Komora prawa (340,1050) → (375,1135) – punkt był na białym płatku zastawki trójdzielnej; teraz w jamie komory prawej (beleczki)
- 5. KEEP Przegroda międzykomorowa
- 6. **MOVE** Komora lewa (640,1080) → (690,1140) – punkt był na białej strunie ścięgnistej; teraz w jamie komory lewej (beleczki)

### `serce_model_przod` – model
Wzór: `pluca_karta`, `serce_karta`
- 1. KEEP Aorta
- 2. KEEP Żyła główna górna
- 3. **DEL** Żyły płucne – szaroliliowy kikut to tętnica płucna (ten sam kolor co t. płucna pod łukiem aorty na przekroju), nie żyły płucne
- 4. KEEP Przedsionek lewy
- 5. **DEL** Przedsionek prawy – brak ryciny z podpisami serca; granica przedsionka prawego na widoku od tyłu niepewna
- 6. KEEP Komora lewa
- 7. **DEL** Komora prawa – brak ryciny; bruzda międzykomorowa tylna niejednoznaczna – nie da się pewnie wskazać komory prawej

### `serce_karta` – karta/rycina (sprawdzony koniec odnośnika)
- 1. KEEP Serce

## Podsumowanie operacji
KEEP 199, MOVE 16, DEL 10, ADD 12 (w tym 9 Netter 342).
