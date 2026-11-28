# Quiz anatomiczny 3D – układ pokarmowy

Interaktywny quiz z anatomii całego układu pokarmowego na modelach 3D, z interfejsem i nazwami **wyłącznie po polsku**.

**Wersja online:** https://quiz-anatomia-uklad-pokarmowy.pages.dev

## Co zawiera

153 struktury od jamy ustnej do odbytu:
- **jama ustna:** wargi, dziąsła, policzki (mięsień policzkowy), podniebienie twarde i miękkie z języczkiem, łuki podniebienne, 32 zęby z zębami mądrości;
- **język i ślinianki:** język w częściach (wierzchołek, trzon, nasada, okolica brodawek okolonych, migdałek językowy) i jego mięśnie; dno jamy ustnej; ślinianki i ich przewody;
- **gardło:** migdałki, gardło w trzech częściach i mięśnie gardła;
- **przewód pokarmowy:** przełyk, żołądek w częściach, dwunastnica z opuszką, brodawkami i zgięciem dwunastniczo-czczym, jelito czcze i kręte, jelito grube w odcinkach z taśmami, odbytnica z bańką, kanał odbytu i zwieracze;
- **wątroba i drogi żółciowe:** wątroba w płatach lub opcjonalnie w segmentach I–VIII, więzadło sierpowate i obłe, pęcherzyk żółciowy, drogi żółciowe, bańka wątrobowo-trzustkowa;
- **pozostałe:** trzustka w częściach z przewodami, żyła wrotna, otrzewna (sieci, krezki).

Struktury oznaczone w aplikacji jako **„granice przybliżone”** nie mają osobnych siatek w atlasach. Ich granice zostały wyznaczone albo zamodelowane geometrycznie na podstawie sąsiednich narządów.

### Tryby

- **Nauka**: klikasz strukturę i widzisz jej nazwę. Po lewej jest drzewo struktur z wyszukiwarką, ukrywaniem i półprzezroczystością.
- **Quiz: wpisz nazwę**: struktura jest podświetlona, a Ty wpisujesz nazwę. Wielkość liter, brak polskich znaków, kolejność słów i drobne literówki nie są liczone jako błąd. Polskie synonimy są akceptowane.
- **Quiz: wskaż**: dostajesz nazwę i klikasz strukturę na modelu.
- Możesz zawęzić obszar (jama ustna / gardło i przełyk / żołądek i jelita / wątroba, trzustka, drogi żółciowe) i włączyć lub wyłączyć grupy: zęby, mięśnie, otrzewną, segmenty wątroby.
- Na końcu dostajesz wynik, listę błędów i przycisk „Powtórz błędy”.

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

- `app/`: gotowa strona statyczna (three.js r170, model GLB skompresowany meshopt, `data/structures.json` z nazwami i synonimami).
- `pipeline/`: skrypty Pythona (trimesh, scipy, fast-simplification), które z surowych atlasów budują model. Kolejność: `build.py`, potem `build2.py`, potem `export.py`, a na końcu `npx @gltf-transform/cli meshopt`. Surowe dane trzeba pobrać osobno (BodyParts3D 4.0 OBJ i FBX z Z-Anatomy).
- `tools/make_offline.mjs`: buduje wersję jednoplikową (esbuild).
- `tests/`: test end-to-end (Playwright) i test akceptacji nazw (`cd tests && node nazwy.mjs`).

## Źródła

- BodyParts3D, © The Database Center for Life Science, CC BY 4.0: https://dbarchive.biosciencedbc.jp/en/bodyparts3d/
- Z-Anatomy (Lluís Vinent i współtwórcy), CC BY-SA 4.0: https://github.com/LluisV/Z-Anatomy
- three.js, MIT

Więcej informacji jest w [CREDITS.md](CREDITS.md) i `app/credits.html`.

## Licencja

Projekt jest udostępniony na licencji **Creative Commons Uznanie autorstwa – Na tych samych warunkach 4.0 (CC BY-SA 4.0)**. Pełny tekst licencji jest w pliku [LICENSE](LICENSE). Biblioteka three.js zachowuje swoją licencję MIT.

Projekt służy do nauki. Modele są uproszczone, a części granic są przybliżone, więc nie zastępują atlasu ani podręcznika.
