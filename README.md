# Quiz anatomiczny 3D – układ pokarmowy, wątroba, trzustka, jama ustna, karta pracy, mięśnie + fiszki z genetyki

Interaktywny quiz z anatomii na modelach 3D, z interfejsem i nazwami **wyłącznie po polsku**. Każda zakładka ładuje swój model dopiero po wybraniu.

**Wersja online:** https://quiz-anatomia-uklad-pokarmowy.pages.dev

## Zakładki

| Zakładka | Struktur | Co zawiera |
|---|---|---|
| **Układ pokarmowy** | 136 | cały przewód pokarmowy z narządami dodatkowymi (bez zębów) |
| **Wątroba** | 29 | płaty (prawy, lewy, czworoboczny, ogoniasty) **albo** segmenty I–VIII (z IVa/IVb), więzadła (sierpowate, obłe, wieńcowe, trójkątne prawe i lewe), żyła wrotna, żyła główna dolna, żyły wątrobowe, tętnica wątrobowa wspólna i właściwa, przewody wątrobowe prawy/lewy/wspólny, pęcherzyk żółciowy, przewód pęcherzykowy, przewód żółciowy wspólny; widoki: powierzchnia przeponowa i trzewna |
| **Trzustka** | 18 | głowa, wyrostek haczykowaty, szyjka, trzon, ogon, przewód trzustkowy (Wirsunga) i dodatkowy (Santoriniego), przewód żółciowy wspólny, bańka wątrobowo-trzustkowa, brodawka większa i mniejsza, części dwunastnicy, śledziona |
| **Jama ustna i język** | 27 | wargi, podniebienie twarde i miękkie, języczek, łuki, migdałek podniebienny, dno jamy ustnej, wędzidełko języka, mięsko i fałd podjęzykowy, ślinianki z przewodami, gruczoł podjęzykowy, język (koniuszek, trzon, nasada) + opcjonalnie mięśnie języka |
| **Karta pracy** | 26 + 4 + 11 | 3 podwidoki: **ściana przewodu** (model K23: przełyk, dno żołądka, jelito czcze, okrężnica; z przodu 8 warstw ściany i struktury, z tyłu komórki), **pierścień limfatyczny gardła** (migdałki gardłowe, trąbkowe, podniebienne, językowe), **grzbiet języka i brodawki** (nagłośnia, migdałki, trzon, bruzdy, otwór ślepy, brodawki okolone/liściaste/grzybowate/nitkowate) |
| **Układ mięśniowy** | 78 + kość gnykowa | **tylko** mięśnie opisane na rycinach: głowa 15, szyja 10, klatka piersiowa i brzuch 6, grzbiet 5, kończyna górna 17 (w tym 3 głowy m. trójgłowego), kończyna dolna 25 (w tym 2 głowy m. brzuchatego łydki) |
| **Genetyka – fiszki** | 200 haseł | fiszki z pojęciami z genetyki (bez modelu 3D) – opis niżej |

Struktury oznaczone **„granice przybliżone”** nie mają osobnych siatek w atlasach – zostały wyznaczone lub zamodelowane geometrycznie. Modele z karty pracy są schematami zbudowanymi proceduralnie.

### Tryby

- **Nauka**: klikasz strukturę i widzisz jej nazwę oraz przyciski (Ukryj, Pokaż tylko to, Cofnij, Pokaż wszystko, Przybliż, Półprzezroczysta).
- **Quiz: wpisz nazwę**: wielkość liter, brak polskich znaków, kolejność słów i drobne literówki nie są błędem; polskie synonimy są akceptowane; strona „lewy/prawy” jest opcjonalna.
- **Quiz: wskaż**: dostajesz nazwę i klikasz strukturę na modelu.
- **Widok**: gotowe ustawienia kamery (np. „Przód (warstwy)” / „Tył (komórki)”), przełącznik płaty/segmenty, przełącznik mięśni języka.

### Odkrywanie głębszych struktur

| Akcja | Co robi |
|---|---|
| klik | zaznacza strukturę |
| dwuklik / przytrzymanie palcem / Shift+klik | ukrywa kliknięty element i odsłania to, co pod nim |
| **H** | ukrywa zaznaczoną strukturę |
| Pokaż tylko to | zostawia tylko zaznaczoną strukturę |
| **Ctrl+Z** / Cofnij | przywraca ostatnio ukryte |
| Pokaż wszystko | przywraca wszystko, warstwy i przekroje |
| Warstwa mięśni | (układ mięśniowy) od warstwy środkowej albo tylko głęboka |
| Przekrój przód→tył, prawa↔lewa | suwaki odcinające część modelu |
| Lista „Ukryte” | przywracanie pojedynczych struktur |

