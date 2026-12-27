# ASTRO — zatwierdzony wzorzec Klockowego Paradoksu

**Wersja wizualna zatwierdzona przez właściciela 26.12.2026.** Pełny wzorzec jest własną grafiką wygenerowaną na potrzeby projektu, w Bibliotece pod nazwą roblox-style-target.png. Lokalny podgląd: `engine/assets/astro-style-target.jpg`. Nie jest to klatka fizycznego renderera ani gotowy materiał wideo. To zatwierdzona poprzeczka jakości.

## Ustalenia użytkownika
- Nazwa kanałów: Klockowy Paradoks, sugerowane @klockowyparadoks.
- Całość po polsku: fabuła, dialogi, naturalny lektor, napisy, tytuły, opisy, napisy wewnątrz świata. Nie akceptować angielskiego jako wariantu awaryjnego.
- Dodatkowy koszt 0 zł. Najpierw jeden zaakceptowany pełny film, następnie skalowanie do 10/dzień. Publikacja po kontroli jakości i decyzji właściciela.
- Inspiruj się rzeczywistymi twórcami Roblox Stories i formatami, nie kopiuj ich materiałów/muzyki/postaci.

## Standard obrazu
1. Oryginalny awatar R6: proporcje Roblox, głowa zaokrąglona cylindryczna, płaska wyrazista twarz, proste prostopadłościenne kończyny.
2. Bohater: szczegółowe warstwowe, brązowe kosmyki z wyraźnym kierunkiem i objętością; złota spinka; ciemnoturkusowa bluza z teksturą dzianiny, zamkiem, sznurkami, szwami, ciemne sprane dżinsy i buty.
3. Sceneria przypomina grę Roblox Studio: tekstury asfaltu, trawy, drewna i chodnika, drzewa, domy, rekwizyty; naturalne cienie, zmienne filmowe światło. Kamera blisko postaci; gesty, emocje, kluczowe przedmioty i zmiany kątów. Nie zastępować animacji pokazem slajdów.
4. Najlepszy kadr nie jest wystarczający: spójność postaci w każdym ujęciu, czytelna mimika, brak odłączonych kończyn, naturalne ruchy, napisy w bezpiecznej strefie, ludzki polski głos.
5. Przykładowe rzeczywiste kadry twórców do porównania: https://bloxdevguides.com/img/viral/viral-gelo-in-this-town.webp ; https://bloxdevguides.com/img/viral/viral-pov-and-power-shorts.webp ; https://bloxdevguides.com/img/anim/anim-studio-power-orb.webp

## Aktualny stan zweryfikowany 26.12.2026
`engine/night.cpp` ma już funkcję astroHead, wstępne włosy, spinkę, mimikę i bluzę. To częściowe wdrożenie. Nie osiąga automatycznie jakości zatwierdzonego kadru. `engine/render.py` wykonuje render z night.cpp, a `engine/factory.py` sprawdza poprawność techniczną. Nie utożsamiać technical_qc=pass z zatwierdzonym wyglądem. Katalog engine/stories.json nadal zawiera angielskie historie; filtr języka w panelu nie zastępuje walidacji języka w produkcji. Wdrożenie pełnej polskiej ścieżki należy sprawdzić w end-to-end.
Do czasu jakościowego odbioru pełnego odcinka traktować nowe pliki jako szkice. Nie uznawać tej dokumentacji ani podglądu za ukończone wdrożenie animacji.

## Do wykonania w głównej gałęzi produkcyjnej
Rozwinąć istniejący renderer i tekstury (bez zastępowania projektu), wyprodukować jeden polski odcinek, porównać zestaw klatek z lokalnym wzorcem, sprawdzić naturalny głos i napisy, a następnie przekazać odcinek do akceptacji. Wzorzec i kryteria są wspólne dla obu czatów.
