# Quiz anatomiczny 3D – układ pokarmowy i mięśniowy

Interaktywny quiz z anatomii na modelach 3D, z interfejsem i nazwami **wyłącznie po polsku**. U góry wybierasz układ: **pokarmowy** albo **mięśniowy** (modele ładują się dopiero przy wyborze).

**Wersja online:** https://quiz-anatomia-uklad-pokarmowy.pages.dev

## Co zawiera

### Układ pokarmowy (130 struktur)
- **jama ustna:** wargi, dziąsła, policzki (mięsień policzkowy), podniebienie twarde i miękkie z języczkiem, łuki podniebienne, mięso podjęzykowe (bez zębów);
- **język i ślinianki:** język w częściach i jego mięśnie; dno jamy ustnej; ślinianki przyuszne, podżuchwowe, podjęzykowe (gruczoł podjęzykowy) i ich przewody;
- **gardło:** migdałki, gardło w trzech częściach, ujście gardłowe trąbki słuchowej, mięśnie gardła, krtań i kość gnykowa (punkty orientacyjne);
- **przewód pokarmowy:** przełyk, żołądek w częściach, dwunastnica, jelito czcze i kręte, jelito grube w odcinkach z taśmami, odbytnica z bańką, kanał odbytu (odbyt) i zwieracze;
- **wątroba i drogi żółciowe:** płaty lub segmenty I–VIII (też nazwy segmentów z ćwiczeń), więzadła sierpowate, obłe, trójkątne prawe i lewe, pęcherzyk żółciowy, drogi żółciowe zewnątrzwątrobowe, bańka wątrobowo-trzustkowa, żyła wrotna, tętnica wątrobowa wspólna i właściwa;
- **pozostałe:** trzustka w częściach z przewodami, śledziona (narząd układu chłonnego, pokazana jako punkt orientacyjny), otrzewna (sieci, krezki).

### Układ mięśniowy (116 mięśni + kość gnykowa)
Mięśnie z podręcznikowych rycin i kilka głębszych: głowa (21), szyja (14 z kością gnykową), klatka piersiowa i brzuch (14), grzbiet (14), kończyna górna (21), kończyna dolna (33). Każdy mięsień parzysty to jedno pytanie (podświetlone obie strony; „lewy/prawy” w odpowiedzi opcjonalne). Głowy mięśnia trójgłowego ramienia i mięśnia brzuchatego łydki są osobnymi pytaniami (nazwa całego mięśnia jest zaliczana z dopiskiem). Mięśnie mają przypisaną warstwę: powierzchowną, środkową lub głęboką. Szkielet jest półprzezroczystym tłem (nieklikalnym, można go wyłączyć).

Struktury oznaczone w aplikacji jako **„granice przybliżone”** nie mają osobnych siatek w atlasach. Ich granice zostały wyznaczone albo zamodelowane geometrycznie na podstawie sąsiednich narządów.

### Tryby

- **Nauka**: klikasz strukturę i widzisz jej nazwę oraz przyciski (Ukryj, Pokaż tylko to, Cofnij, Pokaż wszystko, Przybliż, Półprzezroczysta).
- **Quiz: wpisz nazwę**: struktura jest podświetlona, a Ty wpisujesz nazwę. Wielkość liter, brak polskich znaków, kolejność słów i drobne literówki nie są liczone jako błąd. Polskie synonimy są akceptowane.
- **Quiz: wskaż**: dostajesz nazwę i klikasz strukturę na modelu.
- Obszar zawęża widok i quiz. Na końcu dostajesz wynik, listę błędów i przycisk „Powtórz błędy”.

### Odkrywanie głębszych struktur

| Akcja | Co robi |
|---|---|
| klik | zaznacza strukturę |
| dwuklik / przytrzymanie palcem / Shift+klik | ukrywa kliknięty element i odsłania to, co pod nim |
| **H** | ukrywa zaznaczoną strukturę (obie strony) |
| Pokaż tylko to | zostawia tylko zaznaczoną strukturę |
| **Ctrl+Z** / Cofnij | przywraca ostatnio ukryte |
| Pokaż wszystko | przywraca wszystko, warstwy i przekroje |
| Warstwa mięśni | pokazuje od warstwy środkowej albo tylko głęboką |
| Przekrój przód→tył, prawa↔lewa | suwaki odcinające część modelu |
| Lista „Ukryte” | przywracanie pojedynczych struktur |

Ukryte, przezroczyste i odcięte przekrojem elementy oraz szkielet nie przechwytują kliknięć – klik trafia w pierwszą widoczną strukturę pod kursorem (także w quizie „wskaż”).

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
- `pipeline/`: skrypty Pythona (trimesh, scipy, fast-simplification), które z surowych atlasów budują model. Układ pokarmowy: `build.py`, `build2.py`, `build3.py` (usunięcie zębów, nowe struktury), `export3.py`. Układ mięśniowy i szkielet: `buildm.py` (lista mięśni w `muscles_spec.py`). Na końcu `npx @gltf-transform/cli meshopt`. Surowe dane trzeba pobrać osobno (BodyParts3D 4.0 OBJ i FBX z Z-Anatomy).
- `tools/make_offline.mjs`: buduje wersję jednoplikową (esbuild).
- `tests/`: test end-to-end (Playwright) i test akceptacji nazw (`cd tests && node nazwy.mjs`).

## Źródła

- BodyParts3D, © The Database Center for Life Science, CC BY 4.0: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/
- Z-Anatomy (Lluís Vinent i współtwórcy), CC BY-SA 4.0: https://github.com/LluisV/Z-Anatomy – w tym cały układ mięśniowy i szkielet
- three.js, MIT

Więcej informacji jest w [CREDITS.md](CREDITS.md) i `app/credits.html`.

## Licencja

Projekt jest udostępniony na licencji **Creative Commons Uznanie autorstwa – Na tych samych warunkach 4.0 (CC BY-SA 4.0)**. Pełny tekst licencji jest w pliku [LICENSE](LICENSE). Biblioteka three.js zachowuje swoją licencję MIT.

Projekt służy do nauki. Modele są uproszczone, a części granic są przybliżone, więc nie zastępują atlasu ani podręcznika.
