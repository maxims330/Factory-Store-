# Story Factory AI — natywny film 3D, standard z 27.12.2026
Status: nowa ścieżka rozwoju. Dotychczasowe filmy pozostają archiwum, a klipy GIF/I2V i ich montaż NIE są finalnym filmem 3D. Nie publikować ani nie uruchamiać masowej produkcji.

## Decyzja
Jedna biblioteka oryginalnych modeli i gotowych lokacji, Blender + Python w istniejącym środowisku. Cycles CPU jako pewny technicznie tryb bez karty dedykowanej; EEVEE tylko po potwierdzeniu zgodnego GPU. Godot Movie Maker jako możliwy szybszy backend po realnym teście grafiki. Natywne 24–30 fps, rozdzielczość docelowa pion 1080x1920, bez duplikacji klatek i sztucznego powiększania jako substytutu renderu. Wstępne podglądy w niższej rozdzielczości wyraźnie oznaczone.

## Plan produkcji
1. Zamknij logiczny polski scenariusz, przypisz aktora i emocję do każdej kwestii. Przed animacją nagraj każdą kwestię osobno; sprawdź wymowę i naturalność. Blokada ciągłości fabuły i czasów audio.
2. Biblioteka zasobów: jeden model 3D bohatera wraz z włosami, materiałami, ubraniem i rigami. Wymagany wzorzec zatwierdzony przez właściciela. Oryginalna tożsamość postaci; nie kopiować cudzych awatarów ani historii. Zasoby graficzne mają rejestr pochodzenia i licencji; utworzenie geometrii nie jest jeszcze dowodem zgodności wyglądu.
3. Lokacje kompletne w 3D: peron, pociąg, ulica z kilkoma domami, wnętrza. Pierwszy, środkowy i odległy plan, światła i cienie, rekwizyty, głębia kadru i widoczna przestrzeń za bohaterami. Biblioteka gotowych lokacji współdzielona między filmami.
4. Najpierw animatik z prostych brył i głosem (techniczny podgląd, nie final). Następnie staging, klatki kluczowe, gesty, przeniesienie ciężaru, chód, mrugnięcia, reakcje, spojrzenia, ruch ust z danych fonemicznych. Interpolacja wygładza przyspieszanie i kończenie ruchu. Nie poruszać poruszaniem całego obrazka; animować obiekty w przestrzeni.
5. Kamera filmowa na osi czasu: szerokie wejście w każdą nową lokację, średnie ujęcia pokazujące relacje i akcję, detale istotne fabularnie, reakcje i celowe ruchy (dolly, pan, tracking). Zachować oś dialogu i kierunek spojrzeń, ciągłość ruchu i rekwizytów. Przejście wykorzystujące ruch, dźwięk lub uzasadnione cięcie; przenikanie głównie przy zmianie pory lub wspomnieniu.
6. Render natywnych klatek w Blenderze; roboczy profil 270x480 / 4–8 próbek wyłącznie do technicznej kontroli. Finalny profil musi być przetestowany na faktycznej maszynie, skalowanie nie zastępuje wysokiej rozdzielczości. FFmpeg składa klatki z głosem, napisami i autorskimi SFX.
7. Kontrola jakości: czytelna akcja i fabuła, stała tożsamość, ruch animowanych obiektów i kamery, brak migotania, przebijania, przeskoków przestrzeni, odpowiednie tło, synchronizacja mowy i napisów, czysty miks. Minimum jeden pilot, bez automatycznej publikacji. Kontrola techniczna nie może oznaczać automatycznego zatwierdzenia artystycznego.

