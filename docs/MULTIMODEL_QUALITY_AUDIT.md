# MM-06 / MM-07 — audyt jakości offline

Kod analityczny korzysta z istniejących zamrożeń i niezmienionych resolverów silnika.
Nie uruchamia dostawców, nie publikuje R2 i nie zmienia `v2_score`, TOP ani parametrów.
Wyniki zawierają dane badawcze — przechowuj je prywatnie, poza publicznym repo.

## Odtworzenie

Potrzebne są czyste checkouty silnika i zamrożonej historii, istniejące pliki wyników
oraz archiwa kursów. W badaniu 04.12.2026 użyto silnika
`aff5610842803417f6823f0d08bfd3e62eca06bf`, archiwum
`bc77240ba97481b278cf4e793c9e012b98bd6b64`, wyników ze split-audit
`15816509777` i `PRICED_SHADOW_SETTLEMENT.json` z `15775936258`.
Daty i identyfikatory bieżącego badania podaje rejestr. Nie pobieraj nowych danych sportowych.

```bash
PYTHONPATH=/path/to/reviewed-engine python tools/mm_quality_replay.py \
  --archive-dir /path/to/frozen-checkout \
  --engine-sha aff5610842803417f6823f0d08bfd3e62eca06bf \
  --archive-sha bc77240ba97481b278cf4e793c9e012b98bd6b64 \
  --history /path/to/settlement_verified_results.json \
  --events /path/to/settlement_verified_events.json \
  --as-of 2026-12-04T07:01:42Z --out /private/replay.json

python -m github_models.quality_audit --replay /private/replay.json \
  --odds-dir /private/odds-archives \
  --priced-shadow /private/PRICED_SHADOW_SETTLEMENT.json \
  --holdout-start 2026-12-05T00:00:00+01:00 --out /private/QUALITY_AUDIT.json
```

Replay blokuje połączenia socket, sprawdza SHA i czystość checkoutów. Używa
`abc_settlement.audit`, `shadow_audit.settle_one` i `matching_outcomes` bez podmiany
reguł. Dowód wiersza zawiera źródłowy identyfikator wyniku, hash rekordu, czas
publikacji, czas zamrożenia, archiwum i dokładną tożsamość rynku. Wyniki nie są
dopisywane do wejścia historycznej prognozy. Pełnej dostępności wszystkich cech
treningowych w chwili dawnych prognoz nie da się potwierdzić z samych zamrożeń.

## Miary i porównania

- `summary`: opis każdej populacji, bez rankingu modeli na różnych próbach.
- `slices`: model, rynek, liga, rynek × liga, strona/linia, przedział p, rynek × p,
  kurs i dzień kickoff; liczba pozycji i różnych fixture, trafność, Brier,
  Log Loss, średnie p i luka p minus trafność. To dane do tabel, trendów i krzywych kalibracji.
- `ci95`: 400 deterministycznych replik bootstrap całymi fixture, percentyle 2,5/97,5.
  Wszystkie linie i strony jednego spotkania są losowane wspólnie. Nie koryguje to
  zależności między spotkaniami tej samej drużyny ani wielokrotnych porównań.
  Przy <20 fixture etykieta `insufficient_sample`, przy <2 brak przedziału.
- `simulated_roi`: jedna jednostka na każdą dokładnie dopasowaną pozycję,
  `price * hit - 1`; przed podatkiem/opłatami. Osobny mianownik `priced_positions`
  i `priced_fixtures`. Nie jest to realizowalny portfel ani oficjalna wypłata.
  Brak ceny to null. Kurs musi dotyczyć tego samego freeze, p i tożsamości,
  pochodzić po freeze i przed kickoff, mieć ID rynku/wyboru i cenę ≥1,20.
  Pierwsza cena jest wybierana po czasie, sprzeczne ceny z tej samej chwili są blokowane.
- A/B/C są progami 70/75/80%, nie trzema niezależnymi silnikami.
  `paired_comparisons` używa przecięcia fixture/rynek/strona/linia/freeze.
  SHADOW ma BTTS/handicap, więc brak wspólnego rynku z ABC jest jawny.
- `engine_comparison` porównuje Elo i Dixon–Coles na identycznych prognozach
  zaakceptowanych przez A. Przedział różnicy jest sparowany po fixture. To próba
  wyselekcjonowana przez filtr zgodności, nie cała przestrzeń prognoz modeli.
- SHADOW przechowuje obie strony. Łączna trafność 50% i średnie p=50% są
  strukturalne. Do jakości służą Brier/Log Loss i przekroje rynku/p, nie ten licznik.
