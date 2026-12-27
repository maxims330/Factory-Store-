# Story Factory AI — obowiązujące miejsce produkcji (27 XII 2026, 14:46 PL)

Najnowsze polecenie właściciela: historia i film mają powstawać **w istniejącej aplikacji Story Factory**, nie jako seria klatek, fragmentów i plików wysyłanych w czacie. To zmienia sposób dostarczania wyników, nie zaakceptowaną estetykę.

## Kryteria końcowe
- Jeden istniejący projekt, jeden panel, jeden rzeczywisty proces: planowanie pełnego scenariusza → polskie wypowiedzi → animacja → montaż → kontrola → prywatny gotowy MP4.
- Nowy mechanizm animacji i audio musi być faktycznie wywoływany przez worker Story Factory, nie osobny demonstracyjny skrypt ani odtwarzacz historycznych plików. Używać rzeczywistych job IDs, statusów, raportów, kroków i nowych artefaktów; zachować wcześniejsze eksporty jako archiwum, nie podszywać się pod nowy wynik. W panelu można wybrać/obejrzeć gotowy odcinek. Film nie wymaga przesyłania przez rozmowę.
- Testy, pojedyncze klatki, warianty głosu, animatik i pośrednie rendery pozostają prywatnymi artefaktami wewnętrznymi. Nie wysyłać ich użytkownikowi w czacie i nie prosić go o akceptację każdego z nich. Nie wyświetlać niedokończonych prób jako gotowych filmów.
- Czat: krótki rzeczowy status; końcowo link do działającej strony i konkretnego gotowego odcinka. Bez konieczności ręcznego przekazywania plików między czatem i stroną. Zasady graficzne i filmowe: docs/ASTRO_RESEARCH_2026-12-27.md oraz docs/ASTRO_CINEMATIC_CONTINUITY.md.
- Przy wdrożeniu prywatnym użyć istniejącego bezpłatnego projektu i preview, nie zakładać nowej strony, nie kupować planu ani nie uruchamiać publicznej publikacji. Tymczasem pracować nad jednym pełnym odcinkiem; nie wznawiać dawnej masowej kolejki.
- Weryfikacja E2E: utworzyć jeden nowy testowy job z panelu, zaobserwować realną zmianę statusu, po ukończeniu sprawdzić, czy `/api/jobs` i `/api/media` wskazują nowy artefakt i wideo faktycznie odtwarza się w tym samym panelu. Porównać jakość oraz ciągłość z referencją, sprawdzić polską mowę i napisy; nie raportować pełnego wdrożenia bez tego dowodu.

To wymaganie przekazane przez właściciela, nie deklaracja, że system już przeszedł test E2E.