## Wykonalne narzędzia
- Blender (free/open source), skrypty Python, Cycles CPU. Natywny renderer: engine/native_render.py. Blender Studio opisuje produkcję scen, rigów, ujęć, animację i montaż: https://studio.blender.org/tools/pipeline/getting-started ; https://studio.blender.org/tools/pipeline-overview/shot-production/animation ; https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html . Ograniczenia EEVEE: https://docs.blender.org/manual/en/latest/render/eevee/limitations/limitations.html .
- Godot Movie Maker (open source): https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html . Zapis sceny 3D krok po kroku, do rozważenia po benchmarku. Three.js AnimationMixer: https://threejs.org/docs/pages/AnimationMixer.html (webowy podgląd).
- Roblox Studio — darmowe narzędzia animacji i oficjalny poradnik Blender PL: https://create.roblox.com/docs/pl-pl/art/blender ; https://create.roblox.com/docs/tutorials/use-case-tutorials/use-case-tutorial-overview . Poradniki twórców: https://www.youtube.com/watch?v=267aFypaeWU ; https://www.youtube.com/watch?v=k8hanW7FFuA . Wnioski od społeczności: https://www.reddit.com/r/Robloxanimation/comments/1xnkr3i/how_do_people_make_those_roblox_animation_stories/ ; https://www.reddit.com/r/ROBLOXStudio/comments/1u557n1 . Moon Animator opcjonalny, nie kupujemy.
- Polska edukacja: https://inf.ug.edu.pl/~piotao/zajecia/sylabusy/animacja/ ; https://www.youtube.com/watch?v=nRNRhytsCtY . Klatki kluczowe, interpolacja, kamera po ścieżce.
- Poly Haven CC0, https://polyhaven.com/pl/license ; ambientCG CC0 https://ambientcg.com/ . Materiały PBR i modele do budowy lokacji, nie pobierano cudzych filmów.
- Mixamo: darmowe konto Adobe, animacje do projektów komercyjnych wg FAQ, https://helpx.adobe.com/pl/creative-cloud/faq/mixamo-faq.html . Niepotrzebne do pierwszego pilota; weryfikacja retargetingu naszej klockowej postaci. FreeMoCap: https://github.com/freemocap/freemocap , opcjonalne przechwytywanie ruchu z własnego materiału.
- Piper: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md ; https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md . Osobno licencja konkretnego modelu i łańcucha danych. Rhubarb z rozpoznawaniem fonetycznym ma ograniczenia dla polskiego: https://github.com/DanielSWolf/rhubarb-lip-sync/issues/45 . Test na polskiej mowie + ręczne korekty. Istniejące głosy nie uznane automatycznie za naturalne.
- FFmpeg: https://ffmpeg.org/ffmpeg-filters.html ; Kdenlive https://docs.kdenlive.org/en/ . Montaż i napisy, bez opłaty za licencję.
- ComfyUI / Wan / LTX jako narzędzia opcjonalne do koncepcji, nie główny renderer postaci. https://github.com/Comfy-Org/workflow_templates/blob/main/site/knowledge/concepts/video-generation.md ; https://github.com/Wan-Video/Wan2.1 ; https://github.com/Wan-Video/Wan2.2 ; https://github.com/Lightricks/LTX-Video . Ciężkie modele wymagają sprzętu GPU; przykładowy oficjalny Wan2.2 5B przebieg wymaga 24 GB VRAM. Nie korzystać z płatnych API. Darmowy kod nie oznacza bezkosztowej infrastruktury.
- YouTube: https://support.google.com/youtube/answer/1311392 . Oryginalna fabuła i kreatywna wartość każdego odcinka; brak obietnicy zarobków i brak automatycznego publikowania.

## Uruchomienie (po przygotowaniu rzeczywistego pliku .blend)
```bash
blender -b film.blend -t 6 --python engine/native_render.py -- --output render-pilot --width 270 --height 480 --samples 8
```
Renderer zachowuje klatkaż sceny i zapisuje osobno każdą natywnie obliczoną klatkę. Raport techniczny i ścieżka do pliku źródłowego przechowują hashe. Nie potwierdza jakości artystycznej ani płynności przez sam hash. Przed zakodowaniem filmu wymagana weryfikacja sekwencji i rzeczywistej rozdzielczości.

## Status integracji
Nowy renderer jest oddzielną ścieżką techniczną. Nie podłączamy niedopracowanych assetów do istniejącej produkcji seryjnej i nie zastępujemy nimi zaakceptowanego filmu; panel ma nadal pokazywać archiwum. Potrzeba dopracowania modeli, animacji aktorskiej i dźwięku przed pełnym pilotem.
