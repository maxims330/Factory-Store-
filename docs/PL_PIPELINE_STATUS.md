# Klockowy Paradoks — pilotaż PL, 26.12.2026
- Zatwierdzony standard: docs/ASTRO_APPROVED_STYLE.md i engine/assets/astro-style-target.jpg.
- Polski odcinek jest trwałym, odtwarzalnym źródłem w engine/stories_pl.json i assets/voice/ostatnie-miejsce-pl.mp4 (oryginalne polskie audio odzyskane z wcześniejszego pliku Biblioteki).
- Starsze angielskie scenariusze pozostają wyłącznie archiwum. Planowanie, pobieranie zadania, retry, generator i import dopuszczają tylko język pl. Brak pliku lektora oznacza blokadę, nie angielski fallback. Wygenerowanie polskiej narracji dla nowych historii nadal wymaga dostępnego syntezatora.
- Pilotaż: jedno zlecenie PL, kolejne wstrzymane do oceny. Cel 10/dzień nie jest bieżącym limitem. Nie udawaj produkcji ani publikacji.
- Renderer: tekstury w przestrzeni modelu dla bluzy, jeansów i powierzchni planu, zwiększona szczegółowość geometrii twarzy i włosów, łagodniejsze światło. To rozwinięcie istniejącego night.cpp, nie identyczna jakość grafiki Astro.
- Odcinek jest szkicem. Techniczny QC nie potwierdza wymowy, prawidłowej transkrypcji ani wyglądu. Napisy PL odtworzono z poprzedniego wideo, zgodność mowy wymaga jeszcze odsłuchu/transkrypcji. Zapis publikacji blokuje brak oceny voice_review, speech_match i visual_review. Żadne filmy nie zostały opublikowane.
- Test lokalny: 10 testów jednostkowych; pełny MP4 34 s 1080x1920, 30 fps, 1020 klatek, 22 segmenty napisów, 13 ujęć, technical_qc=pass.
