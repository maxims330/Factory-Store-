# Story Factory AI — Klockowy Paradoks

Repozytorium przekazane Grokowi. Projekt: automatyczna produkcja oryginalnych, pełnych polskich animacji inspirowanych Roblox, z własnymi bohaterami i filmowym montażem. Nie publikować filmów ani nie uruchamiać masowej kolejki. Dodatkowy budżet 0 zł.

## Zacznij tutaj
- [Instrukcja dla Groka](GROK.md)
- [Docelowy system 3D](docs/CINEMATIC_3D.md) i [research](docs/ASTRO_RESEARCH_2026-12-27.md)
- [Wymagania filmowej ciągłości](docs/ASTRO_CINEMATIC_CONTINUITY.md), [integracja z panelem](docs/ASTRO_DELIVERY_CONTRACT.md)
- [Archiwum i opis wersji](docs/ASTRO_HANDOFF_ARCHIVE.md), [oryginalna referencja](assets/handoff/history/roblox-style-target.png)

Kod panelu: app/. Silnik: engine/. W assets/handoff/ znajdują się film V7, źródła i scena testowa, a w history/ komplet zachowanych materiałów prototypowych. Wersje V1–V7 są archiwalne, nie wszystkie zaakceptowane. Wymagania to płynna animacja postaci, bogate tło, szersze kadry, logiczna fabuła, naturalny głos po polsku, ruch pod dialog, napisy i odtwarzanie gotowego filmu na stronie. Nie zastępować animacji przesuwaniem klatek.

Panel Next.js: `npm install`, `npm run dev`. Sprawdź najpierw `python3 engine/factory.py status`; nie włączaj STORY_LEGACY_RENDER. Podgląd uruchamiaj prywatnie, panel nie posiada logowania. Kontynuuj dopiero po zrozumieniu dokumentacji.

Stan: prototyp, nie gotowy system; zachowaj V5/V7 jako materiał porównawczy. Nie zakładaj komercyjnych praw do cudzych modeli; respektuj manifesty licencji.

## Duże pliki
Z powodu limitu transferu pojedyncze duże archiwa i filmy zapisano w częściach `.part-001`, `.part-002` itd. Po sklonowaniu repozytorium wykonaj `python3 restore-handoff-assets.py`. Skrypt odtwarza oryginalne pliki i sprawdza każdą sumę SHA-256. Szczegóły w `assets/handoff/large-files.json`. Żaden duży plik nie jest zawartościowo pominięty.
