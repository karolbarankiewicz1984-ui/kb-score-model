# MultiModel — niezależny zegar awaryjny ABC (kandydat, nieaktywny)

- Cel: ograniczyć zależność od opóźnionego GitHub schedule. Cloudflare Cron Trigger uruchamia kontrolę o 08:43 Europe/Warsaw (06:43 UTC latem, 07:43 UTC zimą). Drugi slot nie wykonuje sieci. Dopuszczalne opóźnienie wyzwalacza to 20 min; nie wznawiamy w nocy ani kolejnego dnia. Istniejący cron ABC i ręczne wejście pozostają.
- Worker nie ma endpointu HTTP, R2 ani poświadczeń dostawców. Czyta kod main, historię ABC i dzienną rezerwację w publicznym GitHub. Jeśli kod ochrony nie jest wdrożony, istnieje aktywny run, dowolna próba dnia albo rezerwacja, nie wysyła żądania. Błędy odczytu są fail-closed. Tryb observe nie wymaga tokenu i tylko raportuje would_dispatch. Tryb dispatch wymaga osobnego fine-grained PAT Actions: read/write wyłącznie dla kb-score-model, bez Contents write; token zapisany jako Cloudflare secret ABC_DISPATCH_TOKEN. Nie używać sekretu prywatnego wydawcy.
- Każde żądanie zawiera expected_warsaw_day. ABC odrzuca złą datę przed przygotowaniem, przekazuje oczekiwany dzień do istniejącej atomowej rezerwacji i ponownie sprawdza datę przed kolektorem. Konkurencja z GitHub cron jest rozstrzygana przez istniejący mm-paid-forecast-YYYY-MM-DD, a OddsPapi zachowuje własną rezerwację. Nie ponawiać niepewnego POST. Nawet przy równoczesnych żądaniach finalna rezerwacja ma chronić płatną granicę; nie gwarantujemy dokładnie jednego technicznego runu. Nie usuwać tagów.
- GitHub nadal może opóźnić runner także po dispatch; zegar zewnętrzny nie gwarantuje godziny rzeczywistego startu ani dostępności kursów. Nie zastępuje walidacji i publikacji z PR #100.

## Kolejność i odbiór

1. Zaliczyć CI na aktualnym PR #100, prywatny preflight i pozostałe bramki MULTIMODEL_SPLIT_DESIGN.md. Nie aktywować Worker wcześniej; aktualny main nie chroni kolekcji.
2. Sprawdzić dostępność Cloudflare Workers Free i wolnych Cron Trigger w ramach bieżącego planu; nie zwiększać planu ani budżetu. Utworzyć osobny Worker z katalogu ops/abc-watchdog, bez publicznych routes i bez workers.dev. Domyślna konfiguracja ABC_WATCHDOG_MODE=off. Nie uruchamiać deploymentu w ramach CI.
3. Po wdrożeniu chronionego ABC na main ustawić observe. Weryfikować logi na rzeczywistej dacie (w tym czas wykonania i limity Free), sprawdzić, że nie ma żadnego POST. Jeśli cron GitHub zadziałał, oczekiwany status existing_today_run / existing_active_run / paid_attempt_reserved. Jeśli nie, oczekiwany would_dispatch.
4. Dopiero po odbiorze P0, kontroli budżetu i potwierdzonym observe zapisać osobny token o ograniczonym dostępie i ustawić dispatch. W normalnej dobie sprawdzić run ABC, jedną rezerwację forecast i jedną odds, brak ponowień, aktualne kursy i zapis R2. Nie uruchamiać sztucznej dodatkowej kolekcji. W razie niepewnego dispatch sprawdzić historię ręcznie, nie powtarzać żądania.
5. Rollback: off i usunąć oba Cron Trigger (bez naruszania istniejącego harmonogramu), odwołać token jeżeli zegar zostaje usunięty. Zachować rezerwacje i poprzednie R2.

Test lokalny: node --test ops/abc-watchdog/worker.test.mjs. Testy nie wywołują GitHub, dostawców ani R2; CI tylko offline.