- Faule to HF+AF, kartki to HY+AY źródła football-data. Wynik statystyczny nie
  dowodzi zgodności z rozliczeniami Superbet. Te kategorie nie otrzymują ROI.
- Obecny zatwierdzony filtr ABC jest odtwarzany na dawnych p. Archiwum nie
  dowodzi, że każda dana linia była wówczas zaakceptowana przez ówczesną wersję
  filtra (np. double chance dodano później). Raport jest diagnostyką retrospektywną,
  nie certyfikatem prospektywnej skuteczności historycznych rekomendacji.

Kwarantanna rozróżnia brak identyfikatorów od sprzecznej tożsamości/terminu,
sprzecznych wyników i różnych p dla tego samego freeze. Kilka natywnych ID
przypisanych do tego samego wyniku źródłowego jest wyłączanych z próby. Powtórzone snapshoty nie
powiększają próby. Wybór najwcześniejszej prognozy opiera się na czasie UTC.
Brak wyniku pozostaje nierozstrzygnięty, nie jest porażką.

Potwierdzony błąd benchmarku rynkowego: `oddspapi_market.normalize_snapshot`
w używanym adapterze `db83245f` normalizuje wszystkie kompletne zestawy cen do
sumy 1. Zdarzenia 1X/X2/12 nakładają się, a ich prawidłowe prawdopodobieństwa
sumują się do 2. W 25 archiwach wszystkie 601 pełnych zestawów DC miały sumę 1.
Takich wartości nie wolno używać jako `p_market`, dowodu rozbieżności lub danych
do mieszanki 50/50. Nowy audyt blokuje ten benchmark i raportuje liczbę przypadków,
zachowując prawdziwą cenę do symulacji ROI. Nie przelicza dawnych ofert ani nie
podmienia ich na arbitralne `2*p`. Produkcyjny adapter i jego pin pozostają
niezmienione; korekta źródłowej matematyki wymaga osobnego zatwierdzenia zgodnie
z ograniczeniem użytkownika. Nie używać istniejących agregatów market-blend do
wyboru kalibratora przed usunięciem tego problemu.

## MM-07 i ochrona holdoutu

Historyczny podział 60/20/20 **dni** kickoff zachowuje całe spotkania w jednej
części, lecz jest tylko próbą techniczną. Wszystkie wyniki zostały już obejrzane.
Znaczniki publikacji w dzisiejszym zrzucie nie dowodzą historycznej dostępności
etykiet treningowych. Nie wolno wykorzystać tego podziału jako niezależnej walidacji.

Nowa granica holdoutu musi nastąpić po odczycie danych. Manifest wyklucza wszystkie
już obejrzane fixture, również kwarantannę. `holdout_eligible` wymaga nowego ID,
zamrożenia po granicy, kickoff po freeze, braku overlap z treningiem i 48 godzin
od publikacji ostatniego użytego wyniku treningowego do prognozy. Przed eksperymentem
utrwalić manifest, SHA danych treningowych, cech, kalibratora i listę hipotez.
Jedna końcowa ocena zamkniętego testu; po jej obejrzeniu kolejne dostrajanie wymaga
nowego holdoutu. W tej zmianie niczego nie dopasowano ani nie oceniono na przyszłym holdoucie.

## Eksperymentalna ocena 0–100

Przyczyna pustej oceny jest jawna w `abc_filter.py` i `abc_filter_policy.json`
silnika: `not_computed`, oczekiwanie na zweryfikowane cechy. Kandydaci nie mają
wyliczonego `v2_score`; `panel_links.py` ustawia `quality_score=None` i blokuje TOP.
To brak zaimplementowanej i zatwierdzonej definicji, nie błąd transportu R2.

Propozycja v0, **arbitralna i niezwalidowana**, odseparowana od produkcji:

`100 × min(1, N/100) × [0.35×(1−Brier_history) + 0.15×p + 0.20×completeness + 0.15×agreement + 0.15×stability]`

N oznacza różne spotkania historyczne dla tej samej rodziny rynku i modelu.
Brier i wszystkie komponenty historyczne muszą pochodzić wyłącznie z dozwolonego
treningu sprzed prognozy. `completeness` to udział wymaganych i terminowych cech
(tożsamość, źródło, historia, czas); `agreement` = `1 − max(p_model) + min(p_model)`
na identycznym rynku, przy jednym modelu brak komponentu; `stability` =
`max(0, 1 − (max(Brier_window) − min(Brier_window)))` na niepokrywających się
oknach treningowych, każde z ≥20 fixture. Brak któregokolwiek komponentu lub
N<20 daje null. Brak danych nie jest zastępowany zerem. Przygotowanie tych cech
na przyszłych prognozach i walidacja definicji wymagają oddzielnego eksperymentu.

