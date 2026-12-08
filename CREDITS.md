# Źródła i uznanie autorstwa

- **BodyParts3D**: "BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International" (https://dbarchive.biosciencedbc.jp/en/bodyparts3d/). Wykorzystane zestawy: `partof_BP3D_4.0_obj_99` i `isa_BP3D_4.0_obj_99`.
- **Z-Anatomy**: Lluís Vinent i współtwórcy, https://github.com/LluisV/Z-Anatomy. Licencja CC BY-SA 4.0. Z-Anatomy częściowo bazuje na BodyParts3D.
- **three.js** (r170): © three.js authors, licencja MIT (`app/vendor/THREE_LICENSE.txt`).

Z Z-Anatomy pochodzą też wszystkie mięśnie (`MuscularSystem100.fbx`) i szkielet (`SkeletalSystem100.fbx`).

Modele `app/models/pokarmowy.glb`, `miesniowy.glb` i `szkielet.glb` to utwory zależne: wycięte, dopasowane (ICP), podzielone na części, zdecymowane i skompresowane (meshopt) siatki z powyższych źródeł oraz struktury zamodelowane geometrycznie. Udostępniane są na licencji CC BY-SA 4.0.

Szczegóły, w tym lista struktur zamodelowanych („granice przybliżone”), są w `app/credits.html`.

Modele z zakładki „Karta pracy” (ściana przewodu wzorowana na modelu 3B Scientific K23, pierścień limfatyczny gardła, grzbiet języka) są schematami zbudowanymi proceduralnie (`pipeline/build_karta.py`), CC BY-SA 4.0.

Nowe działy (układ moczowy, nerka, nefron, pęcherz moczowy, układ rozrodczy żeński i męski, zapłodnienie, gruczoły dokrewne, układ oddechowy, pęcherzyki płucne, serce) łączą siatki BodyParts3D i Z-Anatomy ze strukturami zbudowanymi proceduralnie (`pipeline/s5_*.py`, `pipeline/lib5.py`). Struktury proceduralne i wyznaczone geometrycznie mają w aplikacji dopisek „granice przybliżone”; pełna lista jest w `app/credits.html` i README. Działy „Zapłodnienie i pierwsze dni ciąży” i „Pęcherzyki płucne” oraz prawie cały układ żeński to schematy, nie skany. CC BY-SA 4.0.

Fiszki z genetyki: definicje z „BAZY POJĘĆ I TERMINÓW Z ZAKRESU GENETYKI” bez zmian; wersje „Prościej” to własne uproszczenia tych definicji (`pipeline/genetyka_prosto.json`).
