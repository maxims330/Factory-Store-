# Jeden odcinek V5 — prywatny pilot
Bilet w jedną stronę. 45 s. Scenariusz zamknięty w script-locked-v5.json. Porównanie głosów: voice-compare-qc.json; wybrane, oddzielne wypowiedzi: selected/. Raport finalny: dialogue-v5-qc.json. Miks i 29 napisów są już gotowe, a nowe sceny i postacie przygotowano w Blenderze. Stan filmu przed renderem: szkic do oceny, nie publikować.
 
Weryfikacja i render lokalny:
```bash
python pilot_gate.py
# Blender 4.3.2 — istnieje zapisany i spakowany episode-v5-pilot.blend
blender -b episode-v5-pilot.blend -t 7 --python export_v5.py
bash encode_v5.sh
```
 
Zachowuje stałe modele (kopie tej samej siatki), kamery zgodne z dialogiem, rzeczywiste animowane pozy, mimikę otwierania ust według czasów słów, polskie napisy różnych kolorów i autorskie SFX. Weryfikacja ASR to nie pełna kontrola naturalności wymowy. Źródło nie jest podłączone do kolejki produkcyjnej ani publikacji. Ocenę obrazu względem wzorca i głosów wykonuje właściciel.
 
Do powtórzenia testu głosów potrzebne są modele ONNX i ich configi zgodne z voice-license-manifest.json, pobrane lokalnie do models/piper/ oraz Whisper small do models/whisper-small/. Karty licencji i weryfikowane SHA256 w pakiecie. Nie korzystać ze starszych modeli bazujących na lessac.