## Genetyka – fiszki

Osobna zakładka z fiszkami (adres `#genetyka`). Nie wczytuje modeli 3D. Działa też w wersji offline.

- **Źródło:** „BAZA POJĘĆ I TERMINÓW Z ZAKRESU GENETYKI” – 200 haseł z definicjami, przepisanych dosłownie do `app/data/genetyka.json`.
- **Fiszka** obraca się po kliknięciu, stuknięciu albo spacją. Między kartami jest krótka animacja przesunięcia. Przy ustawieniu systemowym „ogranicz ruch” animacje są wyłączone.
- **Kierunek:** termin → definicja albo definicja → termin.
- **Sterowanie:** ← poprzednia, → następna, spacja – odwróć, **1** – Umiem, **2** – Jeszcze nie. Na telefonie: przesunięcie palcem w lewo / w prawo.
- Karta oznaczona **„Jeszcze nie”** wraca kilka kart później w tej samej sesji i trafia do trudnych.
- **Tasuj**, **Tylko trudne**, **Wyzeruj postęp**, licznik (np. „37 / 200”, „umiem: 20 / 200”) i pasek postępu.
- Postęp zapisuje się w przeglądarce (localStorage).
- **Wyszukiwarka** i **litery A–Z** przenoszą do hasła. **Lista haseł** pokazuje wszystkie hasła z definicjami.
- **Wpisz hasło:** widać definicję, wpisujesz termin. Sprawdzanie jak w quizie anatomicznym: bez polskich znaków, drobne literówki są zaliczane, nazwa w nawiasie jest opcjonalna.

## Jak uruchomić

- **Bez instalacji:** otwórz `app/uklad_pokarmowy_offline.html` w przeglądarce. To jeden plik i działa bez internetu.
- **Z serwera lokalnego:**
  ```
  cd app
  python3 -m http.server 8765
  ```
  i otwórz http://localhost:8765
- **Hosting statyczny** (Cloudflare, GitHub Pages itp.): opublikuj katalog `app/`.

## Struktura repozytorium

- `app/`: gotowa strona statyczna (three.js r170; modele `models/pokarmowy.glb`, `models/miesniowy.glb`, `models/szkielet.glb` skompresowane meshopt; `data/pokarmowy.json` i `data/miesniowy.json` z nazwami, synonimami i warstwami).
- `pipeline/`: skrypty Pythona (trimesh, scipy, fast-simplification), które z surowych atlasów budują model. Układ pokarmowy: `build.py`, `build2.py`, `build3.py` (usunięcie zębów, nowe struktury), `export3.py`. Zakładki wątroba/trzustka/jama ustna: `build4.py`, `export4.py`. Karta pracy: `build_karta.py`. Układ mięśniowy i szkielet: `buildm.py` (lista mięśni w `muscles_spec.py`, zbiór `KEEP`). Na końcu `npx @gltf-transform/cli meshopt`. Surowe dane trzeba pobrać osobno (BodyParts3D 4.0 OBJ i FBX z Z-Anatomy).
- `tools/make_offline.mjs`: buduje wersję jednoplikową (esbuild).
- `app/fiszki.js`, `app/data/genetyka.json`: zakładka „Genetyka – fiszki”.
- `tests/`: test end-to-end (Playwright: `e2e.py` – modele 3D, `fiszki.py` – fiszki) i test akceptacji nazw (`cd tests && node nazwy.mjs`).

## Źródła

- BodyParts3D, © The Database Center for Life Science, CC BY 4.0: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/
- Z-Anatomy (Lluís Vinent i współtwórcy), CC BY-SA 4.0: https://github.com/LluisV/Z-Anatomy – w tym cały układ mięśniowy i szkielet
- three.js, MIT
- Fiszki z genetyki: „BAZA POJĘĆ I TERMINÓW Z ZAKRESU GENETYKI” (materiał dydaktyczny do zajęć), tekst bez zmian

Więcej informacji jest w [CREDITS.md](CREDITS.md) i `app/credits.html`.

## Licencja

Projekt jest udostępniony na licencji **Creative Commons Uznanie autorstwa – Na tych samych warunkach 4.0 (CC BY-SA 4.0)**. Pełny tekst licencji jest w pliku [LICENSE](LICENSE). Biblioteka three.js zachowuje swoją licencję MIT.

Projekt służy do nauki. Modele są uproszczone, a części granic są przybliżone, więc nie zastępują atlasu ani podręcznika.
