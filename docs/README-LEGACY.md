# Story Factory AI • Midnight Line

Prototyp do prywatnej produkcji anglojęzycznych pionowych animacji 3D. Pierwszy katalog zawiera dwa filmy z gotowym udźwiękowieniem i osiem scenariuszy z roboczą syntezą mowy. Autorskie postacie, modele, sceny i podkład. Każde uruchomienie używa zasobów procesora i miejsca na dysku.

## Pierwsze uruchomienie

Testowano na Linuksie z Pythonem 3.11+, FFmpeg z libass, flite i libx264, g++ z C++17, DejaVu Sans, Node 22+ i npm. Skrypt instalacyjny dla Debiana lub Ubuntu wymaga uprawnień do instalacji pakietów, jeśli brakuje narzędzi.

```sh
sh engine/bootstrap.sh
npm install
python3 engine/factory.py run
npm run dev -- --port 3000
```

Otwórz http://localhost:3000 w zaufanym środowisku. Panel nie ma logowania. Nie wystawiaj go do internetu. Do uruchamiania wyłącznie na lokalnym komputerze użyj `npx next dev --hostname 127.0.0.1` zamiast skryptu dev. Nie uruchamiaj niezabezpieczonego serwera w obcej sieci. W ProductOS korzystaj z prywatnego projektu i kontroluj dostęp do linku podglądu.

## Obsługa

- `python3 engine/factory.py status` pokazuje kolejkę i kontrolę techniczną w JSON.
- `python3 engine/factory.py plan --limit 2` dodaje do dwóch pomysłów. Łącznie najwyżej 10 nowych zleceń na datę w Warszawie.
- `python3 engine/factory.py work` podejmuje niezakończone zlecenia. `run` łączy planowanie i produkcję.
- `python3 engine/factory.py pause` zatrzymuje po bieżącym filmie. `resume` zdejmuje blokadę. Potem uruchom `work` albo użyj panelu.
- `python3 engine/factory.py retry` wraca do nieudanych zleceń, które mają mniej niż trzy próby. Przed ponowieniem sprawdź komunikat błędu i wolne miejsce.
- `python3 engine/tests.py` uruchamia testy bez sieci w tymczasowej bazie. Komunikat ffprobe o wadliwym MP4 jest celowy.
- `npm run typecheck` i `npm run build` weryfikują panel.

Pliki po kontroli znajdziesz w `.story-factory/exports/ID/`. Każdy katalog zawiera MP4, SRT, opis TXT, kadr JPG, dane scen oraz raport JSON. Dane lokalne nie trafiają do Git. Skopiuj cały katalog `.story-factory` przy zatrzymanym procesie przed zmianą środowiska. W nowej instalacji bez historii limit i ochrona przed duplikatami zaczynają się od zera. Środowisko testowe może być usypiane lub usuwane.

## Następne historie

Przy braku nowych danych kolejka kończy pracę. Nie generuje kolejnych kopii pierwszych dziesięciu filmów. Nowe historie dodawaj poleceniem `python3 engine/intake.py < historie.json` po wczytaniu pierwszego katalogu, a następnie `python3 engine/factory.py work`. Format opisuje dokumentacja architektury. Wariant z harmonogramem zadania w ChatGPT i poleceniem intake nie wymaga zainstalowania lokalnego modelu. Rzeczywista dostępność narzędzi w zadaniu zależy od połączeń i pozostałych darmowych zasobów.

Osobną opcją na własnym komputerze jest `python3 engine/factory.py daily`. Sprawdza kolejkę co 15 minut, działa do zatrzymania procesu i wymaga włączonego komputera. Po wyczerpaniu katalogu może pisać nowe historie przez skonfigurowaną wcześniej Ollamę. Ustaw `OLLAMA_NO_CLOUD=1` w usłudze Ollama, sprawdź, czy model działa offline, i dopiero wtedy uruchom silnik z `STORY_LOCAL_MODEL` ustawionym na dokładną nazwę już zainstalowanego modelu oraz `STORY_OFFLINE_CONFIRMED=1`. Brak automatycznego pobierania modeli. Nie uruchamiaj dwóch niezależnych harmonogramów dla tej samej kolejki. Lokalny model wymaga osobnego sprawdzenia na własnym sprzęcie.

## Publikacja i pomiar

Panel zawiera eksport. Odtwórz film i oceń dialogi, pochodzenie treści, grupę odbiorców i dopasowanie scen przed publikacją. Na start można wgrać plik ręcznie w aplikacjach. Instrukcje opcjonalnego interfejsu do wysyłki znajdują się w [architekturze](docs/ARCHITECTURE.md).

Do pomiaru wyników utwórz prywatną kopię `engine/analytics.csv` w katalogu danych. Wpisz ID filmu, platformę youtube lub tiktok, czas od publikacji 24 lub 72 godziny, liczbę wyświetleń, średnią liczbę sekund oglądania i nowych obserwujących. Polecenie `python3 engine/metrics.py .story-factory/analytics.csv` grupuje pomiary według platformy i wieku publikacji. Wyniki to procent długości obejrzany średnio i liczba obserwujących na tysiąc wyświetleń. Możliwy jest wynik powyżej 100% przy powtórkach. Brak danych nie stanowi dowodu zerowych zarobków.
