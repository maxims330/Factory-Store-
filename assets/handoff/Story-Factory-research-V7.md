# Story Factory • research i decyzje produkcyjne • 27.12.2026

## Wnioski
Przeanalizowano polskojęzyczne materiały Roblox Studio i YouTube, anglojęzyczne przewodniki, opisy procesów twórców Shorts, dyskusję DevForum, źródła dostawców narzędzi, karty modeli TTS oraz zasady publikacji. Jest to wybór źródeł z publicznego internetu, nie przeszukanie każdego prywatnego forum.

| Obszar | Co wynika ze źródeł | Zastosowanie w V7 |
|---|---|---|
| Scenariusz | Mocna pierwsza kwestia, jedna reguła świata, konsekwencje i zaskoczenie | Cena biletu jest zapowiedziana i widz może sprawdzić jej skutek. Koniec domyka historię. |
| Realizacja | Stałe postacie i plan ujęć, rzeczywiste animacje, czytelne reakcje | Wspólne referencje Kuby/Oli, krótkie sekwencje generatywne, montaż pod dialog. |
| Kamera | Zmiana planów, reakcje, szczegóły ważnych przedmiotów | Peron, bilet, twarz, wagon, telefon, fotografia i album. |
| Głos | Wiele naturalnie brzmiących kwestii i krótkie przerwy | Matcha PL V2, oddzielne linie, rytm losowany, oddzielna kontrola tekstu. |
| Montaż | Pionowy obraz, czytelne napisy, krótkie ujęcia | 1080 × 1920, 30 fps kontener, napisy słowo po słowie wg wymuszonego dopasowania Whisper, dźwięk pod dialogiem. |
| Monetyzacja | YouTube wymaga oryginalnej wartości; powielane schematy mogą dyskwalifikować. TikTok Creator Rewards wymaga oryginalnego filmu ponad minutę i spełnienia warunków regionalnych/konta. | Własna fabuła, zachowana ciągłość, brak cudzych klipów i muzyki. Odcinek jest krótszy niż minuta; nie kwalifikuje się do tego warunku TikTok Creator Rewards. |

## Ocena metod
- Roblox Studio/Blender — pełny rig, płynna animacja i spójna tożsamość w każdym kadrze. Najlepszy docelowy sposób przy wysokiej jakości własnych modeli, lecz poprzednie modele V5/V6 nie odpowiadają wzorcowi. Nie użyto ich w pilocie V7.
- Referencje → GIF-y → FFmpeg — obraz dużo bliżej zatwierdzonych postaci. Wybrany sposób w tym środowisku. Krótkie ujęcia mają ograniczoną liczbę klatek źródłowych, ruch ust nie jest sterowany fonemami, obraz jest skalowany. To nie jest pełna animacja GPU 3D ani gwarancja identycznej postaci.
- Lokalny image-to-video (LTX, Wan i podobne) — atrakcyjny następny silnik przy właściwym GPU. Aktualny executor nie wykazuje urządzenia NVIDIA; LTX Desktop zaleca 24 GB VRAM pod Linux i znaczną przestrzeń dyskową. Nie instalowano płatnych usług, nie deklaruje się działającego silnika pełnej animacji GPU.
- Usługi generowania video z wtyczek: katalog zawiera m.in. Runway, fal i Higgsfield; dostęp wymaga zewnętrznych kont i może wiązać się z kredytami. W V7 skorzystano tylko z narzędzia już dostępnego w rozmowie i lokalnego montażu.

## Źródła i wiarygodność
1. [BloxDevGuides, Viral Roblox animation stories](https://bloxdevguides.com/guides/viral-roblox-animations/) — poradnik branżowy, struktura i animowanie.
2. [Blurky, In This Town Videos: How to Make Them](https://www.youtube.com/watch?v=U1bIPzHfMlA) — publiczny opis siedmiu kroków, nie dokumentacja konkretnych twórców.
3. [Bebblox, How to Make Viral Roblox Shorts With Claude AI](https://www.youtube.com/watch?v=5XoN7_9oP2U) — publiczny opis pipeline'u i deklarowane obserwacje tempa. Deklaracje autora o wynikach nie zostały niezależnie zweryfikowane.
4. [Clico, How to Make Roblox Story Videos](https://tryclico.com/blog/how-to-make-roblox-story-videos) — komercyjny poradnik, jako dodatkowe źródło technik, bez przyjmowania obietnic zarobków.
5. [Roblox PL, Tworzenie animacji postaci](https://create.roblox.com/docs/pl-pl/tutorials/use-case-tutorials/animation/create-an-animation) — oficjalna dokumentacja.
6. [Roblox PL, Edytor animacji](https://create.roblox.com/docs/pl-pl/animation/editor) — oficjalna dokumentacja.
7. [HorrakYT, polski poradnik animacji](https://www.youtube.com/watch?v=IWJax-XHFno) — opis i kontekst poradnika dla polskiej społeczności.
8. [Roblox DevForum, Blender animation](https://devforum.roblox.com/t/how-do-i-start-animating-on-blender-for-roblox/4956644) — doświadczenia społeczności, wskazówki FBX.
9. [LTX Desktop, wymagania sprzętowe](https://github.com/Lightricks/LTX-Desktop/) — oficjalny projekt.
10. [Matcha-TTS-PL-v2, karta modelu](https://huggingface.co/machinekind/Matcha-TTS-PL-v2) — rytm mowy i licencja.
11. [YouTube, zasady monetyzacji](https://support.google.com/youtube/answer/1311392?hl=pl) — oficjalne reguły.
12. [YouTube, Shorts i zarabianie](https://support.google.com/youtube/answer/10059070?hl=pl-PL) — 1000 subskrybentów i 10 mln kwalifikujących się publicznych wyświetleń Shorts w 90 dni w ścieżce reklam Shorts; obowiązuje też weryfikacja kanału.
13. [TikTok, Creator Rewards](https://support.tiktok.com/pl/business-and-creator/creator-rewards-program/how-is-the-creator-rewards-program-different-from-the-tiktok-creator-fund) — oficjalne wymaganie czasu i oryginalności; sprawdzić dostępność w kraju i na koncie przed planem przychodów.
14. [TikTok, treści AI](https://support.tiktok.com/pl/using-tiktok/creating-videos/ai-generated-content) — zasady oznaczania.

## Rekomendacja publikacyjna
YouTube Shorts jako pierwszy kanał; TikTok do odkrywania widowni, a dłuższe (> 60 s) odcinki można projektować osobno. Oznaczać fikcję i użycie AI zgodnie z politykami platformy; sprawdzić oznaczenie odbiorców (w tym „dla dzieci”, jeżeli materiał jest kierowany do dzieci). Nie publikować masowo takich samych fabuł ani nie kupować interakcji. Po uzyskaniu danych analizować retencję początku, średni czas oglądania i momenty odpływu. Brak gwarancji akceptacji programu partnerskiego lub przychodów. V7 jest prywatnym plikiem produkcyjnym.