`experimental_score` sprawdza zakresy, N i chronologię, zwraca składowe oraz
`top_eligible=false`. Nie nazywamy wyniku skalibrowanym prawdopodobieństwem ani
nie używamy go do selekcji zakładów. Próg 67/100 nie zostaje włączony.

## Testy i granica wdrożenia

```bash
python -m unittest discover -s tests -p 'test_multimodel_quality*.py' -v
python -m unittest discover -s tests -p 'test_multimodel_panel_*.py' -v
MM_QUALITY_EVIDENCE=/private/evidence python -m unittest discover -s tests -p 'test_multimodel_quality_real.py' -v
```

Istniejące CI eksportu wykonuje testy syntetyczne. Testy rzeczywiste wymagają
lokalnych źródeł i bez nich są jawnie pomijane. Nie wysyłamy prywatnych danych do CI.
Nie zmieniono kontraktu dziewięciu sekcji publikatora. Gotowe JSON są materiałem
do prezentacji; podłączenie prywatnego audytu do ekranu PWA wymaga osobnego
zweryfikowanego importu i przeglądu. Ta zmiana nie wdraża Watchdoga ani aplikacji.

## Odbiór PR #103 — niezależna weryfikacja i ekran aplikacji

`tools/mm_quality_verify.py` nie importuje kodu audytowanego. Odtwarza trafienie
z wyniku/statystyki, liczy wszystkie podsumowania i przekroje arytmetyką Decimal
(40 cyfr), weryfikuje przecięcia modeli i osobno przedziały głównych miar przez
losowanie całych meczów oraz liczenie na pełnych wierszach. Tolerancja 1e-12.
Nie traktuje powtórzonych linii jako niezależnych spotkań. Reprodukcja silnika
na tych samych przypiętych źródłach ma identyczny SHA-256 replay.

```bash
python -m tools.mm_quality_verify --report /private/QUALITY_AUDIT.json --out /private/INDEPENDENT_REVIEW.json
```

W zakładce **Audyt** aplikacji przygotowano lokalny import pełnego
`QUALITY_AUDIT.json`: osobną bazę IndexedDB, walidację schematu/chronologii/
tożsamości i ponowne liczenie głównych miar. Błąd importu nie zastępuje
poprzednich danych. Wykres kalibracji, trend Brier, przedziały, przekroje oraz
szczegółowe rozliczenia nie korzystają z nowych żądań sieciowych. Tabela i trend
obejmują wybrany wariant; wykres kalibracji również wybrany rynek; liga i status
filtrują listę szczegółów. Wspólne próby prezentowane są oddzielnie od populacji
wariantów. JSON pozostaje prywatnym plikiem, nie częścią publicznego builda.

Import badawczy nie zmienia kontraktu dziewięciu sekcji publikatora ani
bieżącego pakietu R2. Jego data jest jawnie osobna. W tej iteracji nie wdrażano
PWA; budowa i testy nie stanowią dowodu działania w produkcji.

## Prospektywne zbieranie od 05.12 — zakres automatyzacji

`quality_holdout.py` czyta wyłącznie Git blobs istniejącego freeze i bazowego
archiwum `bc77240b`. W istniejącym `mm-split-audit.yml` przygotowano końcowy,
odizolowany etap zbierania oraz upload osobnego technicznego artefaktu
`multimodel-holdout-RUN-ATTEMPT-AUDITRUN-AUDITATTEMPT`. Nie ma nowego workflow,
harmonogramu, zapytania do dostawcy ani zapisu do frozen/R2. Kroki są
`continue-on-error`: brak materiału holdoutu nie blokuje codziennej publikacji.
Ich wynik musi być sprawdzony oddzielnie; zielony audyt nie dowodzi sukcesu kolektora.
Przechowywanie Actions: 90 dni; przed wygaśnięciem zachować artefakty prywatnie.

Wykluczenie obejmuje konserwatywnie **wszystkie 2165 ID z 57 kolejek bazowych**,
a nie tylko 1152 ID z wcześniejszych wybranych prognoz. Sprawdza też 2126
identyfikowalnych kombinacji ligi/drużyn/daty, żeby nowy ID nie uznał znanego meczu
za nowy. Może to zmniejszyć pierwszą próbę; to zamierzona ochrona. Brak native ID
jest blokadą. Freeze wszystkich sekcji i wierszy musi być spójny i >=05.12
00:00 Warszawa, a faktyczny odbiór przed kickoff. Opóźniony audyt nie dopisze
zakończonego meczu do próby. Prognoz nie odtwarza się retrospektywnie.

