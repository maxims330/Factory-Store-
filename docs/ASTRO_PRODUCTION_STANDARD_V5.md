# Klockowy Paradoks / Story Factory AI — standard produkcji
Właściciel: Właściciel. Jeden odcinek pilotażowy, po polsku, do ręcznej akceptacji. Koszt dodatkowy 0 zł. Nie uruchamiać masowej produkcji ani publikacji. Dotychczasowy kod i odrzucone prototypy zachować jako archiwum.

## Bramki jakości
1. **Scenariusz:** cel bohatera, powód wydarzeń, jasna reguła świata, przyczyna i konsekwencja, rozwiązanie oraz stan postaci po odcinku. Każda kwestia ma ID, mówcę, emocję, działanie na ekranie, plan kamery. Spójność między odcinkami zapisana w continuity; brak resetów postaci bez wyjaśnienia. Przegląd family-friendly (bez przekleństw, przemocy graficznej, straszenia lub niebezpiecznych instrukcji; nie udawać klasyfikacji platformy).
2. **Głos:** finalny tekst zablokowany przed nagraniem. Lokalny Piper, jeden plik na wypowiedź, stały głos każdej postaci, subtelne tempo i odstępy; odmiany ponawiać na błędach wymowy. Rozpoznawanie Whisper sprawdza słowa i czasy; nie dowodzi naturalnej wymowy ani emocji, potrzebny odsłuch.
3. **Animacja:** jedna biblioteka modeli i tekstur, tożsamość bez losowych zmian; ujęcia i gesty sterowane czasem głosu. Zmiana kadru przy nowej kwestii lub reakcji. Ruch rzeczywisty, nie slajdy. Ustalać mimikę i ruchy ust w odniesieniu do mówcy, a nie do narratora poza kadrem.
4. **Montaż:** polskie napisy na podstawie czasów słów; maksymalnie kilka słów na ekranie, kolory bohaterów, bezpieczne marginesy; delikatne autorskie SFX dopasowane do widocznych zdarzeń, bez cudzej muzyki. Odcinek jest osobną, logicznie zamkniętą historią.
5. **Kontrola:** kod i zasoby z hashami; przegląd klatek (stałe postacie) i odsłuch pełnego filmu. Finalny eksport prywatny do oceny, żadnego automatycznego publikowania. Kontynuacja i produkcja >1 dopiero po odrębnej decyzji właściciela.
 
## Licencje głosu: zweryfikowane kopie
Dokumentacja Piper: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md
* Darkman medium oraz MC Speech medium: karty obecnych wersji potwierdzają polskie zbiory CC0 i bazę **rdh** (CC0); obie znajdują się w wykazie komercyjnie dopuszczalnych łańcuchów treningowych. Nie wystarczy nazwa modelu. Starsze kopie o bazie lessac nie kwalifikują się.
* Darkman: https://huggingface.co/rhasspy/piper-voices/blob/main/pl/pl_PL/darkman/medium/MODEL_CARD
* MC Speech: https://huggingface.co/rhasspy/piper-voices/blob/main/pl/pl_PL/mc_speech/medium/MODEL_CARD
* Opcjonalnie głos Gosia dla Oli: własne dane CC0, baza Hi-Fi TTS reader 92 (Cori Samuel), CC BY 4.0. Przy wykorzystaniu dołączyć uznanie autorstwa datasetu Hi-Fi TTS, https://www.openslr.org/109/ i https://github.com/OHF-Voice/voice-datasets ; model card: https://huggingface.co/rhasspy/piper-voices/blob/main/pl/pl_PL/gosia/medium/MODEL_CARD
* Piper jest GPL-3.0; użycie do generowania dźwięku nie oznacza automatycznie licencji GPL na film. W razie dystrybucji programu lub własnej zmodyfikowanej wersji obowiązki GPL pozostają. Projekt Piper nie udziela odrębnych praw do modeli; licencje danych i potencjalne prawa do modeli należy rozpatrywać osobno. Dokumentacja sama zaznacza niepewność prawną dotyczącą pochodnych modeli; brak gwarancji prawnej. Nie imitujemy znanego twórcy ani nie klonujemy osób.
 
## Research
* https://bloxdevguides.com/guides/roblox-narrator-voice/ — technika osobnych kwestii, krótkie przerwy, stały lektor i synchronizacja słów. Opisują płatne ElevenLabs; nie korzystamy z niego.
* https://umbrellacreators.com/blog/how-to-edit-roblox-story-videos — scenariusz i głos przed animacją, ciągłość ubiorów, reakcje, krótkie napisy i efekty pod dialogiem.
