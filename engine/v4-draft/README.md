# STORY FACTORY AI — roboczy odcinek V4
Stan: **prototyp do oceny**. V3 odrzucony. Nie publikować ani włączać kolejki automatycznej.

Scenariusz: `scenariusz-timed.json`, zawiera 3 postacie, 8 kwestii, działania i czasy. Kompletna ścieżka audio ma ok. 37 s. Model Supertonic 3 (lokalny, Open RAIL-M) trzy wbudowane style M3, F1, M2; żadnego klonowania ludzi. Lokalny Whisper small odczytał 91/91 słów, 3 słowa mają mniejszą pewność automatycznego rozpoznawania — wymagany odsłuch. Naturalność i spójność ekranowa nie są jeszcze zatwierdzone. Nie przypisujemy AI prawdziwych nagrań.

## Jak odtworzyć
1. Python 3.12 i pakiet `supertonic` (wersja testowana zapisana w `requirements.txt`). `download.sh` pobiera konkretne opublikowane publicznie wagi modelu, bez API i płatności.
2. `python generate_dialogues.py` generuje ścieżkę z trzech głosów. Wynik może się różnić od zatwierdzonej wersji; ponowić kontrolę transkrypcji.
3. Blender 4.3.2: `blender -b -t 7 --python station.py` buduje scenę peronu i rig. Oryginalna siatka i materiały; dwie tekstury pochodzą z własnego, zatwierdzonego wcześniej obrazu referencyjnego.
4. `ASTRO_KEYFRAMES=1 blender -b -t 7 --python episode.py` buduje robocze, animowane sceny peronu, wagonu, pokoju, ustawia cięcia zgodnie z czasem audio i zapisuje po jednej klatce kontrolnej.
5. Oceniać najpierw dialogi i wygląd, potem pełny render i zsynchronizowane napisy. Źródło nie jest podłączone do kolejki produkcyjnej.

Licencja modelu: https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE. Modele nie są dołączone; kod/referencje i ścieżki są przeznaczone do prywatnej pracy właściciela nad projektem.