Atomowy zapis nie nadpisuje istniejącego receipt, konflikt zgłasza błąd;
`merge_receipts` wybiera pierwszy odebrany kompletny freeze całego meczu,
deduplikuje powtórzenia i kwarantannuje konflikty/aliasy. Nie wybiera lepszego p
lub kursu, nie czyta etykiet. Te artefakty są **pulą zarezerwowanych prognoz**,
a nie zatwierdzonym holdoutem. `independent_validation_ready=false` dopóki brak
potwierdzonej wersji cech, hipotez, planu pojedynczej końcowej oceny, historii
treningu i 48h embargo. Nie oznaczać automatycznie tych meczów jako zaliczonych
ani używać wyników do dostrajania. Aktualna zmiana przygotowuje automat; nie
aktywuje go przed scaleniem i nie dowodzi żadnego przyszłego cyklu.

## Komponenty Quality Score

`quality_features.py` sprawdza dowody czasowe cech, wspólny rynek i wariant,
powtórzone selekcje, identyfikatory źródłowych wyników, wykluczenie celu z treningu,
48h embargo etykiet oraz trzy rozłączne okna całych dat po minimum 20 meczów.
Zgodność wymaga co najmniej dwóch rzeczywiście zapisanych p; jeden model to
brak komponentu. Stability nie korzysta z holdoutu. Wagi v0 pozostają arbitralną
hipotezą, a score zawsze `experimental_unvalidated` i TOP=false.

W dowodach z 04.12 wszystkie etykiety źródłowe opublikowano podczas odczytu
04.12. Zatem 0/14159 rozliczonych wierszy ma udowodnione 48h embargo wobec
freeze 04.12 06:50:42 UTC. Nie wolno z tego wnioskować, że wyniki były wówczas
nieznane — brakuje wcześniejszych dowodów dostępności. Nie wyliczono fikcyjnego
historycznego score ani nie użyto tych danych do promocji TOP.

## Odbiór i przygotowanie wydania — 05.12.2026

Kolektor receipt jest wykonywany po sprawdzeniu handoff i niezmiennych plików,
**przed** instalacją zależności i replayem. Zapis artefaktu nie zależy od sukcesu
późniejszego audytu. Nadal wymaga rzeczywistego czasu odbioru przed kickoffem;
nie wolno uruchomić starego freeze z podmienionym zegarem. Zarejestrowany początek
pozostaje 05.12.2026 00:00 Europe/Warsaw. Pierwszy rzeczywisty dowód może powstać
dopiero po instalacji kolektora i normalnym udanym źródłowym cyklu.

`quality_progress` dodatkowo wymaga daty utworzenia artefaktu GitHub przed meczem,
sprawdzonego workflow na main, zgodnych źródłowych run/attempt i SHA-256 ZIP.
Późne publikacje są odrzucone, ponowienia nie zwiększają liczby meczów. Każdy
receipt zachowuje prawdopodobieństwa źródłowe i rzeczywistą datę odbioru cech;
nie poświadcza dostępności danych treningowych ani kompletności przed freeze.
Licznik obejmuje ostatnie 100 runów i retencję 90 dni; przed dłuższym eksperymentem
potrzebny będzie odbiór trwałego archiwum dowodów. `independent_settled_fixtures=0`,
`independent_validation_ready=false`, `score=null` i TOP=false są nadal wymagane.

### Prywatne automatyczne dostarczanie MM-06

Istniejący prywatny publikator może uruchomić `tools.panel_quality_prepare` po
zbudowaniu zwykłego pakietu. Narzędzie czyta tylko istniejące artefakty GitHub i
przypięte repozytoria: engine `aff5610842803417f6823f0d08bfd3e62eca06bf`, archiwum
sprzed holdoutu `bc77240ba97481b278cf4e793c9e012b98bd6b64`. Pobiera do 35 ostatnich
zweryfikowanych archiwów kursowych opublikowanych przed cutoffem raportu.
Nie uruchamia dostawców ani nie pobiera nowych wyników sportowych. Wyniki bierze
z dokładnego źródła już zweryfikowanego pakietu. Raport nie zawiera prognoz
przyszłego holdoutu: wszystkie analizowane freeze pochodzą z zamkniętego baseline.
Kontynuacja starej rejestracji nie przesuwa daty holdoutu po obejrzeniu wyników.

`panel_quality_attach` wiąże hash wyników i każdą rozliczoną pozycję z surowym
źródłem pakietu, następnie niezależnie przelicza rozliczenia i metryki. Raport,
wynik kontroli oraz postęp receipt trafiają do opcjonalnego `AUDIT.mm06`.
Pozostaje dziewięć sekcji, ten sam klucz `multimodel/latest.zip`, obecny prywatny
Access endpoint i niezmienione osiem pozostałych payloadów. Nie powstaje publiczny
artefakt MM-06 ani nowy token. Stary importer pomija dodatkowy klucz; nowy pokazuje
raport automatycznie po zwykłej synchronizacji. JSON import pozostaje opcjonalny.
Raport historyczny i postęp odbioru mają własne widoczne daty.

Enrichment jest opcjonalny, ma limit 10 minut i zastępuje plik tymczasowy dopiero
po pełnej walidacji. Błąd zachowuje podstawowy pakiet. Brak lub starszy raport w
kolejnej migawce zachowuje ostatni lokalny audyt. Błąd warunkowego zapisu R2 nadal
zachowuje poprzedni obiekt. Nie zmieniono kontroli dnia Warszawy, 48 h audytu,
ETag ani konfliktu przy tym samym cutoff. **Pierwszego wzbogacenia nie wolno
wymusić na już opublikowanych identycznych cutoffach**; czeka ono na następny
normalny kompletny cykl. Udany test offline nie oznacza zapisu R2.

### Oddzielny odbiór PR #104 i aktualizacji pinu matematycznego

Bieżący kolektor używa `f9aa94343efff7911fddcf5957b31884e150fc31`, a nocny audyt
używa `db83245f2504c1d3b11159bb049d3199a0e9d820`. Te piny nie są tożsame.
Różnica f9aa→db obejmuje wyłącznie replay diagnostyczny, jego test i CI; pliki
kolekcji, integracji i normalizacji są identyczne. PR #105 naprawia czas replayu
bez poprawek 1X/X2/12. Jego pin dotyczy tylko audytu, nie płatnej kolekcji.

Procedura po **odrębnym zatwierdzeniu matematyki PR #104**:

1. Ponownie odczytać bieżące piny i przejrzeć pełną różnicę do wspólnego,
   niezmiennego commitu zawierającego zatwierdzone #104 oraz, jeśli scalony, #105.
   Nie przypinać ruchomej gałęzi. Zachować źródłowe ZIP-y, ceny i frozen Git.
2. Sprawdzić CI tego dokładnego commitu, 601 zestawów, niezmienione ceny i 22 955
   pozycji rynków rozłącznych. Agregaty sprzed i po liczyć osobno; 234 pozycji
   agreement nie przedstawiać jako poprawy na dawnej próbie jednej pozycji.
3. W osobnym PR przestawić produkcyjny pin `oddspapi-daily.yml`. Zmiana matematyki
   nie jest częścią obecnego wydania. Nie uruchamiać dispatch/rerun dostawcy.
   Wprowadzić zmianę między normalnymi cyklami, przy pustej kolejce płatnej i
   potwierdzonych bramkach/budżecie według `MULTIMODEL_SPLIT_DESIGN.md`.
4. W następnym zwykłym cyklu zweryfikować nowy commit, sumę p dla kompletnych DC
   równą 2 w tolerancji zaokrągleń, ceny i freeze, dokładną próbę źródła oraz
   aktualny preflight. Oryginalnych historycznych artefaktów nie przeliczać w miejscu.
5. W razie problemu cofnąć wyłącznie pin na następny normalny cykl. Nie usuwać
   dziennych rezerwacji i nie ponawiać płatnego zadania. Zachować ostatnią poprawną R2.

### Ograniczenia odbioru produkcyjnego

Wydanie wymaga aktualnych źródeł, zielonego CI dokładnych pinów i prywatnego
`publish=false`. Sama zmiana kodu kolektora nie wymaga przebudowy aplikacji, więc
po odbiorze może zacząć zbierać dowody w najbliższym normalnym cyklu. Widok PWA
wymaga osobnego wdrożenia istniejącego builda na obecną aplikację, bez zmian
Workera dostępowego. Dopiero rzeczywisty warunkowy zapis i kontrola dat w PWA
potwierdzają wdrożenie dostarczania raportu. Nowych wag, progów, TOP ani Watchdoga
nie obejmuje żaden z tych etapów.
