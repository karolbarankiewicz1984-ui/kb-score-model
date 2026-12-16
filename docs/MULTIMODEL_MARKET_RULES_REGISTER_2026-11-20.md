# MultiModel V2 — rejestr zasad rynków i plan ich rozliczania

## 16.12.2026 — P0 awaria środowiska ABC i zabezpieczenie łańcucha PDF

[Run 49865452403](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/49865452403) 16.12 18:57 CET: `Install isolated dependencies` zakończony exit 100, Ubuntu 26.04, `packages.microsoft.com/ubuntu/26.04/prod ... 403 Forbidden`. Rezerwacja doby i PitchAPI pominięte — brak dodatkowego płatnego wywołania w tym runie. [PR #112](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/112), merge `edf29d19e8a33c340c947b2a7098365bc3525761`. ABC, split audit, OddsPapi daily/audit, niezależny PDF, A5 i CI przypięto do Ubuntu 24.04; użycie obecnych czcionek DejaVu/Poppler, w razie braku instalacja wyłącznie z podpisanych repozytoriów dystrybucji Ubuntu, bez wyłączania kontroli podpisów. Zależności PDF w OddsPapi daily przesunięto przed rezerwację płatnej próby, zachowując ponowną kontrolę okna i claim. Zmieniono tylko infrastrukturę oraz test kolejności; algorytmy, filtry, limity, modele, tokeny, harmonogramy i produkcyjne piny bez zmian. Lokalna walidacja YAML/bash PASS. [CI 49868998222](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/49868998222) SUCCESS obu jobów: `abc-dependencies` job 153673828029 — faktyczna instalacja wymagań na ubuntu-24.04 i ABC_ENVIRONMENT_PDF_PASS (polskie czcionki); `current-cycle` job 153673829319 — testy guardów i odtworzenie realnych archiwalnych źródeł/R2-less PDF. Brak ręcznego dodatkowego uruchomienia kolekcji. Zmiana pliku oddspapi-audit wyzwala jego istniejący push (historyczny audyt, niezależny od provider calls); nie jest nowym pełnym cyklem. Odbiór pierwszego naturalnego pełnego cyklu ABC / OddsPapi / split / publisher po #112 nadal wymagany; liczenie trzech kompletnych nowych cykli nie rozpoczyna się od testu CI. Nie ponawiać runu starej rewizji ani nie zmieniać stawek, progów, kluczy czy budżetów. Watchdog pozostaje observe-only do odrębnego odbioru.

## 04.12.2026 — odbiór #103, kandydat korekty DC, holdout i ekran MM-06

**Przegląd stanu wejściowego.** Przejrzano #103 na `8b1164354b2ef139196b615f94ddcf7e3001040f`;
oba CI były SUCCESS: `47313567248` (job `144974768212`) oraz
`47313567255` (job `144974768118`). Dotychczasowy CI nie wykonywał prywatnych
testów rzeczywistych, tylko jawnie je pomijał. Nie traktowano zielonego CI jako
dowodu reprodukcji danych. Przegląd i niezależne obliczenia wykonano w tej samej
sesji przez inny tor obliczeniowy, nie przez drugiego recenzenta ani formalne
zatwierdzenie GitHub. Nie scalano ani nie wdrażano żadnej zmiany.

**Niezależna weryfikacja jakości.** Nowy `tools/mm_quality_verify.py` nie importuje
kodów obliczeń audytu. Zweryfikował wszystkie **14 159 trafień/rozliczeń**, na
podstawie rzeczywistych wyników/statystyk i reguły rynku, **795 różnych meczów**,
**782 tabele miar** (4 podsumowania, 764 przekroje, 12 stron porównań sparowanych,
2 silniki), w arytmetyce Decimal o precyzji 40 cyfr. Brak różnic >1e-12 dla
trafności, Brier, Log Loss, ROI i liczebności. Sprawdzono także cztery zestawy
95% CI głównych miar niezależnym losowaniem całych meczów i liczeniem na pełnych
wierszach. Nie mylić tego z zewnętrznym potwierdzeniem wypłaty Superbet lub
brakiem historycznego leakage treningu — te ograniczenia pozostają.

Ponowny rzeczywisty replay **46 archiwów / 131 766 wierszy** na tych samych
przypiętych checkoutach daje identyczny SHA-256
`da5344af99d05fc25d8c3f941452c79e6067f0a6d4e43237a1d7df1ef990c2e0`.
Ponowne wygenerowanie całego QUALITY_AUDIT daje identyczny hash
`487d2f4cc28408039669a160ce393fb44c147ab9956d84591f3d412d01a9cb8d`.
Oryginalnych źródeł nie nadpisano; nowe pliki mają osobne nazwy.
Wyniki tabeli z poprzedniej sekcji pozostają aktualne, nie są nowym cyklem danych.

**Korekta adaptera — osobny [PR #104](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/104).**
Gałąź `fix/oddspapi-double-chance` do `codex/oddspapi-odds-layer`, commit
`92c007ca965fcbde5a0242892c4917c18c7c19ed`, baza produkcyjnego adaptera `db83245f`.
Kandydat przyjmuje jawne założenie proporcjonalnej marży i dla pełnego zestawu
wyznacza `2*(1/odds)/sum(1/odds)`. To suma 2 dla nakładających się zdarzeń,
z kontrolą wynikających prawdopodobieństw 1/X/2, pełnej tożsamości,
braku player-prop i spójnego bukmachera/okresu. Niespójnych cen nie obcina:
zwraca brak benchmarku. Matematyka i zaokrąglenia rynków rozłącznych pozostają
identyczne. Nie zmieniono produkcyjnego pinu ani wag/progów modeli.

**601/601** wcześniej zweryfikowanych pełnych zestawów przetestowano przez
rzeczywistą funkcję normalizacji snapshotu. Wszystkie są spójne po korekcie;
nie było rzeczywistego zestawu wymagającego blokady (blokady testowano syntetycznie).
Z 25 oryginalnych ZIP-ów odczytano 24 overlaye; artefakt `14183989728` nie ma
overlayu i jest jawnie wykazany. 2212 wierszy DC otrzymało skorygowany benchmark
w **pochodnych plikach badawczych**, 22 955 pozostałych porównań nie zmieniło się.
Sprawdzono CRC/hash ZIP, dokładne powiązanie ceny/ID/czasu z collection.json;
sieć Pythona w narzędziu `tools/dc_archive_review.py` jest zablokowana.

Przed/po użyto identycznych archiwów, wyników z 04.12 i cutoff 07:01:42 UTC,
oryginalnego kodu replay/settlement adaptera: 21 295 kwalifikujących się zapisów,
4379 unikalnych wyborów, **3381 rozliczonych / 173 mecze**. To inny zakres niż
produkcyjny raport z 03.12 (3053/159); nie wolno mieszać tych dwóch cutoffów.

| Wspólna próba / miara | Przed | Po |
|---|---:|---:|
| DC, mieszanka 50/50: pozycje / mecze | 255 / 111 | 255 / 111 |
| DC, mieszanka 50/50: Brier | 0,241674 | 0,216056 |
| DC, mieszanka 50/50: Log Loss | 0,676726 | 0,623163 |
| DC, mieszanka 50/50: ROI symulowane | −9,6157% | −9,6157% |
| Wszystkie rynki, 50/50: Brier | 0,205805 | 0,203872 |
| Wszystkie rynki, 50/50: Log Loss | 0,597983 | 0,593943 |
| Filtr zgodności DC: pozycje / mecze | 1 / 1 | 234 / 110 |

`model_only`, statusy i unia rozliczonych ID są identyczne. Ogólne model-only:
Brier 0,204864, Log Loss 0,596449, ROI −10,3780%. Zmiana filtra zgodności oznacza
**zmianę populacji**, nie sparowany dowód poprawy prognoz. Poprawa mieszanki
usuwa błąd benchmarku; nie uzasadnia strojenia produkcji na tej retrospektywnej
próbie. Pełne raporty przed/po i manifest źródeł zachowano prywatnie.
Lokalne testy adaptera: **36 PASS** (28 dotychczasowych + 4 archiwalnego DC +
4 nowych). [CI #104 `47369879421`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/47369879421)
SUCCESS na dokładnym powyższym SHA; GitHub potwierdził mergeable=true.
PR pozostaje niescalony, wdrożenie matematyki wymaga odrębnego zatwierdzenia.

**Przygotowany automat przyszłych danych.** `quality_holdout.py` czyta tylko
zamrożone Git blobs. W istniejącym `mm-split-audit.yml` przygotowano pomocniczy
kolektor i osobny artefakt po normalnym audycie. Brak nowego workflow, harmonogramu,
API, modyfikacji historycznego freeze lub R2. Awaria pomocniczych kroków nie
blokuje dotychczasowego audytu/publikacji; ich stan trzeba odczytywać oddzielnie.
Granica: **05.12.2026 00:00 Warszawa**; odbiór musi nastąpić przed kickoff,
wszystkie czasy freeze są zgodne, bez etykiet w wejściu. Konserwatywnie wykluczono
wszystkie **2165 ID z 57 kolejek** bazowego `bc77240b`, a nie tylko wcześniej
analizowane 1152 ID; dodatkowo kontrola 2126 tożsamości liga/drużyny/data.
Powtórne runy/próby nie zwiększają liczby meczów, konflikty źródła/tożsamości
trafiają do blokady; atomowy zapis nie nadpisuje receipt. Retencja artefaktów 90 dni.

To przygotowanie **puli przyszłych prognoz**, nie zaliczony holdout. Nie ma jeszcze
dowodu historii treningu, 48h embargo, zamknięcia cech/hipotez i planu jednej
końcowej oceny. Wszystkie flagi walidacji/kalibracji pozostają false, niezależnie
rozliczonych meczów holdoutu nadal **0**. Automat nie został aktywowany — oczekuje
na odbiór PR #103; istniejący normalny freeze nadal zapisuje prognozy.

**Integracja MM-06 w aplikacji.** Przygotowano ekran Audyt: lokalny import pełnego
prywatnego JSON, oddzielną pamięć IndexedDB, walidację, ponowne liczenie głównych
miar, 2 wykresy (kalibracja z CI i dzienny Brier), przekroje rynku/ligi/linii/p/kursu,
porównania na wspólnej próbie i stronicowane szczegóły wszystkich rozliczeń.
Widać p, wynik, cenę, freeze, datę wyniku, ID i hash dowodu. Data raportu jest
oddzielona od bieżącego cyklu. Brak zmiany dziewięciu sekcji publikatora i pinu
prywatnego repo; JSON nie trafia do publicznego builda. Import 20 801 wierszy i
764 przekrojów przeszedł na rzeczywistym pliku. React wyrenderował obydwa wykresy
i szczegóły bez ostrzeżeń; TypeScript/Vite build PASS. Nie wykonano wdrożenia PWA,
przeglądu wizualnego w przeglądarce ani zapisu R2 — test offline nie oznacza produkcji.

**Quality Score.** `quality_features.py` przygotowuje składniki z dowodami czasu:
Brier na treningu tego samego rynku/wariantu, kompletność jawnie wymaganych cech,
zgodność co najmniej dwóch p, stabilność w 3 rozłącznych oknach dat (każde >=20
meczów), unikalność selekcji i źródłowych wyników, wykluczenie celu i 48h embargo.
Testy potwierdzają formułę, monotoniczność i blokady. W rzeczywistych danych
**0/14 159** etykiet ma udowodnione 48h embargo przed freeze 04.12 06:50:42 UTC:
wszystkie znaczniki odczytu źródła są z 04.12. Nie znaczy to, że historyczne wyniki
były nieznane, tylko że obecny zrzut nie dowodzi wcześniejszej dostępności.
Score produkcyjny nadal null, TOP=false, żadnego pozornego historycznego score.

**Lokalna walidacja rozszerzenia #103.** 40/40 testów jakości PASS bez pominięć,
w tym 3 integracyjne na rzeczywistych plikach. 51/51 regresji selektora, publikacji,
rezerwacji, handoff i rozdzielenia cyklu PASS. Testy PWA (6 plików) PASS; nowy
moduł obejmuje 3 scenariusze syntetyczne i 1 rzeczywisty. Render React na realnym
raporcie oraz syntetyczny render używany w CI PASS, bez ostrzeżeń; TypeScript/Vite
PASS, actionlint trzech zmienionych workflow PASS. Wyniki CI dokładnego commitu kodu są zapisane poniżej.

**Końcowe CI i identyfikatory.** Kod rozszerzenia #103:
`bcb249b844a13cbf2d5b75d1e873c8a06e43be72`. Wszystkie trzy CI SUCCESS:
- `47370435403`, job `145171544365`: 16/16 regresji panelu; 40 testów jakości,
  37 PASS i 3 rzeczywiste jawnie skipped (lokalnie 40/40 bez pominięć).
- `47370435462`, job `145171543603`: 51/51 regresji cyklu i wydawcy PASS.
- `47370435452`, job `145171543415`: PWA 42 testy, 41 PASS i 1 realny skipped;
  9/9 testów prywatnego wydawcy, syntetyczny render dwóch wykresów i build PASS.
  Artefakty: `15858522664` multimodel-pwa-build (114228 B),
  `15857808032` multimodel-pwa-offline-verifier (67386 B). To build testowy, nie deploy.
Logi wszystkich jobów odczytano. #104 `47369879421`, job `145169578951`:
28+8 testów PASS; dokładny commit `92c007ca965fcbde5a0242892c4917c18c7c19ed`.
SHA-256 prywatnych dowodów:
- INDEPENDENT_REVIEW.json: `8278e4f7345b8ca67ceb8f81bd52f4c8f3eec7ed90314b1179729d921ec46564`;
- DC_REVIEW.json: `fd1993ab72b7f31e6881e5d9d9fefbc2f74687725bc86dbea1138cfe5b1d7845`;
- QUALITY_COMPONENT_REVIEW.json: `1da70fc8eedae139d26633ad872fd6b6d8a379cf7e7414169947d511b17f7f91`.
Czystość śledzonych plików obu przypiętych checkoutów silnika/frozen potwierdzona.

**Dalsze bramki.** Odebrać kod/CI #103 i osobno matematykę #104; nie zmieniać
produkcyjnego pinu automatycznie. Po ewentualnym wdrożeniu kolektora sprawdzić
rzeczywisty pierwszy receipt przed kickoff i trwałe zachowanie artefaktów.
Dopiero po potwierdzeniu lineage i zablokowaniu eksperymentu wyodrębnić niezależny
holdout. Żadna obecna metryka nie zatwierdza zmiany wag ani TOP. Zero dodatkowych
płatnych zapytań API, zwiększeń budżetu, uruchomień płatnych zadań i wdrożeń Watchdoga.

## 04.12.2026 — MM-06 / MM-07, rzeczywisty audyt jakości bez zmiany produkcji

**Zakres i stan.** Nowa gałąź `feat/mm-quality-audit` od `main`
`c34a0f04952888ac7876ed816079d639133c0477`. Odczytano rejestr, historię PR
#93–#102, kod filtrów/rozliczeń/panelu i istniejące artefakty. Zachowano zakończone
wdrożenie #100/#2. Nie wdrażano Watchdoga, nie zmieniano parametrów, harmonogramów,
bramek, źródłowych archiwów ani R2. Zero dodatkowych płatnych zapytań API.

**Dowody wejściowe.** Audyt kursowy [47197027858](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/47197027858),
próba 1, SUCCESS, artefakt `15775936258` z 03.12, SHA-256
`247e57f784c4a7692b195bf5b74a26db81f1ce69da7ebd25edd531ad7ea635cc`.
Ma 3053 wycenione rozliczenia ABC / 159 fixture i 668 SHADOW / 142 fixture.
Nowsze, pełne dane wynikowe pochodzą ze split-audit `47285926674`, artefakt
`15816509777`, SHA-256 `1b35aaad4cd7f031dd4a01546059e9fde79605a71f1c855fcb9c1dc3d124a5c6`.
Jego manifest wskazuje silnik `aff5610842803417f6823f0d08bfd3e62eca06bf`, archiwum
przed freeze `544df3476db4f26f5d25d22f64eeaf24421536c3`, po freeze
`bc77240ba97481b278cf4e793c9e012b98bd6b64`, cutoff audytu 04.12 08:01:42 Warsaw.
Pliki zawierają 43 114 wyników i 26 016 rekordów statystyk. Ich aktualny czas
publikacji oznacza odczyt 04.12, nie historyczny czas dostępności dla treningu.

**Kompletność bieżącego wejścia.** Forecast `47283976595`, próba 1, artefakt
`15817612518`, SHA-256 `b2f62709c23baebbb6277582904568cd9508cc9589126e82584548e609ad390a`.
510 fixture, brak missing/invalid/partial dates, 479 prognoz bazowych z 240 fixture,
6494 ocen rynków, 4696 kandydatur ABC (A 2148, B 1515, C 1033).
XGBoost jest niedostępny dla wszystkich 510; blokady Elo 271 i Dixon–Coles 270.
Rynki mają 1080 wpisów `team_mapping_unverified` i 208 `insufficient_verified_history`
(to wpisy przyczyn, nie tyle różnych spotkań). Kursy `47285926633`, artefakt
`15818225820`, SHA-256 `38e9751d8632fb40e9b43a237941ae4b757135a30db87ba8e04a3fd3507b6cde`.
Kolejka jest identyczna bajtowo z prognozą; SOURCE_CYCLE wskazuje dokładny run
`47283976595` i próbę 1. Hash kolejki `c112f9ea447c3ec145c71c79bda9ea5698af612ded59a4f25accc9e39bb0022c`.

**Nowy kod analityczny.** `tools/mm_quality_replay.py` korzysta z istniejących
`abc_settlement.audit`, `shadow_audit.settle_one` i `matching_outcomes` na czystych,
przypiętych checkoutach; sieć Pythona jest zablokowana. W 46 archiwach odtworzono
131 766 wierszy ABC/SHADOW. Kontrola identycznego zakresu 45 archiwów przed
dzisiejszym freeze potwierdziła pełny parytet podsumowań produkcyjnego ABC:
98 354 wiersze wejściowe, 16 199 po dotychczasowej deduplikacji, identyczne trafienia,
Brier i Log Loss. Dodatkowy dzisiejszy freeze dodaje tylko nierozliczone pozycje.

`github_models/quality_audit.py` zachowuje szczegółowe powiązanie prognoza → wynik
źródłowy → cena, hash dowodu, czasy, ligę, linię i model. Wybiera najwcześniejszy
freeze po czasie UTC, blokuje konflikty i nie traktuje braków jako porażek.
Wymaga dokładnego freeze/p/strony/linii i kursu ≥1,20; nie przypisuje późniejszej
ceny do wcześniejszej prognozy. Sprawdzono CRC, rozmiary i SHA-256 wszystkich
25 dostępnych ZIP-ów `oddspapi-daily` z 15.11–04.12. Pełny manifest tych 25 źródeł,
runów i hashy jest w prywatnym pakiecie dowodowym, nie w publicznym repo.

**Jakość danych po rygorystycznym filtrowaniu.** 543 wiersze bez zamrożonej
tożsamości i 3921 bez pełnych identyfikatorów natywnych wyłączono. Brak identyfikatora
oddzielono od rzeczywistej rozbieżności: 379 kluczy prognoz z 20 fixture trafiło do
kwarantanny z powodu różnej tożsamości/terminu w archiwach. Nie ustalono arbitralnie,
czy jest to przełożenie meczu czy błąd źródła. Dodatkowo wykryto **5 wyników
źródłowych przypisanych każdorazowo do dwóch różnych PitchAPI ID**. Wszystkie
186 powiązanych kluczy z 10 ID wyłączono, zamiast zawyżać niezależną próbę.
Ta kontrola zadziałała po pierwszym pomiarze; tabela niżej zawiera już korektę. 103 088 powtórzone snapshoty pominięto;
64 722 zmiany p między snapshotami odnotowano bez nadpisania pierwszej prognozy.
Wynik: 20 801 unikalnych wierszy, 14 159 settled, 5244 unresolved, 1398 pending;
795 różnych rozliczonych spotkań w całej unii. To szersza próba niż 159 fixture
z raportu wyłącznie wycenionych kursów — nie oznacza skoku próby produkcyjnego gate.

| Wariant | Pozycje rozliczone | Różne mecze | Trafność | Brier | Log Loss | Wycenione pozycje / mecze | ROI symulowane |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 5231 | 795 | 78,19% | 0,166100 | 0,510351 | 189 / 105 | −8,15% |
| B | 3485 | 778 | 81,43% | 0,148048 | 0,468518 | 91 / 76 | −2,38% |
| C | 2017 | 664 | 85,18% | 0,124516 | 0,411883 | 34 / 32 | −1,21% |
| SHADOW | 3426 | 571 | 50,00% | 0,178461 | 0,533184 | 518 / 110 | −13,88% |

To **różne populacje**, nie ranking przewagi modeli. A/B/C to zagnieżdżone filtry,
a SHADOW obejmuje inne rynki i obie strony (50% jest strukturalne). Przecięcia
identycznych fixture/rynku/strony/linii/freeze: A–B 3453, A–C 1998, B–C 1998;
ABC–SHADOW 0 wspólnych rynków. Elo/DC porównano osobno na tej samej próbie
zaakceptowanej przez A. Sparowane 95% CI różnicy Elo minus DC obejmuje 0:
Brier [−0,001246; 0,003189], Log Loss [−0,004749; 0,009660]. Brak dowodu do zmiany wag.

**Niepewność i błędy.** Gotowe 764 przekroje model/rynek/liga/linia/kurs/p/dzień,
w tym rynek×liga i rynek×p. 95% CI wyliczono przez 400 deterministycznych replik
bootstrap całymi fixture; <20 meczów oznacza próbę niewystarczającą. CI ROI:
A [−17,14%; +0,77%], B [−15,74%; +9,34%], C [−22,03%; +17,55%],
SHADOW [−22,62%; −3,74%]. Są to symulacje wszystkich dopasowanych pozycji przed
podatkiem/opłatami, nie portfel ani oficjalna wypłata. Hipotezy nadmiernej pewności:
A faule p minus trafność +3,33 pp (CI +0,01…+6,34 pp), C rożne +4,31 pp
(CI −0,15…+9,53 pp). Nie korygowano wielokrotnych porównań, więc nie zatwierdzają
kalibracji. Dla p≥0,8: A i B po 295 porażek/1998 pozycji, C 299/2017,
SHADOW 127/844; wspólnych porażek ABC nie sumować jako nowych meczów.
Pełne listy dowodowe i przekroje lig dostępne w lokalnym JSON. Braki mapowania,
statystyk i niepotwierdzone jednostki fauli/kartek są błędami/brakami źródłowymi,
oddzielonymi od nietrafionych prognoz na poprawnie rozliczonych danych.

**Potwierdzony błąd matematyczny benchmarku kursowego.** Adapter OddsPapi
`db83245f`, `oddspapi_market.normalize_snapshot`, normalizuje kompletne zestawy
do sumy 1 także dla nakładających się 1X/X2/12. Wszystkie **601 pełnych zestawów**
w archiwach mają sumę ≈1 zamiast 2. Zaniża to `market_no_vig_probability` i
zanieczyszcza historyczne testy zgodności oraz mieszanki 50/50. Nowy audyt
wyklucza ten benchmark, wykazuje liczbę przypadków, zachowuje ceny do ROI.
Nie zmieniono źródłowej matematyki produkcyjnej ani zapisanych ofert.
Korekta adaptera i ponowne przeliczenie jego badawczych agregatów wymagają
odrębnego zatwierdzenia zmiany produkcyjnej; nie korzystać z tych agregatów
do wyboru kalibratora. Prognozy Elo/DC i progi ABC nie są przyczyną tego błędu.

**MM-07.** Historyczny podział całymi dniami 60/20/20 daje 474/63/258 różnych
spotkań, bez overlap; jest wyłącznie próbą techniczną, bo wyniki już obejrzano.
Przygotowano manifest przyszłego holdoutu od **05.12.2026 00:00 Warsaw**,
wykluczający 1152 wcześniej obejrzane fixture, także kwarantannę.
`holdout_eligible` egzekwuje nowe ID, freeze po granicy, kickoff po freeze,
brak overlap treningu i 48h od publikacji ostatniej etykiety treningowej.
Wynik przyszłego holdoutu **0 niezależnie rozliczonych meczów**, brak dopasowania
kalibratora, `calibration_authorized=false`. Pełna historia cech treningowych
i prospektywna historia wersji filtra nie są udowodnione. Replay stosuje dzisiejszy
zatwierdzony filtr do zamrożonych p; nie dowodzi historycznego wydania wszystkich
rekomendacji (szczególnie double chance dodanego później).

**Quality Score.** `abc_filter.py` zwraca `v2_score="not_computed"`, polityka
czeka na zweryfikowane cechy, a `panel_links.py` jawnie ustawia `quality_score=None`.
To brak zatwierdzonej definicji, nie awaria R2. Przygotowano odizolowaną funkcję
eksperymentalną 0–100 uwzględniającą historyczny Brier, p, kompletność, zgodność,
stabilność i wsparcie N. Formuła, definicje komponentów i arbitralność wag są
opisane w [instrukcji](MULTIMODEL_QUALITY_AUDIT.md). Brak cechy, N<20 lub przeciek
czasowy daje null. Ocena nie jest p×100, nie obliczono jej pozornie na danych
z przyszłości, TOP nadal zablokowany.

**Testy i dostarczenie.** Lokalnie 24 testy jakości, 2 integracyjne na powyższych
rzeczywistych danych, 16 regresji panelu, 4 gotowości kalibracji, 11 reguł rynku.
Actionlint istniejącego rozszerzonego CI eksportu PASS. Testy obejmują duplikaty,
konflikty wyników/tożsamości, chronologię, NaN, błędne powiązanie kursów, różne linie,
brak cen, zachowanie danych wejściowych, zależność linii, wspólną próbę i embargo
holdoutu. Dane rzeczywiste pozostają poza repo; CI bez lokalnego materiału jawnie
pomija dwa testy integracyjne. Artefakty lokalne: `QUALITY_AUDIT.json`,
`AUDIT_DASHBOARD.json`, `HOLDOUT_PLAN.json`, wykres `QUALITY_CALIBRATION.png`.
Wykres wygenerowano i obejrzano. JSON jest gotowy do prezentacji graficznej i
opisowej; nie został podłączony do produkcyjnej PWA ani zapisany w R2.
MM-06 ukończone w zakresie audytu/danych do prezentacji; integracja ekranu PWA
pozostaje otwarta. MM-07 i walidacja Quality Score wymagają przyszłego holdoutu.
**PR i zweryfikowane CI.** [PR #103](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/103)
jest otwarty, niescalony, GitHub potwierdził brak konfliktu. Commity kodu
`9a2de63` i `129675924cf67144ac190816e619d4cab934ae9e`. Na dokładnym drugim SHA
[47312313191](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/47312313191),
job `144970482025`, SUCCESS: 16 regresji panelu i 24 testy jakości, dwa wymagające
lokalnych danych jawnie pominięte. [47312313136](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/47312313136),
job `144970483104`, SUCCESS: 51 testów selektora/publikacji/handoff/integracji
i istniejące testy zegara offline (bez wdrożenia). Pełne logi odczytano.
Lokalny końcowy zestaw jakości wykonał **26/26 bez pominięć**, w tym parytet
produkcyjnego audytu i kontrolę niepowielania jednego wyniku przez różne natywne ID.
Właściciel potwierdził wyzerowanie wykorzystania limitów; nie zwiększano budżetu
ani nie uruchamiano dostawców. SHA-256 końcowego `QUALITY_AUDIT.json`:
`487d2f4cc28408039669a160ce393fb44c147ab9956d84591f3d412d01a9cb8d`;
`HOLDOUT_PLAN.json`: `7a1fd5d47d57ec68af30b0b3c763930e4bc592cf1ae9a4238c0e2f75006f823e`.
Manifest utrwalono przed początkiem przyszłego okna; nie oznacza to wykonania
eksperymentu ani rozpoczęcia automatycznej oceny. Dalsza praca wymagająca decyzji
produkcyjnej: źródłowa korekta benchmarku DC. Dalsza praca zależna od danych:
niezależny holdout, historyczne wersje polityki selekcji i walidacja Quality Score.

**Ustalenie użytkownika:** 20.11.2026, Europe/Warsaw. Celem jest bezpieczne poszerzenie analiz fauli, kartek i handicapów bez zatrzymywania A/B/C i SHADOW. **Nie zmieniamy prawdopodobieństw, progów modeli ani wag**, dopóki kalibracja nie zostanie potwierdzona na prospektywnych wynikach.

## 09.12.2026 — synchronizacja wydania MM-06 i kontrola produkcji

- **Kandydat publiczny.** PR #103 na `8383a101f090058b0f5dbb8966b467578deb2f4e` jest otwarty i bez konfliktów. CI `47629086818` (przygotowanie panelu), `47629086838` (regresja panelu i audyt jakości) oraz `47629086853` (PWA) zakończyły się SUCCESS. Od wspólnego przodka publiczny `main` `6cea7caf` dołożył wyłącznie izolowane dane i raporty PitchAPI. Lokalne złożenie drzew zakończyło się bez konfliktu i dało kod oraz workflow identyczne z testowanym headem #103. Potwierdzono wcześniejsze scalenia #100, #101 i prywatnego #2 oraz produkcyjny odbiór #105 w `47627636918`. [PR #103](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/103)
- **Prywatny wydawca.** Commit `b12e80683befead61de046b4f742e5c502f76b02` wypchnięto do istniejącego PR #3. Publikator, strict preflight i CI przypięto do `8383a101`. Prywatny workflow publikacji jest bajtowo zgodny z publicznym szablonem po podstawieniu SHA. CI offline `48191443986`, job `147920010619`, SUCCESS dla kontroli pinu, testów prywatnych i testów selekcji/zapisu warunkowego z atrapami. PR nadal otwarty jako draft i bez konfliktów. [Prywatny PR #3](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/3) · [Prywatne CI](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/48191443986)
- **Testy lokalne.** 6/6 testów prywatnego wydawcy, 38/38 selektora, publikacji i cyklu, 16/16 kontraktów panelu, 48/51 testów jakości (3 scenariusze wymagają starszego archiwum referencyjnego), 44/45 testów PWA (1 scenariusz wymaga tego archiwum), render React i build TypeScript/Vite PASS. Odtworzony pakiet bazowy z 08.12 przeszedł rzeczywisty import parserem PWA: 6318 wierszy. Przy zegarze 09.12 PWA poprawnie oznaczyła prognozy i kursy jako wcześniejsze, a audyt jako mieszczący się w 48 h.
- **Źródła i strict preflight.** Najnowszy zakończony normalny cykl 08.12: ABC `48142829796`, OddsPapi `48145866019`, split ABC/SHADOW `48145864843`, rolling audit `48004677152`. ZIP-y prognoz `16207273978`, handoff `16208003972`, kursów `16208134362`, split audytu `16209570312` i rolling audytu `16143098032` przeszły kontrolę rozmiaru, CRC i SHA‑256. Powiązanie z próbą ABC nr 1 i kolejką 475 spotkań zweryfikował selektor. Po północy Warszawy strict preflight lokalnie na dokładnym pinie zatrzymał się na `no_current_warsaw_day_odds` przed utworzeniem ZIP i wzbogaceniem. Nie ma bieżącego kompletu. GitHub CLI otrzymał 403 na przekierowaniu do magazynu artefaktów; powtórzenie użyło bajtów pobranych przez konektor i zwykłych kontroli pochodzenia, integralności i świeżości. Odtworzenie bazowego pakietu według czasu faktycznej publikacji z 08.12 przeszło. Preflight `47299517867` zakończył się `PREFLIGHT_OK` 04.12 na pinie `a3fabc2`; strict workflow Actions jest ograniczony do prywatnego `main`, który nadal ma starszy pin. [Poprzedni preflight](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/47299517867)
- **MM-06 na danych rzeczywistych.** Historyczne wzbogacenie pakietu 08.12 z 26 zweryfikowanych archiwów kursowych i zamrożonej bazy sprzed holdoutu przeszło w 340 s. Niezależny weryfikator Decimal potwierdził 19 106 rozliczeń, 992 różne mecze, 802 tabele i 4 zestawy przedziałów ufności. Osiem pozostałych sekcji jest bajtowo identycznych. Parser PWA przyjął wzbogacony ZIP, zachował 6318 wierszy bieżącego obrazu i odczytał 20 743 wiersze raportu jakości. React wyrenderował oba wykresy na rzeczywistym raporcie. To test historyczny bez publikacji. Funkcja produkcyjna nadal oczekuje na wydanie.
- **Produkcja.** Log wydawcy `48172470885`, job `147853734761`, potwierdza `published` 08.12 o 23:05:51 Warszawa na istniejącym prywatnym `main` i dokładnie na czterech powyższych źródłach. Odtworzony pakiet pokazuje cutoff prognoz 08.12 20:36:43, kursy 20:46:30–20:46:36 i zakres audytów 07:47:49–20:45:33 czasu Warszawy. Bez zalogowanego odczytu aplikacji nie potwierdzono jej stanu produkcyjnego. Odbiór trzech kolejnych dni w trybie docelowym pozostaje **0/3**. [Prywatny zapis R2](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/48172470885)
- **Bramki.** W kontroli oba repozytoria bez `queued`, `in_progress`, `waiting`, `requested` i `pending`. Dwie rezerwacje z 08.12 odpowiadają zakończonym kolekcjom, dla 09.12 brak rezerwacji i przebiegów źródłowych. Prywatność repo i regułę środowiska `mm-publication-dispatch` ograniczoną do `main` potwierdzono. GitHub API odmawia odczytu zmiennych i wykorzystania Actions (403), próba odczytu budżetu zwraca 404, a przeglądarka bez sesji właściciela nie otwiera ustawień. Ostatnie potwierdzenie od właściciela jest z 06.12. Scalenie obu PR-ów i aktywacja PWA czekają na aktualne bramki, budżet oraz udany strict preflight po normalnym cyklu. Dodatkowe zapytania do płatnych dostawców, dispatch kolekcji, zmiany budżetu, zapis R2 z tej sesji: 0.
- **Rozliczenia i MM-07.** Split audit wykazał 4698 automatycznych rozliczeń SHADOW i zachował zweryfikowane etykiety, a bieżący rolling audit wykazał 4292 rozliczone pozycje ABC i 921 SHADOW (211 różnych meczów w dokładnej unii). Pozostałe braki mają przyczyny w dowodach wyników albo w tożsamości spotkania. OddsPapi 07.12 odmówił przed kolekcją z `no_upcoming_fixtures_today`, bez wywołania dostawcy. Progi diagnostyki i przeglądu są spełnione, niezależny holdout i równoważność bukmacherska pozostają niepotwierdzone. `calibration_authorized=false`, wynik produkcyjny jakości `null` we wszystkich 4860 kandydaturach ABC pakietu 08.12, TOP zablokowany. Odczyt ostatnich uruchomień kolektora wykazał 0 zweryfikowanych potwierdzeń zamrożenia do holdoutu. Wciąż brakuje dowodów pochodzenia danych treningowych i 48-godzinnego embargo oraz zamkniętego eksperymentu. [Rolling audit](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/48004677152)

## 09.12.2026 — P0 i MM-06 po kontroli wieczornej

- **Przyczyna opóźnień ABC.** Cron `07:17 UTC` oznacza 08:17 Warszawa zimą. Dla 05–08.12 GitHub utworzył przebiegi odpowiednio o 17:20:49, 17:21:16, 21:44:37 i 20:30:24. Opóźnienie wyniosło od 9 h 03 min do 13 h 28 min, a właściwy job startował 2–4 s po utworzeniu runu. Opóźnienie powstaje głównie przed widoczną kolejką runnera. Wewnętrznej przyczyny w GitHub i bieżącego wykorzystania limitu Actions nie można odczytać dostępem integracji. 04.12 drugi ABC `47370173316` zatrzymał się na `claim_already_exists:forecast:2026-12-04` przed dostawcą. 07.12 kolektor `47918346115` ruszył 4 s po ABC i odmówił przed kolekcją przez `no_upcoming_fixtures_today`. Split audit `47918346433` zakończył się niezależnie. [ABC 07.12](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/47914894556)
- **Watchdog.** Zachowano obydwa sloty UTC, rozstrzygnięcie o 08:43 Europe/Warsaw i domyślny tryb `off`. W commicie `ae75c01` włączono Workers Logs i zapisano kolejność wdrożenia `observe`, weryfikacji logów i dopiero późniejszego `dispatch`. 24 scenariusze Watchdoga, 8 prób na granicach marcowej i październikowej zmiany czasu oraz 4 testy rezerwacji i chronionych wejść przeszły. Wrangler 4.170.0 zweryfikował konfigurację w dry-run `observe` (4,68 KiB). Dashboard Cloudflare przekierował do logowania. Nie potwierdzono planu, wolnych slotów, wdrożenia ani realnych logów Workera. [Procedura Watchdoga](../ops/abc-watchdog/README.md)
- **MM-06.** Publiczny PR #103 `95574a4aa9db096c64eec11111dc0060dfa809c4` uzupełnia opis wyników dla rynków, wnioski ze wspólnych prób, powody braku rozliczenia i brakujące ceny. Filtr oczekujących obejmuje oba statusy archiwalne. Zmiany dotyczą tylko PWA i testów tego widoku. CI `48374309811`, `48374309879`, `48374309873` SUCCESS. Prywatny PR #3 `44afe913779a41a6f6bb8e8fa4f472b4966414bc` przypina ten sam publiczny SHA w trzech workflow. Zweryfikowano zgodność bajtową z szablonem. CI `48374895433` SUCCESS. Oba PR-y otwarte i bez konfliktów, prywatny w wersji roboczej. Publiczny build `16320730334` zawiera kod aplikacji. Dotychczasowy dowód 19 106 rozliczeń / 992 spotkań pozostaje wiążący dla niezmienionego backendu. [Publiczny PR](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/103) · [Prywatny PR](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/3)
- **Starsze archiwum.** Lokalnie sprawdzono 27 źródłowych ZIP-ów za pomocą SHA-256 i CRC, w tym 24 nakładki kursowe, rolling audit i produkcyjny split audit ABC z 04.12. Replay z 46 zamrożeń i raport jakości mają identyczne SHA-256 jak w rejestrze z 04.12. Po odzyskaniu środowiska potwierdzono 3/3 testy referencyjne Pythona (parytet produkcyjnego ABC, niezależna weryfikacja 14 159 rozliczeń i 782 tabel, integralność i brak przecieku) oraz test referencyjny PWA i render obu wykresów. Lokalny Chromium 1366 × 900 i 390 × 844 zaliczył „Pobierz dane” z historycznym ZIP-em przez atrapę HTTPS, wykresy, wnioski, pozycje oczekujące SHADOW i odtworzenie IndexedDB po przeładowaniu.
- **Odczyt produkcji 09.12.** Rolling audit `48230858411` SUCCESS, artefakt `16250601302`. Wydawca `48227736984` o 05:20:45 Warszawa raportował `no_current_warsaw_day_odds` i pominął walidację i zapis R2. W odczycie wieczornym brak ABC, kursów i obu płatnych rezerwacji na 09.12. Publiczny koordynator `48231600738` pominięty. Ostatni potwierdzony zapis nadal `48172470885` z 08.12. Wcześniejszy zapis 06.12 dodatkowo potwierdzono w logu `47687966254` o 19:53:34 Warszawa. Brak dowodu importu tych zapisów w produkcyjnej PWA i odbioru docelowego automatu. **Licznik 0/3.** [Wydawca 09.12](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/48227736984)
- **Kolejność wydania i wycofanie.** Po pełnym normalnym cyklu i potwierdzeniu bieżących zmiennych i budżetu wykonać lokalny strict preflight na publicznym pinie. Sprawdzić pustą kolejkę płatną i zgodność drzew. Scalić publiczny #103, którego zmieniona ścieżka `oddspapi-audit.yml` uruchamia tylko niezależny audyt z istniejących danych, następnie prywatny #3 przy kontrolowanym oknie zapisu. Sprawdzić produkcyjny pin i wykonać istniejący prywatny preflight na `main` bez zapisu. Wdrożyć build PWA na istniejącym prywatnym Workerze. Warunkowy zapis wzbogaconego pakietu wymaga nowych, kompletnych cutoffów. Potwierdzić `published`, manifest i przycisk „Pobierz dane” w oknie mobilnym i komputerowym. Przy awarii wstrzymać nowe publikacje przez właściwą bramkę, przywrócić poprzedni pin prywatnego wydawcy i poprzednią zweryfikowaną wersję PWA. Zachować ostatni poprawny obiekt i rezerwacje. Watchdog wycofuje się niezależnie przez `off`. Zero dodatkowych płatnych zapytań dostawców, dispatchów kolekcji, zmian budżetu i zapisów R2 w tej sesji. Aktualnych kosztów konta Actions nie potwierdzono.

## 11.12.2026 — odbiór przedprodukcyjny MM-06

**NO-GO dla wdrożenia MM-06 w chwili odbioru.** Strict preflight i import PWA przeszły. Warunkiem GO pozostaje aktualne potwierdzenie budżetu GitHub Actions i zmiennych `MM_*` obu repozytoriów.

- GitHub potwierdził cztery sukcesy CI na dokładnych rewizjach. Publiczny PR #103 `38d67aaf2de3eb6a007db2fc4ac3a2e987289665` ma trzy sukcesy (`48773471307`, `48773471363`, `48773471390`). Prywatny PR #3 `dd1178d60214e45f551cf1536570237422283c18` ma sukces `48773596173` i nadal jest draftem. Trzy prywatne workflow przypinają wskazany publiczny SHA. Właściwy wydawca jest bajtowo zgodny z publicznym szablonem po podstawieniu tego pinu. W kandydacie piny kolektora OddsPapi `f9aa943` i audytu `72d9f32` oraz pliki Watchdoga są zgodne z publicznym main. [Publiczny PR #103](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/103) · [Prywatny PR #3](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/3)
- O 13:14 CET w obu repozytoriach było 0 uruchomień w stanach `queued`, `in_progress`, `waiting`, `requested` i `pending`. Rezerwacje ABC i OddsPapi na 11.12 wskazują commit `15147972d764c59d08cc5b13cdcea3b3d52fd4a9` obu zakończonych przebiegów. Środowisko `mm-publication-dispatch` dopuszcza wyłącznie `main`. GitHub REST zwrócił 403 dla zmiennych repozytoriów i danych rozliczeniowych Actions oraz 404 przy próbie odczytu budżetu. Ostatnie potwierdzenie właściciela zapisane w rejestrze pochodzi z 06.12. Bieżące wartości oczekują na odczyt właściciela. [Budżet](https://github.com/settings/billing/budgets) · [Zmienne publiczne](https://github.com/karolbarankiewicz1984-ui/kb-score-model/settings/variables/actions) · [Zmienne prywatne](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/settings/variables/actions)
- Pobrano istniejące ZIP-y. ABC `48678397084/1` (artefakty prognoz `16472043317` i handoff `16470794595`), OddsPapi `48681036539/1` (`16471828630`), split audit `48681036538/1` (`16472740604`), rolling audit `48761168223/1` (`16509509758`) i niezależny PDF `48761946401/1` (`16511455270`). CRC i SHA‑256 ZIP-ów potwierdzone. `SOURCE_CYCLE.json` wiąże kolejkę kursów bajt w bajt z ABC i jego próbą 1. Potwierdzono sumy handoffu i identyczność etykiet wyników oraz zdarzeń w split audycie. Cutoff prognoz 01:10:40 CET, zapisane dopasowane kursy 01:23:20–01:23:25 CET. Zakres świeżości audytów 01:22:41–11:14:46 CET. Wszystkie czasy źródeł z 11.12 w strefie Europe/Warsaw. Warunki dnia Warszawy i 48 godzin przeszły. [ABC](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/48678397084) · [OddsPapi](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/48681036539) · [Split audit](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/48681036538) · [Rolling audit](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/48761168223)
- Lokalny strict preflight na publicznym commicie wskazanym wyżej dał `PREFLIGHT_MM06_OK` o 13:15:16 CET, `publish=false`. Użyto kodu repozytorium i aktualnego zegara. CLI odczytało metadane, a bajty ZIP pobrał konektor przez magazyn artefaktów po odmowie przekierowania dla CLI. Kontrole pochodzenia, integralności i świeżości wykonał kod kandydata. Wzbogacenie trwało 277 s. Końcowy ZIP ma 3 760 174 B i SHA‑256 `28f98496e834d068e6093aaa1c6fa57cd64bd511d1941c5249bde81511e66024`. Zachowano dziewięć sekcji, osiem bajtowo identycznych payloadów, 431 meczów oraz 5 916 bieżących wierszy. Różnica w `AUDIT.json` to wyłącznie dodanie `mm06`. Sprawdzono odmowę nadpisania innego pakietu przy identycznej parze cutoffów.
- Przypięty silnik `aff5610842803417f6823f0d08bfd3e62eca06bf` odtworzył 46 zamrożeń z baseline `bc77240ba97481b278cf4e793c9e012b98bd6b64` i 131 766 wejściowych wierszy. Wzbogacenie wykorzystało 27 zweryfikowanych archiwów kursów. Raport ma 20 675 wierszy, w tym 20 114 pozycji rozliczonych z 1 029 różnych meczów i 561 nierozstrzygniętych bez dokładnego wyniku lub zdarzenia. Weryfikacja etykiet u źródła, trafień, wspólnych prób i arytmetyki Decimal zaliczyła 814 tabel i cztery zestawy głównych przedziałów ufności. SHA‑256 raportu `8d729c504f01ac215104866f9ccd30c74201a424bfa78f8cb7131ecdcb8409a9`.
- Na wspólnym zamrożeniu i rynku A/B miały 4 914 rozliczonych pozycji, a A/C i B/C po 2 986. Przecięcia z SHADOW były puste. ROI z dokładnymi, zweryfikowanymi cenami było ujemne dla wszystkich wariantów. Wynosiło −8,89% dla A (269 pozycji), −5,65% dla B (135), −7,45% dla C (51), −12,14% dla SHADOW (664). To miara retrospektywna przed opłatami. Benchmark prawdopodobieństw double chance został zablokowany przy błędnej normalizacji w 717 pełnych grupach.
- PWA zaliczyła import rzeczywistego ZIP-a w mobilnym Chromium 412 × 839. Sprawdzono „Pobierz dane” z lokalnie przechwyconą odpowiedzią HTTPS, oba wykresy, szczegółowe rozliczenia, odczyt z IndexedDB po przeładowaniu, import ZIP i JSON oraz zachowanie audytu po błędnym imporcie. Parser odrzucił różny pakiet przy tym samym cutoffie. Test dotyczył buildu CI `16517438414` na dokładnym publicznym SHA. [CI PWA](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/48773471390)
- MM-07 ma przygotowany kolektor i zarejestrowany baseline, z wykluczeniem 2 165 wcześniej widzianych identyfikatorów. Odczyt dostępnych artefaktów kolektora wykazał 0 receiptów, 0 zarezerwowanych meczów i 0 niezależnie zwalidowanych meczów. Kolektora nie ma w bieżącym workflow na main. Nadal brakuje udokumentowanej historii treningu i 48-godzinnego embargo oraz zamkniętego zestawu cech, hipotez i planu jednorazowej oceny. `independent_validation_ready=false`, `calibration_authorized=false`, produkcyjny Quality Score `null`, `top_eligible=false`.
- W tej sesji wykonano 0 dodatkowych zapytań do płatnych dostawców, dispatchów, zmian budżetu, zapisów do R2 i scaleń. Jedyna zmiana w repozytorium to ten wpis.

## Kontrola stanu zastanego

Działające elementy: A/B/C; SHADOW BTTS i handicap ±1,5; zapisywanie zamrożonych prognoz i kursów Superbet; 2 końcowe PDF na dzień; konserwatywne dopasowywanie wybranych rynków. Istnieją `oddspapi_integration.py`, `oddspapi_market_gaps.py`, `shadow_superbet.py`, `shadow_audit.py` i `market_settlement.py`. Nie dublować ich bez konieczności.

Z rzeczywistego archiwum OddsPapi z 20.11.2026 (76 pobranych snapshotów, 48 915 zapisanych ofert) stwierdzono:
- **4 186** ofert `Over Under Player Fouls Committed (incl. overtime)` — dotyczą zawodników, nie liczby fauli całego meczu.
- **353** ofert `Bookings - Over Under Full Time` — nie wolno utożsamiać jednostek *bookings* z liczbą żółtych kartek bez niezależnej weryfikacji.
- **430** ofert `Asian Handicap` dla całego meczu i **636** ofert `European Handicap` dla całego meczu — brak potwierdzonego mapowania znaku, strony i warunków zakładu w API. Europejski rynek trzydrogowy nie jest równoznaczny z handicapem azjatyckim.
- W audycie luk: **137/137** analiz fauli i **117/117** analiz kartek bez zgodnych zweryfikowanych kursów Superbet. Nie zastępować braków innymi rynkami.

To stan jednej historycznej migawki, a nie gwarancja obecnej dostępności każdego rynku.

## Zmiany zaprogramowane w bieżącym PR

- `github_models/market_rule_gate.py` — samodzielna klasyfikacja nazwy, rodzaju, okresu, linii, strony, typu zawodnik/mecz, ceny i źródła; audyt **tylko odczyt** rzeczywistych ofert. Każdy przypadek fauli, bookingów i handicapu otrzymuje jawny kod blokady; żaden nie jest automatycznie promowany do rekomendacji lub rozliczenia.
- Funkcja `settle_half_goal_handicap` — matematyczny test warunku wygranej przy półbramkowej linii i określonej drużynie; **nie jest dowodem znaczenia znaku z OddsPapi**.
- `tests/test_multimodel_market_rule_gate.py` — regresje: faul zawodnika ≠ faule całego meczu, booking ≠ żółta kartka, europejski ≠ azjatycki handicap, pierwsza połowa ≠ cały mecz, kurs <1,20 odrzucony, wynik po rozpoczęciu meczu niedopuszczalny.
- `.github/workflows/multimodel-market-rules.yml` — automatyczne testy i audyt niezmienionych plików `collection.json` / `market_gaps.json` po każdym udanym procesie OddsPapi; zero płatnych zapytań API. Wynik to techniczny JSON `MARKET_RULES_AUDIT.json` (bez tworzenia trzeciego PDF dla użytkownika).
- `github_models/unified_output.py` — sekcja „Kontrola zgodności rynków Superbet” w **istniejącym** pliku `MULTIMODEL_AUDYT_YYYY-MM-DD.pdf`; drugi plik z prognozami pozostaje niezmieniony.
- Nie zmieniamy obliczeń p, wag A/B/C, oryginalnych raportów SHADOW, zamrożonego archiwum ani zapisanych kursów.

## Przyjęta kolejność dalszych prac

| Krok | Zadanie | Status | Kryterium zakończenia |
|---|---|---|---|
| 1 | Inwentaryzacja faktycznych rynków OddsPapi/Superbet | **WDRAŻANY** | Codzienny JSON nazw/identyfikatorów/okresów/linii i powodów braku dopasowania |
| 2 | Jednoznaczny słownik rynku: zakres mecz/zawodnik, czas, linia, strona, reguła, jednostka | **WDRAŻANY W TRYBIE BLOKUJĄCYM** | Brak nieudokumentowanego utożsamiania różnych rynków |
| 3 | Weryfikacja fauli PitchAPI kontra oficjalna statystyka rozliczeniowa Superbet | **DO POTWIERDZENIA ZE ŹRÓDEŁ** | Próbka identycznych meczów, id i statystyk; zapis danych i przyczyn różnic |
| 4 | Kartki i handicap: żółte/czerwone/bookings oraz strona i znak azjatycki/europejski | **TESTY I BLOKADY WDRAŻANE** | Zweryfikowane przykłady rzeczywistych ofert i rozliczeń (bez domysłów) |
| 5 | Testy historyczne i brzegowe reguł | **WDRAŻANE** | Unittest przechodzi; remis, graniczna linia, gospodarze/goście, karty i brak danych bez błędu |
| 6 | Rozliczanie prospektywnych prognoz po faktycznych wynikach | **ISTNIEJE, ROZSZERZENIE PO KROKACH 3–5** | Wpis wynik/hit lub jawne `pending`/`unresolved`, bez fałszywych porażek |
| 7 | Dwa raporty PDF z czytelnym statusem i ograniczeniami | **DODAWANY STATUS W AUDYCIE** | Raport prognoz + raport audytu, bez trzeciego użytkowego PDF |
| 8 | Kontrolne GitHub Actions, regresje i zachowanie budżetu API | **WDRAŻANE** | CI PASS, brak awarii A/B/C, zero nowych płatnych wywołań OddsPapi |
| 9 | Prospektywne próbki per rynek i identyczny koszyk meczów | **ZBIERANE** | Od pierwszych 20–30 rozliczeń diagnostyka, od min. ~100 niezależnych spotkań formalny przegląd; liczność per kategoria adekwatna |
| 10 | Kalibracja na niezależnym holdoucie i ewentualna zmiana modelu | **NIE URUCHAMIAĆ AUTOMATYCZNIE** | Poprawa Brier/log loss i kalibracji na niewykorzystanych do dopasowania spotkaniach, dokumentacja rollback |

## Zasady bezpieczeństwa i kontroli jakości

1. Jedynie polski Superbet — STS niedostępny w obecnej subskrypcji. Zachowujemy limit OddsPapi 200/250 i rezerwę 50.
2. Minimum rzeczywistego kursu **1,20**. Nie generować nieistniejących cen.
3. **67/100 nie jest obowiązkowym progiem punktowej oceny jakości**; nie utożsamiać z p=67%.
4. `SHADOW` pozostaje wyraźnie eksperymentalny. Brak właściwych danych nie blokuje A/B/C, ale blokuje automatyczne uznanie zakładu za sprawdzony.
5. Jeśli źródło nie pozwala rozstrzygnąć wyniku, status `pending` albo `unresolved`, z uzasadnieniem, a nie „przegrany”.
6. Nie udostępniać wycenionego handicapu z OddsPapi przed potwierdzeniem konwencji znaku i strony po stronie danego bukmachera.
7. Promocja modelu do produkcji i zmiana wag wymagają odrębnego przeglądu, nie wynikają automatycznie z zebrania 100 meczów.
8. Zachować 2 pliki PDF. Do ich wygenerowania używać tylko identycznych zamrożonych migawek.

## Źródła reguł — oficjalne dokumenty do dalszej weryfikacji

- Faule i kartki: https://superbet.pl/wiki/oficjalny-komunikat-nr-06-2022-z-dnia-18-11-2024-r
- Źródła i zasady rozliczenia statystyk: https://superbet.pl/wiki/oficjalny-komunikat-nr-02-2022-z-dnia-091122
- Wyjaśnienie handicapu azjatyckiego przez Superbet: https://support.superbet.pl/hc/pl-pl/articles/360018422859-Handicap-azjatycki-co-to-jest

Dokumenty opisują zasady bukmachera; **nie dowodzą**, że konkretne pola `handicap`/`market_type`/ `bookings` w OddsPapi znaczą to samo. Weryfikacja techniczna jest oddzielnym krokiem.

## Warunki wdrożenia

- [x] PR z testami i kodem scalony do `main` (PR #70 i #71–#74).
- [x] GitHub Actions z testami i rzeczywistym archiwum przechodzi pomyślnie (19 testów, replay 200 ofert).
- [x] W audycie końcowym istnieją dwa poprawne PDF; brak trzeciego raportu dla użytkownika.
- [x] Raport wyraźnie odróżnia badawcze handicapy od zweryfikowanych wypłat bukmachera; kartki i faule pozostają zablokowane.

## Potwierdzenie wdrożenia produkcyjnego — 20.11.2026

- **PR #70 scalony do `main`:** https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/70
- **Regresje + analiza rzeczywistego archiwum: PASS** https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44728416499
  - 11/11 testów bezpieczeństwa zakończonych powodzeniem.
  - 48 915 ofert w 76 migawkach skontrolowanych bez wywołań OddsPapi.
  - 4 186 ofert fauli **zawodników**; **0** dopasowanych w tej migawce ofert fauli **całego meczu**.
  - 1 311 ofert szerokiej grupy bookings/kartki (różne okresy i drużyny, nie jest to 1 311 ofert żółtych kartek pełnego meczu).
  - 430 ofert azjatyckich handicapów pełnego meczu; 1 888 ofert europejskiego handicapu łącznie z okresami innymi niż cały mecz.
  - **0** niezweryfikowanych rynków automatycznie promowanych do rozliczenia.
- **Dwa końcowe PDF-y: PASS** https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44728416352
  - `MULTIMODEL_2026-11-20.pdf` — 10 stron; `MULTIMODEL_AUDYT_2026-11-20.pdf` — 1 strona (dodatkowy stan bezpieczeństwa rynków).
  - Automatyczny artefakt: `multimodel-final-two-pdfs`.
  - Zgodne zamrożone źródła, **0** dodatkowych płatnych wywołań, bez zmian wag modeli.
- **Etap I częściowo wykonany:** inwentaryzacja nazw, zakresów i blokad w codziennym CI. Zgodność statystyki fauli PitchAPI i jednostek kartek z regulaminem oraz konwencje linii i strony OddsPapi **jeszcze niepotwierdzone**.
- **Etap II częściowo wykonany:** regresje i bezpieczne raportowanie PASS, lecz rozszerzenie rzeczywistego rozliczenia fauli/kartek/handicapów pozostaje zablokowane do czasu potwierdzenia reguł i historii wyników.
- **Etap III oczekuje na dane:** brak wystarczającej prospektywnej próbki per rynek do formalnej kalibracji; nowo wygenerowane prawdopodobieństwa SHADOW nie mogą być uznane za skalibrowane.

Ostatnie sprawdzenie potwierdza sprawność kodu audytu i publikacji, **nie potwierdza** poprawności ani opłacalności żadnego niezweryfikowanego typu.

## Weryfikacja merytoryczna źródeł — 20.11.2026, kolejna faza

### 1. Faule — weryfikacja zgodności

**Wymaganie bukmachera:** Superbet w komunikacie dotyczącym piłki nożnej stwierdza, że do rozliczenia fauli bierze pod uwagę wyłącznie przewinienia odgwizdane przez sędziego, wyłączając akcje zakończone przywilejem korzyści. W osobnym komunikacie (widoczna treść 29.04.2026) potwierdza oficjalne statystyki **OPTA** jako główne źródło rozliczenia statystycznego:
- https://superbet.pl/wiki/oficjalny-komunikat-nr-06-2022-z-dnia-18-11-2024-r
- https://superbet.pl/wiki/oficjalny-komunikat-nr-02-2022-z-dnia-091122

**Weryfikacja danych MultiModelu:** `github_models/event_parser.py` w gałęzi `codex/multimodel-v2` importuje z `football-data.co.uk` kolumny `HF`/`AF`. W lokalnym odczycie zapisanego artefaktu `github-models-v2-abc-complete-44703910677-1` stwierdzono 25 571 rekordów statystyk `verified_events.json`; dostawca wszystkich rekordów to `football-data.co.uk`, nie udokumentowany zbiór OPTA. **Brak wspólnej próby zdarzeń z potwierdzonymi statystykami OPTA**, dlatego nie da się dziś wiarygodnie obliczyć zgodności liczbowej tego źródła z zasadami Superbet. `match_fouls` pozostaje bez statusu `bookmaker_settlement_verified`; nie podmieniamy fauli zawodnika na faule meczu.

**Wynik:** zasadę Superbet i pochodzenie statystyk zweryfikowano; **równoważności liczbowej nie potwierdzono**. Warunek dalszego uruchomienia: niezależne zakończone mecze z OPTA i `football-data.co.uk` identyczną datą, drużynami, periodem i statystyką, plus udokumentowane różnice.

### 2. Kartki — odrębne jednostki

Komunikat Superbet rozdziela:
- żółte kartki (jednostki żółtych; z wyłączeniem sztabu/rezerwowych/po gwizdku i szczegółowymi zasadami przerwy);
- łączną liczbę kartek z przeliczeniem: żółta **1**, bezpośrednia czerwona **2**, wykluczenie za drugą żółtą **3**;
- punkty kartkowe: żółta **10**, druga żółta/czerwona **25**, limit **35 punktów na zawodnika**, z dodatkowymi wyłączeniami.

Historyczne kolumny `HY`/`AY` z `football-data.co.uk` to liczba **żółtych kartek**, a nie `bookings` ani punkty kartkowe; brak zdarzeń czerwonych i informacji o uczestnikach/czasie potrzebnych do pozostałych jednostek. Sam `market_name="Bookings - Over Under Full Time"` i `market_type="totals-bookings"` z OddsPapi **nie określa pewnie sposobu punktacji** dla Superbet.

**Wynik:** definicje jednostek rozdzielono, automatyczne `cards ↔ bookings` nadal zablokowane. Do zamknięcia: uzyskać konkretne, oficjalnie rozliczone przykłady rynku `Bookings` z identyfikatorami oraz pełnymi zdarzeniami.

### 3. Azjatyckie handicapy ±1,5 — zweryfikowany znak

Dokumentacja producenta OddsPapi potwierdza, że pole `handicap` w katalogu jest linią **gospodarzy**, `outcome_name="1"` to gospodarze, a `"2"` to goście:
- https://oddspapi.io/blog/asian-handicap-calculator-python/
- https://oddspapi.io/us/docs/get-markets

Zatem:
- `Asian Handicap`, `spreads`, `fulltime`, `handicap=-1.5`, outcome `1` ↔ gospodarze **−1,5**;
- te same dane outcome `2` ↔ goście **+1,5**;
- `handicap=+1.5`, outcome `1` ↔ gospodarze **+1,5**, outcome `2` ↔ goście **−1,5**.

W migawce `collection.json` z 20.11.2026 oba wyniki `1`/`2` występują dla jednakowego `market_id`. Ścisłe dopasowanie zapisanej prognozy SHADOW i kursu `>=1,20` daje **114** dopasowanych pozycji w **43** meczach (wyłącznie archiwalne kursy do badań, nie rekomendacje).

**Wynik:** tożsamość i matematyczne warunki linii ±1,5 zweryfikowane źródłem operatora danych i kontrolą archiwum. Europejskie handicapy `spreads-european` i inne linie pozostają osobnymi, nieobsługiwanymi rynkami. Rzeczywiste rozliczenie u bukmachera nadal wymaga przykładowego kuponu/wypłaty; model używa niezależnego wyniku i nie udaje potwierdzenia Superbet.

### 4. Implementacja prospektywnego rozliczania tylko potwierdzonych kategorii

- **`github_models/priced_shadow_settlement.py`**: połączenie zamrożonych prognoz `BTTS Full Time` i `Asian Handicap ±1.5 Full Time` z realnymi cenami, pod warunkiem tożsamości meczu, katalogu, strony, znaku, czasu publikacji przed kickoff oraz kursu **>=1,20**. Wszystkie inne rynki wykluczone. Brak odpytywania OddsPapi.
- Niezależny resolver `github_models.shadow_audit.settle_one` weryfikuje wynik według **rzeczywiście dostępnych po meczu** danych; brak finalnego wyniku daje `pending`/`unresolved`, nie automatyczne przegranie. Zwracane `hit/Brier` i symulowana stopa zwrotu z zapisanej ceny to **badanie**, nie rzeczywista wypłata u bukmachera.
- W nocnym `.github/workflows/oddspapi-audit.yml` do istniejącego pobrania niezależnych zakończonych wyników dodano replay kursów na zgodnych, niemodyfikowanych archiwach SHADOW. Publikacja jako `PRICED_SHADOW_SETTLEMENT.json` w **technicznym** artefakcie `oddspapi-rolling-audit`, bez trzeciego PDF.
- `github_models/unified_output.py`: pierwsza strona ma jednoznacznie oznaczone archiwalne kursy AH/BTTS, audyt jako drugi PDF pokazuje liczbę rozliczonych i nierozliczonych. Zachowuje układ **dwóch** dokumentów.
- `tests/test_priced_shadow_settlement.py`: brak mapowania fauli/kartki, testy znaku handicapu, pełnego okresu, ceny minimum, źródła, rozbieżności dat i brak udawanych rozliczeń.

### Status wykonania etapów po tej zmianie

| Krok | Wynik | Nadal niezbędne |
|---|---|---|
| 1. Rynki | Skatalogowane istniejące oferty i znaki AH | Monitorować zmiany katalogu |
| 2. Definicje | Rozdzielone mecz/zawodnik, okres, jednostka, AH home/away | Uzupełniać nowe rynki dopiero z dowodem |
| 3. Faule | Oficjalna zasada i źródło `HF/AF` potwierdzone | **Brak porównania tej samej próby z OPTA** |
| 4. Kartki/AH | Jednostki rozdzielone, znak AH ±1,5 potwierdzony | **Brak oficjalnych próbek wypłat bookings** |
| 5. Testy | Nowe testy regresyjne w PR | CI na main i weryfikacja archiwów |
| 6. Rozliczanie | Kod automatycznego replay BTTS/AH z final score | Potwierdzić pierwszy przebieg; brak oficjalnych payoutów |
| 7. PDF | Dokładne ceny AH w głównym PDF i opis rozliczeń w audycie | Weryfikować pierwszy produkcyjny artefakt |
| 8. Workflow | Dodany replay do nocnego audytu, bez API | Potwierdzić pierwszy przeprowadzony run |
| 9. Próba | Archiwizacja i deduplikacja cen, statusy finalne | Zebrać niezależne zakończone mecze |
| 10. Kalibracja | **Nie włączona** | Dane z >=100 niezależnych meczów + poprawa na holdoucie |

Ten wpis jest rejestrem implementacji i stanu wiedzy. Nie oznacza automatycznej zgody na promowanie SHADOW lub na przekazywanie niesprawdzonych kursów fauli i kartek.

## Kontrola końcowa i stan potwierdzony — 20.11.2026 (po PR #71–#73)

**Decyzja operacyjna:** wdrożono rozliczanie wyłącznie niezależnych wyników rynków `BTTS Full Time` i `Asian Handicap ±1,5 Full Time`, przyporządkowanych do rzeczywiście zapisanych ofert Superbet. W publikacjach pozostaje etykieta **SHADOW / badawcze / niekalibrowane**. Nie nastąpiła promocja modeli, wag lub fauli/kartek.

### Zmiany scalone

- PR **#71** — źródłowo udokumentowany znak handicapów OddsPapi + deduplikacja archiwów i rozliczanie po rzeczywistym wyniku, testy: https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/71
- PR **#72** — prawidłowe rozpoznanie pola dostawcy w `collection.json` (`OddsPapi`) przy odrębnym `oddspapi-v4` dla snapshotów: https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/72
- PR **#73** — poprawne ograniczenie siedmiodniowego archiwum kursów do bieżącej daty każdego PDF: https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/73
- Kontrolę zakończenia wykonano w CI, z udokumentowanymi dwoma błędami pośrednimi PDF na `main` i następczymi poprawkami; **nie traktować starych czerwonych runów jako aktualnej awarii**.
- Korektę opisową PDF (w tym usunięcie sprzecznego komunikatu o niepotwierdzonym znaku AH) scalono w PR #74.

### Dowody z GitHub Actions

- [Regresja #71 — 19/19 testów PASS](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44732720862).
- [Nowy nocny audyt rynków — PASS](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44732878148): 9 zamrożonych archiwów odds w istniejącym audycie, 1 archiwum można było bezpiecznie połączyć z odpowiednią zamrożoną prognozą SHADOW; odrzucono pozostałe 9 plików, dla których nie znaleziono unikalnego identycznego archiwum SHADOW (brak dopasowania **nie** oznacza przegranej).
- Z tego audytu: **200** unikalnych wycenionych pozycji badawczych z **43** meczów = **86 BTTS** + **114 handicapów ±1,5**. Wszystkie mają `status=pending`, **0 `settled`**, brak liczonych hit rate/Brier/ROI z przyszłych wyników. `PRICED_SHADOW_BROKEN_GATES=0`, dodatkowe zapytania OddsPapi **0**.
- [Dwa końcowe PDF-y — PASS](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44733417657): w raporcie 20.11 jest **65** spotkań, **98** unikalnych propozycji A/B/C i **144** SHADOW; **29** pozycji z rzeczywistą zapisaną ceną, w tym **12** cen AH (i 8 BTTS w komplecie SHADOW dla tej daty). Wygenerowano **tylko 2 PDF**: prognozy 10 stron i audyt 2 strony; bez zmian historycznych danych.

### Rezultat weryfikacji fauli i kartek

**Faule — NIEZATWIERDZONE DO ROZLICZENIA JAKO SUPERBET:** oficjalne kryterium faulu i OPTA zostały odnalezione, a pochodzenie źródła `HF/AF` z `football-data.co.uk` potwierdzono. **Nie istnieje w archiwum druga, wspólna próba oficjalnych wyników OPTA**, zatem brak jest rzetelnego dowodu równoważności; rynki fauli zawodnika nie są rynkami fauli meczu.

**Kartki — NIEZATWIERDZONE DO ROZLICZENIA JAKO SUPERBET:** oficjalne jednostki żółte / czerwone / łączna liczba kartek / punkty kartkowe są rozdzielone, `HY/AY` to tylko żółte karty. Nadal brak danych czerwonych kart oraz graczy i godzin kartek do rekonstrukcji wypłaty dla `bookings`.

**Handicapy — ZATWIERDZONO TYLKO TOŻSAMOŚĆ RYNKU, NIE WYPŁATĘ BUKMACHERA:** home-line, outcome `1`/`2`, podział na azjatycki i europejski potwierdzony dokumentacją operatora; matematyczne rozliczenie ±1,5 bazuje na niezależnym końcowym wyniku. Bez kuponu/wyciągu Superbet nie nazywać tego oficjalnym rozliczeniem przez bukmachera.

### Zadania otwarte, według priorytetu (stan po odczycie ostatniego audytu)

1. **[BLOCKER FAULE]** Uzyskać rzeczywiste, zgodne identyfikatorowo statystyki OPTA dla tej samej próby spotkań co `HF/AF` i opublikować zestawienie różnic; do tego czasu brak wyceniania/rozliczania statystycznego fauli jako Superbet.
2. **[BLOCKER KARTKI]** Udokumentować dokładną jednostkę `Bookings - Over Under Full Time` w Superbet/OddsPapi i wyjaśnić czerwone, drugie żółte, rezerwowych oraz kartki po gwizdku, przed dodaniem jakiejkolwiek ceny do propozycji kartek.
3. **[BLOCKER WYPŁATA]** Potwierdzić rzeczywistym zakończonym kuponem rozliczanie ±1,5 oraz BTTS w Superbet (kod nie sugeruje wypłaty).
4. **[CZAS]** Zebrać rozliczone niezależnie wyniki meczów z 20.11 i dni późniejszych, odświeżać archiwum z cenami; obecnie 0 `settled`, nie wyliczać ROI ani kalibracji.
5. **[CI]** Obserwować kolejne cykle dzienne i nocne, w szczególności zmienność źródeł `OddsPapi`/`oddspapi-v4`, zgodność kolejnego PDF po aktualizacji oraz częściowy terminarz 25–26.11.
6. **[HISTORIA]** Zwiększać liczbę poprawnie powiązanych zamrożonych archiwów SHADOW; starszych 9 archiwów odds nie można automatycznie potraktować jako zgodnych prognoz SHADOW.
7. **[DANE]** Zweryfikować możliwość pozyskiwania historycznych statystyk strzałów, strzałów celnych i spalonych, bez wymyślania danych.
8. **[KALIBRACJA]** Po pierwszych 20–30 niezależnych wynikach tylko diagnostyka; formalny przegląd od ~100 różnych rozliczonych spotkań i reprezentatywnej liczby na rynek, a zmiana wag dopiero po poprawie na niezależnym holdoucie.
9. **[PRODUKT]** STS nadal niedostępny w subskrypcji, a dodatkowego harmonogramu e-mail z PDF nie ustanowiono; aktualny system utrzymuje wyłącznie 2 artefakty PDF dziennie.

Wyniki historyczne A/B/C w audycie, szczególnie dla `fouls` i `cards`, są statystykami badań `football-data.co.uk`; **nie stanowią potwierdzonego rozliczenia bukmacherskiego OPTA/Superbet**.

## Weryfikacja źródłowa OPTA i Bookings — 21.11.2026

Status: **częściowe potwierdzenie empiryczne, bez promocji rynków do rozliczenia produkcyjnego**.

### OPTA: oficjalne źródło i pierwsza próba porównawcza

- Superbet, komunikat obowiązujący od 29.04.2026: OPTA jest podstawowym źródłem statystyk bukmacherskich, z określonymi wyjątkami i źródłami zastępczymi. https://superbet.pl/wiki/oficjalny-komunikat-nr-02-2022-z-dnia-091122
- Superbet, komunikat obowiązujący od 16.12.2025: rozliczenie fauli tylko odgwizdanych (bez przywileju korzyści), szczegółowe zasady kartek. https://superbet.pl/wiki/oficjalny-komunikat-nr-06-2022-z-dnia-18-11-2024-r
- Premier League oficjalnie potwierdza, że dostawcą jej statystyk meczowych jest Opta/Stats Perform: https://www.premierleague.com/en/stats/clarification
- Football-data podaje zróżnicowane źródła statystyk (BBC, ESPN i inne), nie gwarantuje jednej definicji dla całego zbioru: https://football-data.co.uk/data
- W dokumentacji kolumn HF/AF, HY/AY, HR/AR i HBP/ABP opisano różnice księgowania żółtych kartek w rozgrywkach angielskich/szkockich i europejskich; HFKC/AFKC obejmują więcej przewinień niż faule. Nie zastępować HF/AF przez HFKC/AFKC. https://www.football-data.co.uk/notes.txt

Porównanie wykonane ręcznie na rzeczywistym zapisanym pliku `data/github_models/verified_events.json` z artefaktu A/B/C run 44703910677, SHA-256: `5f8dc727c4b8941e4927614d61556d6bba11091fd04030de00350d5bd855e63a`. Zbiór zawiera 25 571 rekordów, w tym 1240 z kodem E0.

| Data | Mecz | ID źródłowe w archiwum | HF/AF | OPTA faule | HY/AY | OPTA żółte |
|---|---|---|---|---|---|---|
| 2026-01-24 | Bournemouth–Liverpool | 2526:E0:226 | 7/7 | 7/7 | 1/1 | 1/1 |
| 2026-01-24 | Fulham–Brighton | 2526:E0:224 | 10/6 | 10/6 | 1/1 | 1/1 |
| 2026-01-24 | Manchester City–Wolves | 2526:E0:225 | 16/14 | 16/14 | 1/3 | 1/3 |

Oficjalne strony odpowiednio:
- https://www.premierleague.com/en/match/2562115/bournemouth-vs-liverpool/stats
- https://www.premierleague.com/en/match/2562121/fulham-vs-brighton-hove-albion/stats
- https://www.premierleague.com/en/match/2562122/manchester-city-vs-wolverhampton-wanderers/stats

Dodatkowa kontrola samej sumy fauli: Newcastle–Liverpool, 25.08.2025, archiwum 2526:E0:21: 17+15=32; oficjalny artykuł Premier League podaje 32 faule: https://www.premierleague.com/es/news/4391961/newcastle-united-2-liverpool-3-august-2025-is-another-classic-premier-league-match

Wynik: 3/3 zgodności fauli i żółtych kartek po obu stronach; dodatkowo zgodna suma fauli w czwartym meczu (4/4 sumy fauli). Próba mała, nielosowa, wyłącznie Premier League, trzy mecze bez czerwonych kartek. Nie potwierdza pełnej zgodności wszystkich lig, sezonów ani oficjalnej wypłaty Superbet. Poprzedni zapis o całkowitym braku porównania OPTA jest od tej chwili nieaktualny: istnieje pierwsza ręczna próba źródłowa. Nadal brak zweryfikowanych ofert fauli całego meczu z poprzedniej migawki OddsPapi.

### Bookings: identyfikatory potwierdzone, przelicznik Superbet niepotwierdzony

Przeanalizowano rzeczywisty `collection.json` z 20.11.2026 09:14 UTC, SHA-256 `7229787d090e83365949bc1a0b38885c95f1666202354f7934b284e84f00bacb`. Dla superbet.pl znaleziono 353 zapisane ceny w 53 meczach, w rodzinie `Bookings - Over Under Full Time` / `totals-bookings`:

| Linia | market_id | Liczba zapisanych cen |
|---|---|---:|
| 0.5 | 10914 | 1 |
| 1.5 | 10918 | 4 |
| 2.5 | 10922 | 60 |
| 3.5 | 10926 | 104 |
| 4.5 | 10930 | 104 |
| 5.5 | 10934 | 62 |
| 6.5 | 10938 | 18 |

Skala jest charakterystyczna dla liczby kartek, nie standardowych punktów 10/25, ale sama nie dowodzi sposobu liczenia wykluczeń. Superbet rozróżnia żółte kartki, łączną ważoną liczbę kartek (1/2/3) oraz punkty (10/25, limit 35). Dokumentacja katalogu OddsPapi opisuje pola, nie zawiera specyficznego dla Superbet przelicznika bookings. https://oddspapi.io/en/docs/get-markets

Odkryto endpoint `GET /v4/settlements`, który zwraca WIN/LOSE/PUSH/HALFWIN/HALFLOSS/CANCELLED/UNDECIDED dla fixtureId, marketId, outcomeId i playerId. https://oddspapi.io/us/docs/get-settlements . Nie przyjmuje parametru bookmaker, więc sam nie dowodzi wypłaty Superbet. Jest płatny (1 wywołanie z limitu), https://oddspapi.io/us/docs/requests-and-quota . Nie wywoływano go w tej weryfikacji.

### Następne kryteria i decyzja

1. Poszerzyć próbę OPTA/football-data do co najmniej 30 różnych meczów wstępnie, z czasem do 100, z różnych kolejek/lig i przypadkami czerwonych oraz drugich żółtych kartek; podawać per-team i per-match różnicę oraz zgodność progów.
2. Uzyskać pisemne potwierdzenie od OddsPapi/Superbet, czy IDs 10926/10930 oznaczają ważoną liczbę kartek 1/2/3 w superbet.pl. Alternatywą jest porównanie rzeczywiście rozliczonych ofert badawczych na meczach z dyskryminującymi czerwonymi kartkami.
3. Wynik z `/v4/settlements` przechowywać oddzielnie od rzeczywistego statusu wypłaty bukmachera; przed użyciem sprawdzić `/v4/account`, nie przekraczać 200/250.
4. Do czasu tych dowodów pozostawić blokady fauli/kartek, bez zmiany A/B/C, wag, prawdopodobieństw i dwóch PDF. Brak ceny i brak danych to nie przegrana. Nowe płatne wywołania: 0.

## Rozszerzenie weryfikacji OPTA oraz pilotaż Settlements — 21.11.2026

### Porównanie dodatkowych dziewięciu meczów z tym samym archiwum verified_events.json

Wartości w tabeli podano gospodarz/gość. Źródło w kolumnie ID to publiczna strona statystyk Premier League; liga deklaruje Opta jako dostawcę. Dane historyczne odczytano z archiwum A/B/C run 44703910677. Próba celowo obejmuje mecze z czerwonymi kartkami, nie stanowi losowej reprezentacji wszystkich lig.

| Data | Mecz | Rekord FD | Faule FD / OPTA | Żółte FD / OPTA | Czerwone OPTA | ID strony PL |
|---|---|---|---|---|---|---|
| 2024-11-09 | Crystal Palace – Fulham | 2425:E0:103 | 10:11 / 10:11 | 1:1 / 1:1 | 1:0 | 2444573 |
| 2025-09-20 | Man United – Chelsea | 2526:E0:47 | 13:14 / 13:14 | 0:5 / 0:5 | 1:1 | 2561941 |
| 2025-10-25 | Brentford – Liverpool | 2526:E0:86 | 7:10 / 7:10 | 3:2 / 3:2 | 0:0 | 2561978 |
| 2026-01-01 | Liverpool – Leeds | 2526:E0:189 | 10:8 / 10:8 | 0:2 / 0:2 | 0:0 | 2562080 |
| 2026-01-01 | Sunderland – Man City | 2526:E0:191 | 9:6 / 9:6 | 1:1 / 1:1 | 0:0 | 2562083 |
| 2026-01-18 | Aston Villa – Everton | 2526:E0:220 | 15:13 / 15:13 | 1:2 / 1:2 | 0:0 | 2562105 |
| 2026-02-07 | Newcastle – Brentford | 2526:E0:249 | 14:18 / 14:18 | 2:2 / 2:2 | 0:0 | 2562143 |
| 2026-02-08 | Brighton – Crystal Palace | 2526:E0:250 | 12:9 / 12:9 | 1:3 / 1:3 | 0:0 | 2562137 |
| 2026-03-05 | Tottenham – Crystal Palace | 2526:E0:292 | 14:14 / 14:14 | 3:2 / 3:2 | 1:0 | 2562183 |

Źródła:
- https://www.premierleague.com/en/match/2444573/crystal-palace-vs-fulham/stats
- https://www.premierleague.com/en/match/2561941/manchester-united-vs-chelsea/stats
- https://www.premierleague.com/en/match/2561978/brentford-vs-liverpool/stats
- https://www.premierleague.com/en/match/2562080/liverpool-vs-leeds-united/stats
- https://www.premierleague.com/en/match/2562083/sunderland-vs-manchester-city/stats
- https://www.premierleague.com/en/match/2562105/aston-villa-vs-everton/stats
- https://www.premierleague.com/en/match/2562143/newcastle-united-vs-brentford/stats
- https://www.premierleague.com/en/match/2562137/brighton-hove-albion-vs-crystal-palace/stats
- https://www.premierleague.com/en/match/2562183/tottenham-hotspur-vs-crystal-palace/stats

Łącznie z poprzednią próbą: 13/13 zgodnych sum fauli, w tym 12/12 meczów z porównaniem obu drużyn (24/24 wartości) i 12/12 zgodnych żółtych kart (24/24 wartości). Trzy mecze z czerwonymi kartkami (cztery wykluczenia). Przypadek Manchester United–Chelsea pokazuje, że Opta wykazuje 0 żółtych dla gospodarzy mimo wykluczenia Casemiro po drugiej żółtej. To istotne dla rozróżnienia HY/AY, liczby kartek oraz punktów kartkowych. Nie utożsamiać wyłącznie sumy żółtych z ważoną jednostką łącznej liczby kartek. W próbie nie weryfikowano wypłaty Superbet. Pozostało minimum 17 meczów do bramki 30 oraz inne ligi i przypadki kartkowe. Otwieranie niektórych publicznych stron PL zwracało wyłącznie szkielet strony; takich spotkań nie dopisano do liczników.

### Pilotaż /v4/settlements: ograniczenia i plan

- Najnowszy audyt 44850299149, 21.11.2026 01:32 UTC: 200 wycenionych prognoz SHADOW, 180 pending, 20 unresolved, 0 settled, dwa dopasowane archiwa i 200 duplikatów. Nie liczyć trafności/ROI; brak niezależnych wyników nie oznacza przegranej.
- Najnowszy zapis OddsPapi 44776156677: limit 250; 58 wykorzystanych przed pobraniem, 4 wywołania tego procesu. To stan historyczny, nie bieżące saldo.
- Z archiwum wybrano cztery oddzielne fixtureId z pełnoczasowymi liniami Bookings: Barnsley–Sheffield Wednesday, Guingamp–Rodez, Red Star–Pau i Hellas Verona–Cesena (20.11.2026). Nie twierdzimy, że w tych czterech meczach wystąpiły czerwone kartki; ich zdarzenia muszą zostać potwierdzone niezależnie.
- Dodano `github_models/bookings_settlement_pilot_20261121.py` i jednorazowy workflow `multimodel-bookings-pilot-20261121.yml`. Sprawdza aktualny bezpłatny account i dopuszcza maksymalnie 4 płatne próby, przy limicie min(200, request_limit-50); współdzieli blokadę concurrency z kolektorem, nie ma harmonogramu ani automatycznego ponawiania. Nie ujawnia klucza ani odpowiedzi account. Odczytuje tylko 7 znanych linii Bookings z powiązanej migawki Superbet; zapisuje wynik WIN/LOSE itd. oraz przedział/ewentualnie jednoznacznie wyliczoną liczbę jednostek dostawcy.
- Settlements nie przyjmuje parametru bookmaker; dane rozliczeń dostawcy zachowujemy oddzielnie od oficjalnej wypłaty Superbet. https://oddspapi.io/en/docs/get-settlements ; https://oddspapi.io/us/docs/requests-and-quota
- Brak automatycznego odblokowania Bookings/fauli, bez zmian modeli, dwóch głównych PDF, limitu 1,20 i braku obowiązkowej oceny punktowej 67/100. Wyniki pilotażu zostaną dopisane po otrzymaniu odpowiedzi API; na ten moment nie uznajemy go za wykonany.

### Rozszerzenie próby do 32 meczów — dalszych 19 porównań, 21.11.2026

Dane archiwalne `verified_events.json` (run 44703910677) vs oficjalna Premier League. Pary gospodarz/gość, poniżej wartości identyczne w obu źródłach; czerwone to licznik OPTA (nie wypłata bukmachera). Każda strona statystyk jest identyfikowalna po numerze meczu w oficjalnej domenie `premierleague.com/en/match/<ID>/<slug>/stats`.

| Data | Mecz | Rekord FD | Faule | Żółte | Czerwone OPTA | ID PL |
|---|---|---|---|---|---|---|
| 2025-02-12 | Everton – Liverpool | 2425:E0:241 | 9:20 | 2:2 | 1:1 | 2444613 |
| 2025-05-25 | Man United – Aston Villa | 2425:E0:376 | 10:10 | 2:2 | 0:1 | 2444844 |
| 2024-12-26 | Liverpool – Leicester | 2425:E0:178 | 17:5 | 3:2 | 0:0 | 2444644 |
| 2025-01-18 | Newcastle – Bournemouth | 2425:E0:211 | 7:18 | 1:6 | 0:0 | 2444687 |
| 2025-01-15 | Arsenal – Tottenham | 2425:E0:208 | 16:9 | 3:1 | 0:0 | 2444670 |
| 2025-02-15 | Leicester – Arsenal | 2425:E0:243 | 9:10 | 2:1 | 0:0 | 2444714 |
| 2024-12-01 | Chelsea – Aston Villa | 2425:E0:128 | 21:6 | 2:2 | 0:0 | 2444592 |
| 2025-04-16 | Newcastle – Crystal Palace | 2425:E0:321 | 9:15 | 2:3 | 0:0 | 2444758 |
| 2024-12-26 | Man City – Everton | 2425:E0:171 | 5:10 | 1:4 | 0:0 | 2444645 |
| 2025-04-20 | Leicester – Liverpool | 2425:E0:330 | 11:7 | 1:2 | 0:0 | 2444796 |
| 2025-01-18 | Leicester – Fulham | 2425:E0:213 | 8:8 | 3:1 | 0:0 | 2444685 |
| 2024-05-02 | Chelsea – Tottenham | 2324:E0:348 | 12:16 | 0:1 | 0:0 | 2367792 |
| 2024-03-09 | Bournemouth – Sheffield United | 2324:E0:271 | 12:11 | 3:5 | 0:0 | 2367808 |
| 2024-03-02 | Everton – West Ham | 2324:E0:261 | 9:6 | 1:2 | 0:0 | 2367800 |
| 2023-09-30 | Bournemouth – Arsenal | 2324:E0:62 | 11:10 | 0:1 | 0:0 | 2367598 |
| 2024-02-24 | Aston Villa – Nottingham Forest | 2324:E0:252 | 7:16 | 1:2 | 0:0 | 2367790 |
| 2023-09-16 | Wolves – Liverpool | 2324:E0:41 | 10:4 | 1:3 | 0:0 | 2367587 |
| 2023-09-24 | Brighton – Bournemouth | 2324:E0:57 | 12:17 | 3:3 | 0:0 | 2367590 |
| 2023-08-12 | Arsenal – Nottingham Forest | 2324:E0:3 | 12:12 | 2:2 | 0:0 | 2367540 |

**Wynik łączny:** 32/32 zgodnych sum fauli; 31/31 meczów z danymi obu drużyn (62/62 wartości); 31/31 zgodnych sum żółtych i 62/62 wartości per drużyna. Trzy sezony: 2023/24, 2024/25, 2025/26; 5 meczów z czerwonymi w statystyce OPTA i 7 zarejestrowanych czerwonych. Pierwsza bramka 30 meczów przekroczona. Próba wygodnościowa, tylko Premier League; nie dowodzi zgodności innych lig ani oficjalnego rozliczenia Superbet. Kolejna bramka: reprezentatywna próba między ligami, 100 meczów, ocena rozbieżności per próg. Nie odblokowywać ryczałtowo rynku fauli (brak odpowiadających ofert całego meczu) lub kartek na podstawie tej próby.

**Przypadek krytyczny:** 12.02.2025 Everton–Liverpool: statystyka OPTA pokazuje czerwone 1:1, ale oficjalny raport Premier League potwierdza, że obie kartki zawodnicy otrzymali po końcowym gwizdku, a kartki po zakończeniu i sztabu są wyłączone z rozliczania Superbet. https://www.premierleague.com/en/news/4237353 ; https://www.premierleague.com/en/match/2444613/everton-vs-liverpool/stats ; https://superbet.pl/wiki/oficjalny-komunikat-nr-06-2022-z-dnia-18-11-2024-r . To rzeczywisty kontrprzykład dla automatycznego przeliczania sumy YC/RC bez osi czasu. Wciąż potrzebna rekonstrukcja zdarzeń, nie tylko sumy żółtych i czerwonych.

**Pilotaż:** PR #75 scalony; run 44880735020 ukończył raport, ale druga natychmiastowa kontrola bezpłatnego `account` zwróciła HTTP 429; 62/250 w pierwszym odczycie, 0 prób płatnych, nie uzyskano danych settlements. Naprawa PR #76: jedna kontrola rezerwuje maksymalnie 4 próby pod wspólną blokadą kolektora, odstępy 3 s, kontrola końcowa, stop przy 401/403/429. Dokumentacja cooldown: account 1000 ms, settlements 2000 ms. Drugi jednorazowy run 44880815830, wynik do odczytania. Brak zmian w modelach i harmonogramie.

## Kontrola po pilotażu Settlements i odtwarzalność próby OPTA — 21.11.2026, godz. ok. 16:00 Europe/Warsaw

### Wynik faktycznie wykonanych wywołań OddsPapi (nie mylić PASS workflow z sukcesem danych)

- **Pierwszy jednorazowy run** [44880735020](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44880735020): zakończył workflow sukcesem, ale sam test zatrzymał się przy `http_429` na odczycie `account`. `attempted_billable_calls=0`; brak nowych danych Bookings.
- **Drugi jednorazowy run** [44880815830](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44880815830): odczyt konta **62/250** (limit operacyjny 200), wykonano **4 płatne wywołania** `GET /v4/settlements?fixtureId=...&playerId=0` na zakończonych spotkaniach z zapisanym rynkiem `Bookings - Over Under Full Time`. Wszystkie cztery zwróciły **HTTP 500**:
  - Barnsley – Sheffield Wednesday: `id1000002472341382`;
  - Guingamp – Rodez: `id1000018272037454`;
  - Red Star – Pau: `id1000018272037464`;
  - Hellas Verona – Cesena: `id1000005373093090`.
- Końcowy odczyt konta: **66/250**; stan dotyczy zakończenia testu, nie jest gwarancją bieżącego salda.
- Wniosek: **0 odpowiedzi rozliczeniowych**, **0 potwierdzonych jednostek Bookings**, brak danych potwierdzających faktyczne wypłaty Superbet. `workflow success` oznacza jedynie bezpieczne zachowanie artefaktu diagnostycznego.
- Dokumentacja dostawcy: `/v4/settlements` ma chłodzenie **2000 ms**, a HTTP 500 oznacza błąd wewnętrzny. Pomoc techniczna jest właściwym kolejnym krokiem po powtarzalnych 500. https://oddspapi.io/us/docs/get-settlements ; https://oddspapi.io/es/docs/errors . Może istnieć problem dostępności danych tuż po zakończeniu meczu, ale na tej podstawie nie wolno rozstrzygać przyczyny.
- Nowa ochrona w `github_models/bookings_settlement_pilot_20261121.py`: **natychmiastowy STOP przy pierwszym 5xx**, 401/403/429, bez ponawiania i wydawania czterech kolejnych jednostek. Dotychczasowy jednorazowy workflow nie otrzymuje nowego harmonogramu ani kolejnego wywołania; testy są bezpłatne.
- Dokumentacja `GET /v4/settlements` nie wymaga `playerId=0`, jest parametrem opcjonalnym. **Do wyjaśnienia u dostawcy**: czy `playerId=0` dla rynku zespołowego jest obsługiwane oraz czy settlements działa dla wymienionych meczów w chwili zapytania. Nie testować alternatywy kosztem kolejnych zapytań bez nowej przesłanki.

### Ustrukturyzowane źródła i automatyczny test OPTA

Zarejestrowano `research/multimodel/opta_fd_benchmark_20261121.json` — **31** par gospodarz/gość (dokumentowane obserwacje z publicznych stron Premier League / Opta) odpowiadających źródłowym `source_record_id` z `data/github_models/verified_events.json`. Czwarty, odrębny typ dowodu to mecz Newcastle–Liverpool, gdzie wcześniejszy rejestr potwierdzał wyłącznie sumę fauli — nie wprowadzamy fałszywych danych per drużyna.

Dodano `github_models/opta_fd_reconciliation.py`, `tests/test_opta_fd_reconciliation.py` i `.github/workflows/multimodel-opta-crosscheck.yml`: test przetwarza autentyczny plik `verified_events.json` z **run 44703910677**, odporny na powtórzone ID i brakujące rekordy. Raport techniczny pokazuje osobno różnice fauli i żółtych kartek; nie jest to nowa niezależna kontrola wszystkich ręcznie podanych wartości OPTA, nie jest dowodem na oficjalne rozliczenie Superbet.

Na koniec dnia wynik GitHub Actions powinien zostać odnotowany poniżej, z numerem run i liczbą rozbieżności, zamiast z góry deklarować PASS.

### Priorytety po obecnej weryfikacji

1. Nie uruchamiać ponownie płatnego endpointu `settlements` w tym samym stanie bez wyjaśnienia serwerowych HTTP 500. Przygotować dla dostawcy cztery `fixtureId`, czasy, parametry bez klucza i identyfikatory linii `Bookings`; uzyskać informację, czy `playerId=0` jest obsługiwane.
2. Utrzymać rozdzielenie `bookings` od żółtych, czerwonych i punktów kartkowych — brak rozliczonego kuponu, brak jednostki.
3. Rozszerzać próbę OPTA **poza Premier League**, zachować per-team wartości, okres i zdarzenia po końcowym gwizdku. Próba 32 jest wygodnościowa; nie usprawiedliwia wdrożenia w innych ligach.
4. Obserwować nowe rzeczywiście zakończone mecze w SHADOW; na końcu oddzielać kursy historyczne od rzeczywistych wygranych i nie włączać kalibracji automatycznie.

### Wynik automatycznego odtworzenia archiwum — 21.11.2026, 15:09 UTC

- [GitHub Actions run 44917662068](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44917662068) **SUCCESS**; 6/6 testów poprawności, brak płatnych wywołań OddsPapi.
- Bezpośrednio porównano **31** zapisanych w benchmarku ręcznie zweryfikowanych par gospodarzy/gości z rzeczywistym niezmienionym plikiem `verified_events.json` z archiwum run 44703910677: **0 różnic fauli** i **0 różnic żółtych kartek**.
- Liczba 32 w wcześniejszym rejestrze obejmuje również **jedno dodatkowe porównanie tylko sumy fauli** Newcastle–Liverpool. Nie dodawać go do licznika par, bo nie mamy w tej samej tabeli obu oddzielnych wartości.
- Rezultat niezależnego sprawdzenia **spójności danych z archiwum**, nie pozyskanie 31 nowych wartości OPTA, i w żadnym przypadku nie potwierdzenie jednostki `Bookings` u Superbet.
- Techniczny artefakt `multimodel-opta-fd-archive-crosscheck` zawiera `OPTA_FD_RECONCILIATION.json` z parami źródłowymi i różnicami; 2 główne PDF nie uległy zmianie.

### Zakończenie bieżącej realizacji i odczyt końcowy — 21.11.2026

- **PR #77 scalony do `main`**: https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/77
- **Ostateczny workflow na głównej gałęzi: PASS** https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44917754853 — 31 par z zamrożonego archiwum, 0 rozbieżności fauli i żółtych, bez wywołań OddsPapi. Odrębna 32. obserwacja nadal dotyczy tylko sumy fauli.
- **Zewnętrzna przeszkoda**: cztery HTTP 500 z API OddsPapi; brak skutecznych `Settlements`. Utworzono [issue #78](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/78) z czterema identyfikatorami, godzinami UTC, pytaniem o `playerId=0`, katalog i jednostki Bookings. Nie wysłano wiadomości do dostawcy; zgłoszenie do wsparcia jest oddzielnym krokiem otwartym.
- **Nie przeprowadzono** kolejnych płatnych wywołań po pilotażu; ostatni widoczny stan 66/250 pochodzi z godz. 07:34 UTC, nie jest bieżącym odczytem.
- **Otwarta lista po ponownym przeglądzie:** (1) dostawca musi wyjaśnić 500/Book­ings i dane wypłat; (2) analiza fauli poza Premier League, z niezależnym licencjonowanym źródłem OPTA; (3) uzupełnienie danych zdarzeń czerwonych/po gwizdku przed przelicznikiem kartek; (4) kolejne niezależnie rozliczone prognozy SHADOW; (5) dopiero kalibracja na odpowiednio dużej próbie.
- **Utrzymane blokady:** nie utożsamiać `Bookings` z HY/AY, nie utożsamiać HF/AF ze wszystkimi źródłami OPTA, nie nazywać statusu OddsPapi oficjalną wypłatą Superbet. Model A/B/C i SHADOW, dwa PDF, minimalny rzeczywisty kurs 1,20, próg punktowy 67/100 nieobowiązkowy — bez zmian.


## Potwierdzenie i eskalacja Bookings do OddsPapi — 21.11.2026

- Wysłano z połączonego konta Gmail wiadomość do zweryfikowanego oficjalnego adresu pomocy `support@oddspapi.io`; temat: **OddsPapi v4 /settlements — four HTTP 500 errors and Superbet Bookings settlement-unit clarification**.
- Poproszono o potwierdzenie: sposobu obliczania `Bookings - Over Under Full Time` dla Superbet (żółte, czerwona bezpośrednia, wykluczenie po drugiej żółtej), wyłączeń kartek sztabu/rezerwowych/po gwizdku, prawidłowości `playerId=0` w `/v4/settlements`, przyczyny czterech odpowiedzi HTTP 500 oraz wpływu tych błędów na wykorzystany limit.
- Zgłoszenie powiązano z [issue #78](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/78), komentarz ID `7064746778`; **czekamy na stanowisko źródłowe**. Nie ujawniono API key.
- Oficjalna dokumentacja endpointu określa `playerId` jako **opcjonalny**, a `500 INTERNAL_ERROR` jako błąd po stronie dostawcy mogący wystąpić nawet dla prawidłowego żądania: https://oddspapi.io/us/docs/get-settlements i https://oddspapi.io/fr/docs/errors .
- Dostawca potwierdza rodzinę rynków `Bookings – Over Under Full Time`, ale publiczna dokumentacja nie podaje dokładnego sposobu liczenia zdarzeń dla konkretnego Superbet; nie wywodzić rozliczenia tylko z nazwy rynku: https://oddspapi.io/blog/corners-cards-odds-api/ .
- **Status techniczny:** `Bookings` niezatwierdzone do oficjalnego rozliczania; brak nowych płatnych testów, modeli A/B/C, SHADOW, limitu ceny 1,20 i dwóch PDF nie zmieniano. Po odpowiedzi sprawdzić jej treść, uzupełnić mapowanie jednostek i testy rozliczania tylko dla potwierdzonych zdarzeń.

## Diagnoza rozliczania historycznych SHADOW — 21.11.2026, kolejny przegląd

**Wniosek:** bazowy moduł `github_models.shadow_audit.settle_one`, `github_models.priced_shadow_settlement.settle_quotes`, `github_models.settlement.matching_outcomes` i automatyzacja auditów **istniały już wcześniej**. Nie należy przepisywać ich od podstaw. Główny problem zaobserwowany dzisiaj to **zbyt wczesne oznaczanie brakującego źródła jako `unresolved`**, a nie potwierdzone błędne dopasowanie meczu.

### Udokumentowane dane wejściowe

1. Faktycznie pobrano artefakt `oddspapi-rolling-audit` z udanego runu [44850299149](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44850299149), z datą audytu **2026-11-21T01:32:26Z**. Plik `PRICED_SHADOW_SETTLEMENT.json`: **200 wycenionych prognoz** w **43** meczach; **180 `pending`**, **20 `unresolved`**, **0 `settled`**. Wszystkie 20 mają `reason=no_exact_final`, dotyczą dokładnie **czterech** spotkań z 20 listopada (Red Star–Pau, Guingamp–Rodez, Verona–Cesena, Barnsley–Sheffield Wednesday). Pozostałe 180 występują w meczach z 21, 22 i 24 listopada, które w chwili audytu jeszcze się nie rozpoczęły.
2. Niezależny `source_manifest.json` z tego samego uruchomienia raportuje **88/88 udanych pobrań** piłkarskich CSV, 4 sezony **2023/24–2026/27**. Brak rozliczenia nie wynika z całkowitego braku sezonu 2026/27.
3. Z osobnego późniejszego archiwum modelu (run [44918574707](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44918574707)) pobrano `data/github_models/verified_results.json` utworzony 21.11 o 15:22 UTC: **42 472** rekordy, **0** rekordów dopuszczonych do rozliczenia z datą **20.11.2026**.
4. Przyczyna: importer `github_models.public_results.parse_csv` jawnie odrzuca rekordy, dla których `completed_bound = match_date (00:00 UTC) + 2 dni` nie nastąpiło przed czasem obserwacji. Jest to świadome zabezpieczenie przed przedwczesnym wykorzystaniem lub przyjęciem wyników i uniemożliwia rozliczenie 20 listopada już 21 listopada. Najwcześniejsza granica dla daty **20.11** wynosi **22.11.2026 00:00 UTC**; źródło CSV musi ponadto faktycznie zawierać zakończony mecz. Nie wnioskujemy z tego, że 22.11 na pewno będą wyniki.
5. Historyczny `REPLAY_AUDIT.json` w tym samym 01:31 UTC runie ma odrębnie **727** unikalnych zapisanych cen A/B/C: 674 przyszłe, 53 nierozstrzygnięte i 0 rozliczonych. Nie sumować tego z 200 SHADOW — to różne populacje.

### Zmiany naprawcze

- `github_models/priced_shadow_settlement.py`: po próbie uzyskania prawdziwego niezależnego wyniku, jeśli `no_exact_final` występuje przed upływem bezpiecznego **48-godzinnego bufora od rozpoczęcia**, nadajemy status **`pending`** i jawny powód `independent_result_publication_grace_48h`. Jest to wyłącznie etykieta diagnostyczna: kod nadal próbuje rozliczyć prawdziwy dostępny wynik **od razu**, niezależnie od bufora. Po buforze brak dokładnego wyniku pozostaje `unresolved/no_exact_final`, a błędy identyfikacji nie są maskowane.
- Nowe zagregowane pola `status_reason_counts` i `distinct_fixtures_by_status` w technicznym `PRICED_SHADOW_SETTLEMENT.json` pozwalają odróżnić oczekiwanie na publikację od rzeczywistej nieweryfikowalności. Nazwa schematu zostaje bez zmiany i starsze czytniki mogą pominąć te nowe pola.
- `tests/test_priced_shadow_settlement.py`: test udowadnia relabel 20.11 przy audycie 21.11 oraz zachowanie `unresolved` po buforze; istniejący test wcześniej potwierdził obliczenia z realnego wyniku.
- `github_models/unified_output.py`: drugi użytkowy PDF wyświetla osobno liczbę oczekujących z 48-godzinnego bufora i ostrzeżenie, że bazowe SHADOW może nadal oznaczać opóźnione wyniki jako `unresolved`.
- `.github/workflows/oddspapi-audit.yml`: rozszerzenie wyzwalacza na zmiany kodu klasyfikacji, aby po scaleniu odświeżyć audyt realnymi CSV bez nowych zapytań do OddsPapi.

### Granice potwierdzenia i następne działania

- [ ] Potwierdzić **CI na `main`** dla nowych testów i automatycznego audytu; zapisać numer runu i wynik, nie dopisywać go z góry.
- [ ] Po następnej publikacji CSV (najwcześniej 22 listopada dla 20 listopada) sprawdzić, czy 4 zakończone spotkania rozliczają się niezależnie; jeśli nie, zebrać dokładne przyczyny `unresolved` i dopiero wtedy naprawiać mapowanie drużyn / krajów / dat.
- [ ] Przeanalizować osobno 53 nierozstrzygnięte pozycje A/B/C z `REPLAY_AUDIT`, z tym samym uwzględnieniem daty publikacji, bez mieszania ich z SHADOW.
- [ ] Wydzielić ewentualnie późniejszy status `source_lag` także w bazowym module SHADOW, ale dopiero po testach w jego **odrębnej** gałęzi. Nie zmieniać nieprzetestowanych źródeł zamrożonych prognoz i nie ruszać wag.
- [ ] Utrzymać osobny problem `Bookings`/OPTA — nie ma związku z brakiem finalnych bramek w terminie 48 h.
- [ ] Kalibracja nadal wymaga niezależnie rozliczonych meczów; statusy `pending` i `unresolved` nie są ani trafieniami, ani przegranymi.

**Stabilne zasady:** dwie końcowe PDF, minimalny faktyczny kurs 1,20, brak obowiązkowego filtra punktowego 67/100, żadnych fikcyjnych kursów lub ROI, brak zmian wag i prognoz produkcyjnych. Wprowadzona poprawka nie kosztuje żadnych dodatkowych jednostek OddsPapi.

### Wdrożenie klasyfikacji opóźnionych wyników — 21.11.2026, 18:11 UTC

- **PR #79 scalony do `main`**: https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/79
- Testy regresyjne na gałęzi [44934084567](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934084567): **21/21 PASS**. W pierwszym podejściu [44934035001](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934035001) test ujawnił nadpisywanie powodu `independent_result_publication_grace_48h` przez `no_exact_final`; poprawiono `setdefault('reason',...)` i udokumentowano pomyślny ponowny przebieg.
- Po scaleniu GitHub uruchomił na `main` trzy zadania: test zgodności rynków [44934125602](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934125602), dwa raporty PDF [44934125551](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934125551), niezależny nocny audyt z archiwów [44934125549](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934125549). Ich końcowy status wymaga osobnej weryfikacji; nie traktować samego startu jako PASS.
- W `priced_shadow_settlement` zaktualizowano wyłącznie diagnostyczne statusy 20 nierozliczonych prognoz z czterech meczów 20 listopada, pod warunkiem że wynik nie jest jeszcze dostępny. Żaden wynik nie został dopisany, nie zmieniła się trafność, nie wyliczano nowego ROI.
- Pozostałe trudniejsze zadania (53 nierozstrzygnięte wpisy A/B/C z wcześniejszego `REPLAY_AUDIT`, wyniki po zakończeniu 48-godzinnej ochrony, przeliczniki `Bookings`, pozostałe ligi) nadal są otwarte i wymagają odrębnych dowodów.

### Wyniki testów po scaleniu — 21.11.2026, 18:11 UTC

- [GitHub Actions 44934125602](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934125602): **SUCCESS na `main`**, 21/21 regresji, analiza 19 449 rzeczywiście zapisanych ofert rynku, wszystkie bramki bezpieczeństwa PASS.
- [GitHub Actions 44934125551](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934125551): **SUCCESS na `main`**, dokładnie dwa PDF: prognozy (18 stron) i audyt (2 strony), dzień 21.11, 68 meczów, 170 A/B/C, 288 SHADOW, 3 ceny bez dopisywania kursów; nowe opisy nie łamią generatora.
- Niezależny przegląd `oddspapi-audit` [44934125549](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44934125549) został uruchomiony automatycznie po zmianie kodu; wynik powinien być oceniony oddzielnie, nie wliczać uruchomionego zadania jako ukończonego.
- Kluczowe: **nie ma nowych wygranych ani przegranych do wyliczenia z daty 20.11 na dzień 21.11** w konserwatywnym źródle niezależnym. Same oznaczenia pending/no_exact nie podnoszą skuteczności modelu i nie zmieniają zbioru prognostycznego.

## Etapy 1–5 wykonane równolegle — 23.11.2026, przegląd i wdrożenie audytu

Zakres: **MultiModel repo `kb-score-model`**, nie KB Score 3.0. Ostatni potwierdzony przed zmianami audyt: [GitHub #45090939091](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45090939091), 23.11 godz. 00:50–01:08 UTC. Wynik wyjściowy: SHADOW **501 wycenionych typów / 108 meczów**, 481 `pending`, **20 `unresolved:no_exact_final` z czterech meczów 20 listopada**, 0 `settled`. A/B/C replay: **1330 unikalnych wycenionych pozycji**, 657 `pending_future`, 673 `unresolved` (568 `no_exact_verified_outcome`, 105 `no_verified_final_yet`), 0 `settled`. To **dwie różne próbki**, nie sumować ich.

### 1. Niezależne wyniki i naprawa przepływu SHADOW

Znaleziono i udokumentowano cztery faktycznie zakończone mecze:
- **Red Star–Pau 2:1**: oficjalny [raport Red Star](https://www.redstar.fr/2026-11-21/les-pros/red-star-fc-pau-2-1/), wtórnie FBref. Uwaga: część agregatorów podawała 1:1; wybrano potwierdzony raport klubu i zgodny wynik FBref, nie wpis z niezweryfikowanego agregatora.
- **Guingamp–Rodez 1:3**: raport [Centre Presse](https://www.centrepresseaveyron.fr/sports/resultats-sportifs/football/ligue-2/rencontre/548038/guingamp-rodez) oraz FBref.
- **Hellas Verona–Cesena 0:2**: [Lega B](https://www.legab.it/seriebkt/calendario/2026-2027/stagione-regolare/12) i [oficjalny raport Verona](https://www.hellasverona.it/news/serie-bkt-2026-27-al-bentegodi-passa-il-cesena?cat=669).
- **Barnsley–Sheffield Wednesday 1:2**: [EFL](https://www.efl.com/news/2026/november/20/lowe-double-sees-sheffield-wednesday-win-at-barnsley/) i [oficjalny raport Sheffield Wednesday](https://www.swfc.co.uk/news/2026/november/20/report---barnsley-v-wednesday-/).

Rejestr dowodów: `data/github_models/independent_final_evidence_2026-11-20.json` — wynik, dokładne źródła URL, niezmienne `fixture_id`, kraj, liga, natywne identyfikatory drużyn i kickoff z zamrożonego PitchAPI. Skrypt `github_models/independent_final_score_bridge.py` potwierdza zgodność z oryginalnym archiwum, wymaga dwóch różnych domen i zakończenia spotkania, porównuje istniejące niezależne wyniki pod kątem sprzeczności, a **czas pierwszego odczytu ustala na moment wywołania**. Źródła dodawane są **wyłącznie do późniejszego audytu, nigdy do historycznego wejścia prognoz**. W archiwum znajdują się izolowane przebiegi smoke bez identyfikatorów drużyn: nie są dowodem tożsamości i są pomijane; rozbieżne kompletne rekordy są blokowane. Brak domniemanej wypłaty bukmachera.

### 2. Naprawa rozliczania cen A/B/C bez przepisywania modelu

Zachowano kod oryginalnego `github_models.oddspapi_replay_audit`, `market_settlement`, `shadow_audit` i zamrożone kursy. W `.github/workflows/oddspapi-audit.yml` źródło z czterema dokładnie zweryfikowanymi wynikami jest dodawane **po pobraniu niezależnych CSV**, następnie jeden replay A/B/C i SHADOW wykorzystuje tę samą rzeczywistą historię. Umożliwia to matematyczne rozliczenie wyłącznie obsługiwanych rynków (1X2/gole, BTTS i azjatycki handicap ±1,5) dla poprawnie dopasowanego spotkania; faule i kartki bez pełnej zgodności pozostają zablokowane.

Błędy początkowe rozdzielone: (a) wyniki zakończonych spotkań niewidoczne w źródłowym CSV, (b) rynki bez potwierdzonej jednostki, (c) opóźnione publikacje, (d) przyszłe spotkania. Oznaczeń `pending`/`unresolved` nie wolno uznawać za przegrane. Prawdopodobieństwa i pierwsze ceny przedmeczowe pozostają identyczne.

### 3. OddsPapi / Bookings — dalsza kontrola

23.11 sprawdzono połączony Gmail pod kątem odpowiedzi `from:support@oddspapi.io after:2026/11/20`: **brak otrzymanej odpowiedzi**. Otwarte [issue #78](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/78) dokumentuje cztery płatne HTTP 500 oraz pytania o jednostkę `Bookings` i `playerId=0`. Nie wykonano nowych płatnych zapytań. **Bookings, faul zawodnika/meczu, OPTA/Superbet payout — nadal niepromowane**. Kolejny test API dopiero po potwierdzeniu przez dostawcę, z budżetem i bez automatycznego ponawiania błędów 5xx.

### 4. Rozszerzenie OPTA poza Premier League — rzeczywisty poziom dowodu

Poprzedni audyt [44917754853](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/44917754853) potwierdził zgodność archiwum z **31 odnotowanymi parami Premier League**, 0 rozbieżności. To nie dowód dla innych lig. Sprawdzono obecnie źródła oficjalne Serie B (Lega B, Hellas Verona), Ligue 2 (Red Star), League One (EFL). Oficjalny komunikat Hellas Verona jawnie przypisuje statystyki przedmeczowe `Opta – Stats Perform` (https://www.hellasverona.it/en/news/serie-bkt-2026-27-veronacesena-stats-and-where-to-watch-the-match?cat=2), ale **nie publikuje zweryfikowanych po meczu liczebności fauli gospodarze/goście**. Zapisano `research/multimodel/non_pl_opta_source_inventory_20261123.json`: **0 dodatkowych zweryfikowanych meczów OPTA spoza PL**. Nie podmieniano wartości z nieopisanych agregatorów na OPTA; nadal blokada porównania z faulami u bukmachera.

### 5. Bramka gotowości do kalibracji (bez zmian wag)

`github_models/multimodel_calibration_gate.py` zapisuje **oddzielnie A/B/C i SHADOW**, diagnostykę na bazie minimum **20 odrębnych zakończonych meczów**, dopiero od około **100** meczów przegląd formalny, i osobne warunki udokumentowanego holdoutu oraz payoutów. Nie sumuje skorelowanych linii z jednego meczu jako niezależnych próbek. Niezależnie od liczby prognoz `calibration_authorized=False`, `model_weights_changed=False`. Publikuje tylko techniczne `MULTIMODEL_CALIBRATION_READINESS.json` w istniejącym artefakcie audytu, bez trzeciego użytkowego PDF. Pozostają dwa PDF, kurs od 1,20 i brak obowiązkowego progu punktowego 67/100.

### Testy i wdrożenie

- [PR #80](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/80), testy zaufanego źródła i archiwalnych ofert bez płatnych zapytań.
- [CI na oryginalnym archiwum, pierwszy poprawny przebieg](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45137638541): **29/29 testów PASS**, **24 rozliczenia testowe SHADOW** z 4 spotkań z odrębnego zweryfikowanego wyniku. Liczba 24 obejmuje wszystkie prognozy w próbie testowej, nie tylko wycenione kupony z rzeczywistego audytu.
- Dodatkowe testy przeciw pełnej historii ponad 42 tys. rekordów i główny produkcyjny cykl 1X2/gole/BTTS/AH wymagają końcowego sprawdzenia. Status `settled` w dotychczasowej produkcji pozostaje 0 dopóki nie ma nowego pomyślnego raportu. Nie nazywać samego PR lub PASS testowego dowodem aktualizacji produkcji.

**Otwarte po pięciu krokach:** (1) przyjęcie nowej historii przez pełny replay bez konfliktów nazw, (2) potwierdzenie liczby naprawdę rozliczonych w najnowszym audycie, (3) wypłaty Superbet/Book­ings po odpowiedzi OddsPapi, (4) liczby fauli OPTA z innych lig, (5) odpowiednia liczebność próby i niezależny holdout. Te zależności nie uzasadniają zmiany wag dzisiaj.

### Końcowy wynik pełnego audytu produkcyjnego — 23.11.2026, 08:41 UTC

**WYKONANE i potwierdzone w GitHub Actions:** https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45137989936 — **SUCCESS**. Dane wynikowe odczytano bezpośrednio z faktycznie opublikowanego artefaktu `oddspapi-rolling-audit` ID **14802141037**. Nowy score bridge: `CURATED_FINAL_EVIDENCE=4`, **4** rzeczywiście nowe niezależne zakończone wyniki, `not_backdated=true`, brak potwierdzonej wypłaty bukmachera. Odpowiadają dokładnie czterem źródłowo zweryfikowanym meczom z 20 listopada; źródła i niezmienione identyfikatory zapisane w `outcomes/independent_final_bridge_manifest.json`.

**A/B/C replay** (`REPLAY_AUDIT.json`, 12 archiwów, 6229 zachowanych notowań, 1330 unikalnych wycenionych propozycji):
- **30 `settled` z dokładnie 4 różnych meczów**: 8 zakładów `1X2`, 22 zakłady bramkowe `goals`; kurs co najmniej 1,20, przyjęty ze źródłowej migawki przed meczem, nie ustalony retrospektywnie.
- **657 `pending_future`**, **643 `unresolved`**, w tym 546 `no_exact_verified_outcome` i 97 `no_verified_final_yet` (w stosunku do 673 nierozstrzygniętych sprzed zmiany poprawnie rozliczono 30). Nie traktować 643 jako przegranych i nie scalać przyczyn z kategoriami niezweryfikowanych fauli/kartek. `market_agreement_test`: jedynie 4 różne zakończone mecze, decyzja `NOT_ENOUGH_INDEPENDENT_SETTLED_MATCHES`.
- Diagnostyka `model_only`: 30 powiązanych wycenionych pozycji z 4 meczów, trafność 40%, Brier 0,161804 i log loss 0,503424; liczby nie mają wystarczającej mocy do porównania modeli. Symulowana stopa zwrotu z historycznych kursów jest czysto hipotetyczna, bez potwierdzenia wypłat Superbet, opłat, podatku i bez niezależności typów.

**SHADOW replay** (`PRICED_SHADOW_SETTLEMENT.json`, 4 poprawnie połączone archiwa, 501 unikalnych rzeczywistych wycenionych ofert w 108 meczach):
- **20 `settled` z tych samych 4 spotkań**, w tym **8 BTTS** oraz **12 handicapów azjatyckich ±1,5**. 5 propozycji na mecz, każda z rzeczywistą archiwalną ceną; **nie jest to 20 niezależnych próbek**.
- **481 `pending`**, w tym 175 oczekuje na publikację źródła końcowego w okresie buforowym, 306 przed rozpoczęciem. **0 `unresolved`** w tym przebiegu; nie oznacza to automatycznego rozliczenia wszystkich meczów po zakończeniu bufora.
- W każdej z obu kategorii wstępne 50% trafności; Brier 0,202472 (BTTS) i 0,147662 (AH), log loss 0,597137 i 0,483271. Te wartości **wyłącznie opisowe, korelowane, próba 4 meczów**; bez zmian modelu, ewaluacji wypłat i rzekomego edge.

**Kalibracja:** `MULTIMODEL_CALIBRATION_READINESS.json`: A/B/C 30 pozycji, SHADOW 20, ale **4 odrębne mecze w obu próbach**; minimum 20 do diagnostyki i 100 do przeglądu **NIEOSIĄGNIĘTE**. `calibration_authorized=false`, `model_weights_changed=false`, `holdout_evidence_available=false`, `bookmaker_payout_confirmed=false`. Liczba `conservative_max_distinct_fixtures=4` jest konserwatywną **dolną granicą liczby unikalnych meczów łącznej próby** (max liczności obu podzbiorów), nie matematyczną górną; dla tych konkretnych wyników z tych samych czterech fixtureId suma unikalnych nadal wynosi 4.

**Stabilność techniczna:** https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45137990035 — testy na `main` **29/29 PASS**, rozliczenia w produkcji bez błędów, brak nowych płatnych wywołań OddsPapi, `PRICED_SHADOW_BROKEN_GATES=0`. Artefakt audytu zawiera wyniki techniczne w JSON oraz dotychczasowy audyt PDF; nie wygenerowano trzeciego użytkowego raportu. Opis `hit rate` i ROI nie jest twierdzeniem o przewadze nad bukmacherem.

**Status pięciu kroków po wdrożeniu:** (1) **zamknięto cztery dokładne brakujące wyniki** i rozliczono ich ceny; (2) **zakończono audyt A/B/C**, nadal 643 nierozstrzygnięte pozycje innych meczów/rynków wymagają dowodu; (3) **OddsPapi nadal bez odpowiedzi**, otwarte issue #78, brak nowych zapytań; (4) **OPTA poza PL niepotwierdzone per-team**, świadomie nie promowano fauli; (5) **bramka kalibracyjna przetestowana i działająca, STOP dla wag** z powodu 4<20<100. Kolejny priorytet: systematyczne rozliczanie kolejnych zakończonych meczów i źródłowa weryfikacja rynku Bookings, a potem prospektywny holdout.

## Rozszerzenie 1–5 w uzgodnionej kolejności — 23.11.2026

Polecenie: najpierw **podwójna szansa**, potem **linie bramek i rożnych**, następnie **faule i kartki**, dopiero na samym końcu **strzały ogółem i celne**. Wszystkie zadania dotyczą MultiModelu `karolbarankiewicz1984-ui/kb-score-model`. Zasady: wyłącznie rzeczywiste, zarchiwizowane kursy Superbet >=1,20; brak obowiązkowej oceny 67/100; nie zmieniać wag ani historii zamrożonych predykcji; brak dodatkowych płatnych prób OddsPapi.

### Etap 1. Podwójna szansa 1X / X2 / 12 — KOD SCALONY DO SILNIKA

- [x] [PR #81](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/81) scalony do **`codex/multimodel-v2`**, czyli źródła używanego w codziennym workflow A/B/C. W `github_models/abc_filter.py` dodano `market=double_chance` i dokładnie trzy wybory: `1X=p_home+p_draw`, `X2=p_draw+p_away`, `12=p_home+p_away`. Sumowanie *oddzielnie* we wcześniej zamrożonych Elo i Dixon–Coles, potem konserwatywne minimum obu wartości. Zachowano istniejące ograniczenie różnicy modeli maks. 10 punktów procentowych i progi A/B/C; nie utożsamiano skorelowanych wariantów z niezależnymi próbkami.
- [x] `abc_settlement.py`: niezależne rozliczenie `1X`, `X2` i `12` na podstawie tego samego wiarygodnego wyniku końcowego, którego używa `1X2`. Brak wyników → unresolved, nie przegrana. Kod tabel PDF `abc_report.py` i `abc_chronological_pdf.py` drukuje polskie nazwy, a dwa użytkowe PDF obsługuje `main/github_models/unified_output.py`.
- [x] [Testy na archiwum A/B/C, run 45220508059](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45220508059): **8/8 PASS**; 457 wierszy wariantów A/B/C `double_chance` na źródłowych danych, dla podzbioru 20 rozegranych w przyszłości spotkań; 0 wywołań bukmachera. [CI po scaleniu do gałęzi silnika, run 45220830774](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45220830774) SUCCESS.
- [x] Potwierdzono w **rzeczywistym archiwum OddsPapi** z 22.11.2026 nazwę `Double Chance Full Time`, `marketType=doublechance`, `period=fulltime`, `handicap=0`, dokładnie trzy strony `1X`, `2X`, `12`. `2X` u dostawcy jest jawnie przemapowane na kanoniczne `X2` modelu. Należy odróżniać ten rynek od odpowiedników `p1` i `p2`.
- [x] [PR #83](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/83) scalony do `codex/oddspapi-odds-layer`. Dokładne porównanie dopuszcza tylko kompletną trójkę ze wspólnym `market_id`, stałym `fixtureId`, stemplem czasu dostawcy sprzed kickoff, bez propozycji gracza, przy braku błędów dat. Nie wylicza kursów z `1X2` i nie dopisuje ceny, której w archiwum nie ma. `oddspapi_replay_audit.py` potrafi rozliczać dopasowaną podwójną szansę jako niezależną obserwację wyniku, a NIE wypłatę na realnym kuponie.
- [x] [CI OddsPapi run 45222743135](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45222743135): **4/4 testy PASS**, na zapisanych już ofertach **163** dopasowane typy DC z **68 różnych meczów**, w tym **129** z kursami >=1,20. To stan zamrożonego archiwum z 22 listopada, NIE bieżąca oferta, NIE rekomendacje ani 129 niezależnych historii rozliczeń. Zero nowych płatnych zapytań. Po aktualizacji `oddspapi-daily.yml` używane będzie przetestowane źródło z SHA `f9aa94343efff7911fddcf5957b31884e150fc31`; usunięto automatyczne uruchamianie płatnego kolektora na sam `push` zmiany workflow (zostawiono cykl po A/B/C i ręczny dispatch).

### Etap 2. Dodatkowe linie bramek i rożnych — KOD SCALONY DO SILNIKA

- [x] `github_models/event_markets.py` `THRESHOLDS`: bramki **0,5 / 1,5 / 2,5 / 3,5 / 4,5**, rożne **6,5 / 7,5 / 8,5 / 9,5 / 10,5 / 11,5**. Ten sam wcześniej oceniony Poisson, te same liczby zdarzeń, bez dodawania informacji z przyszłości i bez zmian obecnych linii fauli/kartek. Tylko linie niecałkowite; brak ignorowanych zwrotów przy liniach całkowitych.
- [x] Na testowym, rzeczywistym podzbiorze 20 zamrożonych spotkań wygenerowano **406 wierszy event-market** z nowymi liniami. Wrażliwa walidacja źródła nadal wymaga minimum 60 meczów w lidze i po 8 dla obu drużyn; brak danych oznacza blokadę, a nie wymyśloną prognozę. 8/8 testów przebiegło pomyślnie.
- [x] Ekspozycja w 7-dniowych raportach `ABC` odbywa się przez istniejący, zamrożony generator. Dwudokumentowy generator `main` zna teraz `double_chance`, nowe linie liczbowo nie wymagają osobnego parsera.

### Etap 3. Faule — walidacja reguł ukończona, źródłowa zgodność NIEPOTWIERDZONA

- [x] Oficjalny komunikat Superbet o piłce nożnej obowiązujący od **16.12.2025**: [Superbet — zasady](https://superbet.pl/wiki/oficjalny-komunikat-nr-06-2022-z-dnia-18-11-2024-r). Rozliczane są **wyłącznie przewinienia odgwizdane przez sędziego**; faule przy zastosowaniu przywileju korzyści nie są liczone. To ograniczenie należy uwzględnić przed promocją `fouls`.
- [x] Superbet w [komunikacie OPTA obowiązującym od 29.04.2026](https://superbet.pl/wiki/oficjalny-komunikat-nr-02-2022-z-dnia-091122) podaje oficjalne statystyki OPTA jako główne źródło zdarzeń statystycznych. `HF/AF` z football-data.co.uk stanowi źródło wtórne i bez obserwacji OPTA nie wystarcza do oficjalnego rozliczenia Superbet.
- [x] `github_models/disciplinary_rules.py` wprowadza audyt wymaganych pól, w tym flagi fauli rzeczywiście odgwizdanych, wyłączenia przewagi, źródłowego identyfikatora OPTA, daty obserwacji i drużyn. Bieżący importer `HF/AF` nie posiada pełnej rekonstrukcji zdarzeń; `automatic_market_promotion=False`. To dowód ograniczenia danych, nie syntetyczna weryfikacja brakujących statystyk.
- [ ] Realny komplet par per-team OPTA dla innych lig niż Premier League nadal nie istnieje w repo; dotychczasowe 31 udokumentowanych par PL bez różnic nie dowodzi podobnej zgodności w innych krajach. Pozostaje zależność od licencjonowanego źródła lub ścisłego audytu na nowych źródłach.

### Etap 4. Kartki — walidacja reguł ukończona, Bookings NIEPOTWIERDZONE

- [x] Superbet: w rynku łącznej liczby kartek **żółta = 1, bezpośrednia czerwona = 2, wykluczenie po dwóch żółtych = 3 łącznie**; kartki sztabu, rezerwowych i po ostatnim gwizdku wyłączone, kartka w przerwie wymaga wznowienia gry przez zawodnika. Punkty kartkowe są inną jednostką, nie `HY+AY`.
- [x] `github_models/disciplinary_rules.py`: wymagane odrębne zdarzenia czerwonych / drugiej żółtej, status zawodnika, przerwy i końca spotkania; testowana arytmetyka z jednoznacznym odrzucaniem sprzecznych zdarzeń. Użycie wyłącznie w diagnostyce na testowych przypadkach, NIE jako rozliczanie faktycznych meczów z niepełnym `HY/AY`.
- [x] `github_models/market_rule_gate.py` raportuje źródła reguł i brakujące pola, wciąż wymaga zweryfikowanej jednostki `Bookings` OddsPapi. W PDF audytu pojawia się czytelna informacja o tym ograniczeniu.
- [ ] Brak odpowiedzi `support@oddspapi.io` (kontrola Gmail 23.11.2026), issue [#78](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/78): 4 wcześniejsze HTTP 500 dla `/v4/settlements`, nadal brak uzgodnionej jednostki `Bookings`, bez powtórzeń płatnych wywołań. Nie promujemy tego rynku mimo ustalonego oficjalnego sposobu liczenia kartek Superbet.

### Etap 5. Strzały ogółem i celne — CELOWO OSTATNI, NIEROZPOCZĘTY

- [ ] Nie implementować żadnych prognoz strzałów ani celnych przed spełnieniem kryteriów źródłowych fauli i kartek. Wymagany osobny, datowany, meczowy, przedmeczowo dostępny i niezależnie rozliczany zestaw zdarzeń, dokładny identyfikator rynku całego meczu oraz potwierdzenie jego zgodności z definicjami Superbet. Nie mylić strzałów zawodnika z sumą meczu.

### Ciągłość i wdrożenie

- `codex/multimodel-v2` jest silnikiem badawczym wywoływanym przez `main/.github/workflows/github-models-v2-daily-audit.yml`; nowe typy pojawią się **w następnej rzeczywiście wygenerowanej i zamrożonej prognozie**, nie są dopisywane do dawnych archiwów.
- `codex/oddspapi-odds-layer` jest adapterem kursów przypinanym przez `main/.github/workflows/oddspapi-daily.yml`; pin musi wskazywać przetestowany SHA z PR #83, bez kosztownego `push` dodatkowego pobrania. Zwykły codzienny cykl ma pozostać.
- Dotychczasowe dwa wynikowe PDF-y, granica kursu 1,20, bez zmian wag i brak twardej punktowej oceny 67/100 — bez zmian. Wszystkie szacunki `P` są badawcze i niekalibrowane; minimum 4 niezależnie rozliczonych meczów dotychczas nie usprawiedliwia zmian modelu.
- CI końcowe dla `main`, przyszłe archiwa i zewnętrzna walidacja fauli/kartek mają być raportowane osobno; nie utożsamiać testu syntetycznego z potwierdzonym rozliczeniem Superbet.

**Formalne zadanie na brakujące dowody:** [issue #84](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/84), otwarte 23.11.2026. Oddzielnie od istniejącego problemu dostawcy Bookings [#78](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/78). Do czasu dowodów na faul odgwizdany, event-level karty i źródło OPTA: `automatic_market_promotion=false`.

### Potwierdzenie na głównej gałęzi po scaleniu etapów — 23.11.2026, 17:05 UTC

- [PR #82](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/82) **MERGED do `main`**, commit `a0698dbec5ba4acc4030c2791bf3fe777287d3d6`. Załączniki zawierają też rejestry, testy źródeł OPTA/Bookings, oficjalne reguły fauli i kartek oraz oznaczenia 1X/X2/12 w dwóch użytkowych PDF-ach.
- [Market rules na `main`, run 45223679412](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45223679412): **SUCCESS, 36/36 testów PASS**, semantyczne bramki bezpieczeństwa PASS; zero dodatkowych wywołań OddsPapi.
- [Generator dwóch PDF na `main`, run 45223679448](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45223679448): **SUCCESS, dokładnie dwa otwieralne dokumenty (14 i 2 strony)**. Użyto ostatnich zgodnych, istniejących archiwów **OddsPapi run 45045069985** i **A/B/C run 45037233530** z 22 listopada. Nie mylić weryfikacji rendererów z opublikowaniem *nowych* prognoz i cen 1X/X2/12 — te pojawią się dopiero z następnego zasilenia według zwykłego harmonogramu.
- [Audyt historycznych cen, run 45223679417](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45223679417) ruszył na `main` i nadal trwał podczas ostatniego odczytu. Nie zakładać końcowego `success` ani wzrostu liczby rozliczeń bez jego artefaktu.
- [Issue #84](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/84) utrzymuje blokadę niezależnej walidacji OPTA poza PL i szczegółowych zdarzeń kartek. [Issue #78](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/78) nadal blokuje ustalenie jednostki OddsPapi Bookings oraz oficjalnego payout. **Strzały ogółem/celne pozostają nieimplementowane z wyboru użytkownika, jako ostatni etap**. Każde przejście do rekomendacji fauli/kartek wymaga dowodu źródłowego, a nie samego PASS testu syntetycznego.

### Aktualizacja po zakończonym audycie wieczornym — 23.11.2026, 17:21 UTC

Potwierdzono [run 45223679417](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45223679417), zakończony **SUCCESS**, artefakt `oddspapi-rolling-audit` ID `14844766150`. Wcześniejszy stan 4 zakończone mecze / 30 A/B/C / 20 SHADOW **zastąpiono nowszymi obserwacjami (nie łączymy ze starszym przebiegiem)**:

- `REPLAY_AUDIT.json`: **592 rozliczone wycenione prognozy A/B/C z 50 niezależnych spotkań**; 1330 unikalnych ofert w próbie, 81 nierozstrzygniętych (70 `no_exact_verified_outcome`, 11 `no_verified_final_yet`), 657 `pending_future`. Zakończone historyczne oferty obejmują 1X2, bramki i rożne; ceny archiwalne Superbet, bez potwierdzenia oficjalnej wypłaty.
- `PRICED_SHADOW_SETTLEMENT.json`: **175 rozliczonych typów SHADOW z 38 różnych meczów**: BTTS 76 (38 meczów, surowa trafność 50%), handicap ±1,5 99 (38 meczów, surowa trafność 32,32%); pozostałe 326 `pending`, w tym 20 oczekujących na final source w okresie buforowym i 306 przed kickoff. To różne typy z wielu tych samych spotkań, nie 175 niezależnych próbek. Brak 4xx/5xx dodatkowych płatnych żądań.
- `MULTIMODEL_CALIBRATION_READINESS.json`: **próg eksploracyjnej diagnostyki 20 meczów osiągnięty**, ale **formalny przegląd 100 różnych meczów jeszcze nie**; `holdout_evidence_available=false`, `calibration_authorized=false`, `model_weights_changed=false`. `conservative_max_distinct_fixtures=50` oznacza minimalną dolną granicę liczby meczów w łącznej próbie A/B/C i SHADOW, nie potwierdzony rozmiar sumy zbiorów.
- Przedmiot audytu 1X2/goals/corners to rynki z **wcześniej zamrożonych archiwów**. Nowe `double_chance` i dodatkowe linie muszą najpierw pojawić się w nowej, rzeczywiście prospektywnej prognozie i niezależnym audycie. Test dwóch PDF `45223679448` na *starszym* archiwum nie jest dowodem nowej produkcji z bieżącego dnia.
- Podgrupa `market_agreement_test` wybrała **116 skorelowanych pozycji z 50 meczów** (83,62% trafności w selekcji, symulowane gross ROI +12,77%); w odrębnych zbiorczych, nieselektywnych próbkach bramek/rożnych/1X2 gross ROI było ujemne. Wybór po fakcie, zależność typów i brak payout sprawiają, że **nie jest to dowód przewagi nad Superbet ani powód do podnoszenia wag**. Nie utrwalać eksperymentalnego progu 0,67 jako obowiązkowego filtra.
- **Następne działania:** (1) niezależny audyt jakości na 50 meczach, z Brier/log loss według rynku, sezonu, przedziału prawdopodobieństwa i zamrożenia; (2) zdiagnozowanie 70+11 nierozstrzygniętych prognoz bez automatycznej zamiany na przegrane; (3) weryfikacja pierwszych nowych 1X/X2/12 i linii 0,5/4,5 oraz 6,5/10,5/11,5 w kolejnym cyklu; (4) dowody OPTA dla fauli i event-level kartek oraz odpowiedź dostawcy Bookings (#84 i #78); (5) dopiero po >=100 meczach i niezależnym prospektywnym holdoucie rozważyć ponowną kalibrację. Strzały ogółem i celne na koniec, po zamknięciu dyscyplinarnych dowodów.

## Kontynuacja na polecenie użytkownika — 23.11.2026, godz. 19:33 Europe/Warsaw

**Polecenie:** „Zapisz w rejestr i rób co proponujesz”. Kolejność: (1) kontrola nowych 1X/X2/12, dodatkowych linii bramek i rożnych w codziennym 2-PDF i dopasowaniu prawdziwych kursów Superbet; (2) diagnoza i dalsze rozliczanie 81 nierozstrzygniętych rynków; (3) źródłowa walidacja fauli i kartek, ze szczególną uwagą na OPTA poza Premier League i jednostkę OddsPapi Bookings; (4) prospektywny audyt i kalibracja dopiero na odpowiedniej liczbie **niezależnych spotkań** z chronologią danych i holdoutem; (5) strzały ogółem i celne **dopiero po** źródłowej walidacji dyscyplinarnych. Nie wolno uruchamiać dodatkowych płatnych skanów OddsPapi, uzupełniać danych przyszłością, zmieniać wag ani utożsamiać wyniku matematycznego z oficjalną wypłatą.

**Pomiar wejściowy:** [historyczny audyt 45223679417](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45223679417), stan 23.11.2026 17:08–17:20 UTC: 12 archiwów A/B/C; 1 330 różnych wycenionych pozycji, **592** rozliczone z **50** różnych meczów, **81** nierozstrzygniętych (70 no_exact_verified_outcome, 11 no_verified_final_yet), 657 przyszłych; SHADOW **175** rozliczonych wycen z **38** meczów. To nie 767 niezależnych meczów. 50/100 na potrzeby przeglądu formalnego, 20/20 osiągnięte tylko dla wstępnej diagnostyki. Niezależnego prospektywnego holdoutu i oficjalnego potwierdzenia payout nie ma; calibration_authorized=false, model_weights_changed=false.

**Wykonanie i kryteria odbioru:** Aktualizować poniżej o rzeczywiste artefakty i status CI, odróżniać kod gotowy od *świeżego* raportu. Stare archiwa z 22.11 nie zawierają prognoz utworzonych po wdrożeniu rozszerzeń — nie wolno ich dopisywać wstecznie. Raport powinien zachować maksymalnie 3 pozycje na mecz w bloku najlepszych, zachowując różnorodność rynków i wskazania statusu rzeczywistego archiwalnego kursu. Wszystkie pozycje per mecz pozostają w pełnej tabeli. Rozliczanie powinno rozpoznawać brak dokładnego wyniku zdarzeniowego, nawet kiedy końcowy wynik bramkowy jest znany, ale nie zastępować go liczbą zero. Source gaps fauli i kartek muszą być wykazane na danych, a nie na syntetycznych wynikach.

**Status otwarcia:** w realizacji. Oddzielne issue [#84](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/84) zbiera wymagania licencjonowanych statystyk OPTA, [#78](https://github.com/karolbarankiewicz1984-ui/kb-score-model/issues/78) czeka na znaczenie OddsPapi Bookings.

### Implementacja i wyniki w bieżącej kontynuacji (23.11.2026)

**1. Raportowanie i nowe typy:**
- [x] W generatorze dwóch PDF poprawiono **normalizację linii 1X2**: brak linii w modelu ABC jest tym samym rynkiem, co OddsPapi `line=0`; dotychczas ten szczegół mógł ukrywać rzeczywiście zapisany kurs 1X2. `1X/X2/12` dopuszczają tylko linię brak/zero; rynki Over/Under zachowują ścisłe dopasowanie liczbowej linii.
- [x] Skrót maksymalnie 3 pozycji na mecz uwzględnia **różne rodziny rynków**, zanim wybierze drugą pozycję z tej samej rodziny. Wynik 1X2 i podwójna szansa to jedna rodzina (silnie skorelowane). Wysokie P nadal jest badawcze, kursy to zapisane i dokładnie dopasowane przedmeczowe Superbet. Wszystkie rynki bez zmian pozostają w sekcji pełnej.
- [x] Dzienny manifest (techniczny plik JSON, nie trzeci PDF) zapisuje rzeczywiście widziane typy 1X/X2/12, linie 0,5 i 4,5 bramek oraz 6,5/10,5/11,5 rożnych, liczbę dopasowanych ofert na rynek i przekrój najlepszych. `new_markets_observed` jest prawdą tylko, gdy obserwowane są nowe typy/linie; dla starszego archiwum jawny status `awaiting_fresh_market_output_or_source_coverage`. Nie powstają sztuczne prognozy lub kursy. `tests/test_multimodel_rollout_observation.py` sprawdza sortowanie i tożsamość linii.

**2. Nierozliczone pozycje:**
- [x] [PR #85](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/85) **scalony** do adaptera archiwalnego OddsPapi (`codex/oddspapi-odds-layer`), commit `db83245f2504c1d3b11159bb049d3199a0e9d820`. Dopisano wynikową listę identyfikatorów **naprawdę rozliczonych różnych spotkań** i pełne szczegóły nierozstrzygniętych wyborów `fixture_id/market/line/selection`; w przypadku braku dokładnej liczby zdarzeń diagnoza rozdziela `verified_final_score_exists_event_total_missing` od `independent_final_score_not_found`. Nie podmienia statusów, nie dopisuje fikcyjnego wyniku, nie wybiera lepszej ceny po meczu.
- [x] [CI #45241690368](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45241690368): 2/2 offline PASS; nowy audyt na `main` zostanie skierowany na dokładnie przetestowany SHA bez dodatkowych płatnych zapytań. Znane 70 i 11 pozostają statusem wejściowym, dopóki nowy rzeczywisty przebieg nie da dowodów zmiany.

**3. Faule i kartki, bez zgadywania jednostek:**
- [x] `github_models/disciplinary_source_coverage.py` oblicza **rzeczywiste**, wtórne pokrycie agregatów HF/AF oraz HY/AY per liga i kraj na podstawie odczytanych publicznych plików football-data.co.uk, z obsługą sprzecznych duplikatów, daty publikacji i brakujących par. Nie nazywa tych danych oficjalnym OPTA.
- [x] Nowy artefakt archiwalnego audytu `DISCIPLINARY_SOURCE_COVERAGE.json` podsumuje źródłowe statystyki, a w dwóch PDF-ach audytowych pokażemy pokrycie per liga z wyraźną blokadą. `official_opta_event_level_source_observed=false`; `market_promotion_allowed=false`; bez zgody na `Bookings = HY+AY`. Testy: `tests/test_multimodel_disciplinary_source_coverage.py`.
- [ ] Ostateczny dowód dla fauli/kartek nadal wymaga zewnętrznych, meczowych statystyk OPTA poza PL i odpowiedzi dostawcy OddsPapi co do jednostki Bookings. Zależności zapisane w #84 i #78; kod nie generuje fałszywej walidacji.

**4. Gotowość do kalibracji:**
- [x] `multimodel_calibration_gate.py`: zidentyfikowane rzeczywiste `settled_fixture_ids` A/B/C pozwalają teraz liczyć **dokładną sumę zbiorów** meczów A/B/C i SHADOW, bez podwójnego liczenia wspólnych spotkań. Dotychczasowa wartość `max(A,B)` jest wyraźnie nazwana konserwatywną **dolną granicą**, a nie górną.
- [x] Audyt wyświetli gotowość według rynku A/B/C, liczbę brakujących różnych meczów do przeglądu 100 oraz plan przyszłego holdoutu: chronologiczny podział całymi meczami, te same spotkania nie mogą wystąpić w treningu i walidacji, dane i kursy zamrożone przed kickoff.
- [ ] Wagi modelu i wybór kalibratora **bez zmian**. Niezależnego holdoutu nadal nie ma; samą liczbą 100 nie wolno zatwierdzać modelu.

**5. Strzały ogółem i celne:** odłożone na koniec, bez kodu prognozującego i bez sztucznego źródła.

**Wdrożeniowe testy i obserwacja kolejnego normalnego cyklu** są warunkiem końcowego potwierdzenia. Wspomniane testy na przykładowych rekordach nie są niezależnie rozliczonymi meczami. 0 dodatkowych płatnych wywołań OddsPapi.

### Potwierdzenie wdrożenia na main — 23.11.2026, godz. 19:55 Europe/Warsaw

- [PR #86](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/86) został scalony do main, commit `5f387c2b6e51593db3a3d4a45540ef6a1c9b6317`. Diagnostyka rozliczeń #85 jest wcześniej scalona do izolowanego adaptera OddsPapi, którego precyzyjnie przypięty kod pobiera bieżący workflow audytu.
- [Testy po scaleniu — Actions 45242940270](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45242940270) **SUCCESS, 49/49 PASS**, w tym blokady rynku Bookings/OPTA, rozliczeń i kalibracji (bez sztucznych wyników).
- [Dwudokumentowy raport po wdrożeniu — Actions 45242940478](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45242940478) **SUCCESS**, dokument prognoz 14 stron, audyt 2 strony. Źródłowe prognozy są nadal ze snapshotu 22.11; nie potwierdzono na nich jeszcze nowych 1X/X2/12, co jest prawidłowe i nie może być naprawiane wsteczną estymacją.
- [PR #87](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/87) **MERGED**, commit `b713cb73363deae10613b836036fb6d48c410cab`. Przyszłe manifesty pokrycia rynków zapisujemy jako osobny artefakt JSON **multimodel-market-rollout-evidence**, nie trzeci PDF. [Actions 45243378195](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45243378195): **SUCCESS**, dokładnie dwa PDF (14 i 2 strony) + osobny artefakt techniczny. Manifest z poprzedniego snapshotu 22.11 ma status `awaiting_fresh_market_output_or_source_coverage`, rzeczywiste, historyczne 16 wycenionych pozycji (4 BTTS, 2 rożne, 4 bramki, 6 handicap); nie zgłasza jeszcze 1X/X2/12 z nowego silnika.
- [Szczegółowy rolling-audit 45242940289](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45242940289) uruchomiony na main; na moment rejestracji **w trakcie** odtwarzania archiwów. Dopiero po sukcesie jego artefaktu wolno podać liczbę nowych rozliczeń, rzeczywisty podział braków i per-ligowe liczby HF/AF i HY/AY.
- **Wagi bez zmian; nadal nie ma źródłowo potwierdzonej równoważności OPTA dla fauli i OddsPapi Bookings dla kartek.** Strzały są celowo ostatnie. Kolejny normalny cykl A/B/C i Superbet powinien opublikować dopiero nową zamrożoną prognozę, której nowości można ocenić na utrwalonym manifeście.

### Stan zewnętrznego potwierdzenia Bookings — 23.11.2026 wieczór

Ponownie sprawdzono korespondencję Gmail: istnieje wysłane zgłoszenie „OddsPapi v4 /settlements — four HTTP 500 errors and Superbet Bookings settlement-unit clarification”, ale **brak odnotowanej odpowiedzi dostawcy**. Publiczny artykuł [OddsPapi — Corners & Cards API](https://oddspapi.io/blog/corners-cards-odds-api/) potwierdza ofertę rynku „Bookings – Over Under Full Time”, nie objaśnia jednak w sposób wystarczający **jednostki rozliczenia konkretnego produktu Superbet**. [Dokumentacja GET settlements](https://oddspapi.io/en/docs/get-settlements) opisuje endpoint, ale 4 wcześniejsze wywołania HTTP 500 nie potwierdzają faktycznej wypłaty. Nie przenosić zasad Betfair/Paddy Power na Superbet. Blokady kart i fauli, issue #78 i #84, pozostają otwarte; żadnego kolejnego zapytania płatnego nie wykonano w tej kontroli.


## 24.11.2026 — blokada cofniętej daty w dwóch PDF MultiModel

**Zgłoszenie użytkownika:** PDF z „propozycjami” z 22.11 został pokazany 24.11. Testowy replay nie jest bieżącym kuponem, nawet gdy techniczny job jest zielony. Przyczyną był brak kontroli aktualnej daty w `multimodel-two-pdfs.yml`, który przy uruchomieniu ręcznym lub przez push wybierał *ostatni udany* archiwalny run zamiast sprawdzać dzień publikacji. `unified_output.py` filtrował jedynie datę spotkania względem archiwum, bez odrzucania rozpoczętych już meczów.

**Zmiana na gałęzi `fix/multimodel-current-pdf-freshness-20261124`:**
- Dodano `github_models/report_freshness.py` z niezależną walidacją w strefie `Europe/Warsaw`: kolejka PitchAPI oraz zapisany `market_overlay.as_of_utc` muszą pochodzić z **dzisiejszej** daty, być dostępne przed chwilą publikacji i mieć najwyżej **6 godzin**; źródłowy snapshot kursów musi być po kolejce. Timestampy wymagają strefy czasowej.
- Z aktywnego PDF wyłącza się mecze rozpoczęte oraz mające mniej niż **5 minut** do rozpoczęcia. Jeżeli brak aktualnych źródeł albo choć jednego nadchodzącego spotkania, nowy PDF z propozycjami **nie jest publikowany**, zamiast podstawienia wczorajszego.
- Walidacja `current_window` wykonywana jest przy pobraniu źródła oraz ponownie po utworzeniu PDF i tuż przed uploadem. Ostatnia weryfikacja nie pozwala publikować meczu, który rozpoczął się w czasie przetwarzania. Zmiana daty w Warszawie między przygotowaniem a publikacją także wstrzymuje wysyłkę.
- `github_models/unified_output.py` domyślnie działa jako raport aktualny; historyczny replay musi być jawny (`--historical-replay`), z tytułem **ODTWORZENIE HISTORYCZNE, NIE AKTUALNE TYPY** i nazwami plików `MULTIMODEL_ODTWORZENIE_*.pdf` / `MULTIMODEL_AUDYT_ODTWORZENIE_*.pdf`. Audyt historyczny pozostaje audytem — nie zamienia się w dzisiejsze rekomendacje.
- Testowy CI z archiwum 22.11 używa jawnie `--historical-replay`, natomiast normalny workflow nigdy nie ustawia tej opcji. Nie zmieniono modelowych prawdopodobieństw, progów, archiwalnych danych, cen, wag ani API.
- Przygotowano `tests/test_multimodel_report_freshness.py` dla starej kolejki, starej oferty, braku nadchodzących meczów, rozpoczętych meczów, publikacji po kickoff, przekroczenia 6 godzin, zmiany daty w Polsce oraz świadomego replay.

**Status przed CI:** kod zapisany do osobnego PR, **jeszcze nie wdrożony na `main`**, wyniki nowych testów do potwierdzenia. Dzienny cykl może mieć status `CURRENT_PDF_BLOCKED`, co jest prawidłową odmową publikacji, a nie porażką prognozy. Historyczne wyniki modelu są nadal dostępne w niezależnym audycie.


### Kontrola i wynik poprawki PDF — 24.11.2026

- [x] PR [#90](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/90) obejmuje kontrolę daty i świeżości danych, ograniczenie do przyszłych spotkań oraz osobny historyczny replay.
- [x] Testy [GitHub Actions — shots 45328234152](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45328234152): **SUCCESS, 58/58**. Oryginalny archiwalny replay 22.11 nadal tworzy dokładnie dwa otwieralne PDF-y z nazwą `ODTWORZENIE`. Test negatywny potwierdził `MULTIMODEL_CURRENT_PDF_BLOCKED: queue_not_today_warsaw`; pliki o aktualnych nazwach nie zostały utworzone.
- [x] [GitHub Actions — market-rules 45328234091](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45328234091): **SUCCESS**; istniejące zabezpieczenia rynków i archiwów utrzymane.
- [ ] Osobna weryfikacja **pierwszego produkcyjnego przebiegu** po merge: bieżąca data i źródła, liczba wyłączonych rozpoczętych spotkań, manifest `publication_mode=current`, ostatnia kontrola `CURRENT_PDF_PUBLICATION_GUARD=PASS`. Nie opisywać testowego replay jako rzeczywistego produkcyjnego raportu.

- [x] **PR #90 MERGED do `main`**: commit [`80f4903e6ce371ec21258eba5cba24b9ae70060f`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/80f4903e6ce371ec21258eba5cba24b9ae70060f). Po merge sprawdzono fizycznie `github_models/report_freshness.py` i oba aktywne zabezpieczenia w `.github/workflows/multimodel-two-pdfs.yml`. **Pierwszy zwykły cykl po merge pozostaje do sprawdzenia**; brak udokumentowanego nowego PDF-u nie uprawnia do podawania historycznych jako dzisiejsze.


## 24.11.2026 — zlecone wykonanie kolejnych zadań 1–3 (P0/P1)

**Polecenie użytkownika:** „Wpis w rejestrze i rób co proponujesz”. Zakres:
1. P0 ustabilizować łańcuch bieżących danych PitchAPI→A/B/C→OddsPapi→dwa PDF; wykluczyć stare kolejki PRZED płatnym zbieraniem kursów.
2. P0 opublikować samodzielny aktualizowany audyt historyczny, nawet gdy dziś brak aktualnych propozycji i świeżych kursów.
3. P1 wygenerować trzy A5 PDF z aktualnie zamrożonej kolejki: dziś, jutro, pojutrze, bez wstecznych typów i bez wymyślonych kursów.

**Stan wejściowy potwierdzony źródłowo:**
- [Actions 45328381165](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45328381165) po PR #90: workflow prawidłowo zatrzymany przez `queue_not_today_warsaw`; wykorzystywał oddspapi-daily run `45261236775` z `INPUT_DAY=2026-11-23`, a próbował raportować 24.11. Nie oznacza to nieskuteczności typów, lecz brak świeżego source bundle.
- Normalny ABC workflow `.github/workflows/github-models-v2-daily-audit.yml` ma 7-dniową kolejkę i raporty na branch `codex/multimodel-v2`; stan nowego zamrożenia dla 24.11 **niepotwierdzony**. Oddspapi collector `oddspapi-daily.yml` przyjmuje od ręcznego wywołania 48-h kolejki i może spalić limit na wczorajsze spotkania; bramka ma wejść **przed** wywołaniem API.
- [Rolling audit 45328390911](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45328390911), `REPLAY_AUDIT.json`: 673 rozliczone wycenione pozycje A/B/C z 58 meczów; 6 unresolved (rożne). `PRICED_SHADOW_SETTLEMENT.json`: 195 rozliczonych z 42 meczów. `MULTIMODEL_CALIBRATION_READINESS.json`: union 58, 42 brakujące do przeglądu 100, holdout brak, auto-calibration zabroniona.
- Nowy PDF audytu nie musi być powiązany z dzisiejszą ofertą. Kursy i prognozy z archiwum zawsze pozostają historyczne. Nie promować wcześniejszych wycen do PLAY. Dodatkowe płatne wywołania OddsPapi: 0.

**Plan wykonania, gałąź `fix/multimodel-current-cycle-audit-three-days-20261124`:**
- Wdrożyć fail-closed selekcję źródła na etapie OddsPapi, brak API call przy starej kolejce, dokładne trigger-run binding.
- Dodać niezależne, read-only raportowanie PDF audytu z najnowszego rzeczywistego audytu GitHub Actions i kontrolą manifestu/proweniencji.
- Wykorzystać istniejące zamrożone dane 7-dniowej kolejki ABC do trzech osobnych A5 PDF (badawczych) dziś/jutro/pojutrze; brak dopasowanego kursu = brak kursu, bez wyborów po rozpoczęciu meczu.
- Testy CI na syntetycznych danych wyłącznie dla reguł i formatu oraz integracja na rzeczywistych archiwach; oddzielić wynik testu od produkcyjnych nowych prognoz. Po testach uaktualnić ten rejestr o SHA/CI/status.


### Wykonanie i testy zlecenia 1–3 — 24.11.2026, kontynuacja

- [x] **P0 source:** `.github/workflows/oddspapi-daily.yml` nie wybiera już archiwalnej kolejki 48 h. Wybór przed odpłatnym kolektorem wymaga tego samego dnia `Europe/Warsaw`, cutoff nie starszego niż 6 h i co najmniej jednego meczu tego dnia z kickoff > now+5 min. Wywołania `workflow_run` są wiązane z dokładnym runem ABC; ręczne uruchomienia nie mogą użyć wczorajszego archiwum. Brak źródła to jawne `ODDSPAPI_SOURCE_BLOCKED`, bez pobierania płatnych kursów.
- [x] **P0 niezależny audyt:** `github_models/audit_only_pdf.py` i `.github/workflows/multimodel-independent-audit-pdf.yml` czytają wyłącznie artefakt `oddspapi-rolling-audit` (historyczny audit po `workflow_run`, możliwy także manualny). Rozdziela pozycje od różnych meczów; warunkuje zgodność sum z `MULTIMODEL_CALIBRATION_READINESS.json` i odmawia fikcyjnych wyników. Gdy brak dzisiejszych propozycji, audyt nadal może zostać wygenerowany z rzeczywiście rozliczonych archiwów. Zero dodatkowych płatnych API, zero auto-calibration.
- [x] **P1 trzy A5:** `github_models/three_day_a5.py` i `.github/workflows/multimodel-three-day-a5.yml` tworzą dziś / jutro / pojutrze z jednego rzeczywistego świeżego artefaktu ABC, bez zgadywania kursów, ranking badawczy maks. 3 propozycje na mecz i pełny wykaz pozostałych linii. Źródłowa kolejka i filtr ABC muszą mieć ten sam cutoff; rozpoczęte/zbyt bliskie pozycje są odrzucone; brak danych jest jawnie oznaczony. Osobne PDF A5, dane badawcze bez kursów, NIE gotowy kupon.
- [x] [CI read-only real archive #45418387124](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45418387124) — **SUCCESS**: 12 nowych testów + 13 regresji daty, 3 prawdziwe A5 z archiwum z 23.11 `CI ONLY` oraz niezależny historyczny audyt PDF (2 strony) z audytu [#45328390911](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45328390911). Manifest audytu: 673 wycenione pozycje A/B/C rozliczone z 58 różnych meczów, 195 SHADOW, dokładna unia 58, kalibracja wyłączona. *Żaden archiwalny raport testowy nie jest publikowany jako aktualny.*
- [ ] Po merge nie potwierdzono jeszcze nowego codziennego ABC snapshotu 24.11 ani wygenerowania operacyjnych raportów A5 z rzeczywistego dzisiejszego źródła. GitHub scheduled workflow dla prognoz to zależność, nie wolno prezentować replay jako dziś.
- [ ] Issue #56 pozostaje częściowo otwarte: pierwotny zakres PitchAPI-first obejmował także integrację natywnego archiwum i exact-market quotes; nowy trzydniowy raport A5 jest jawnie badawczy i nie zastępuje dokumentu z rzeczywistymi kursami.


**Finalna kontrola PR #91 (przed merge):**
- [x] [CI nowego cyklu #45418387124](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45418387124): **SUCCESS**, 12 testów source/generator/independent audit + 13 regresji daty; 3 A5 z oryginalnego archiwum ABC z 23.11 w trybie CI-only oraz niezależny audyt ze źródłowych rozliczeń #45328390911 (673/58 A/B/C, 195/42 SHADOW). Brak nowych wywołań OddsPapi i brak fikcyjnych kursów.
- [x] [CI niezależny SHADOW #45418387373](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45418387373): **SUCCESS**, rzeczywiste archiwum BTTS/handicap, siedem PDF/regresja bez nowych zapytań.
- [ ] Pierwszy rzeczywisty codzienny przebieg workflow **po merge** nadal do obserwacji. Oddspapi gate celowo odmówi płatnego zapytania, gdy ABC udostępni kolejkę z poprzedniego dnia. Brak nowego aktualnego snapshotu nie może zostać „naprawiony” starym.


**Status wdrożenia po scaleniu — 24.11.2026:**
- [x] [PR #91](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/91) **MERGED** do `main`, commit [`623950bcd8f24eddb5bcf3c118277343d9a811ee`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/623950bcd8f24eddb5bcf3c118277343d9a811ee).
- [x] Zweryfikowano bezpośrednio na `main` obecność zabezpieczenia OddsPapi oraz obu nowych workflow i obu generatorów Python. Nowy proces nie obciąża limitu dostawcy przy braku świeżego źródła.
- [x] Niezależny audyt na danych z rzeczywistego `oddspapi-rolling-audit` został też fizycznie wygenerowany i obejrzany jako `MULTIMODEL_AUDYT_NIEZALEZNY_2026-11-24.pdf` (bez bieżących propozycji). Służy do podsumowania historycznych wyników z #45328390911.
- [ ] **Monitoring pierwszych produkcyjnych uruchomień nowego kodu pozostaje otwarty**: audit-only po kolejnym `oddspapi-audit.yml`; trzy A5 po nowym udanym `github-models-v2-daily-audit.yml`; wycenione dwudokumentowe po udanym OddsPapi z kolejką z tego samego dnia. Aktualny brak nowej kolejki 24.11 nie pozwala stwierdzić, że dzisiejsze typy już istnieją. Nie obchodzić blokady starym archiwum.


## 24.11.2026 — Priorytet: pierwszy realny cykl po PR #91

**Polecenie użytkownika:** „Wykonaj priorytet” — sprawdzić i uruchomić rzeczywisty łańcuch A/B/C → OddsPapi Superbet → raporty bieżące (3 A5 oraz 2-PDF); dokumentować rzeczywisty brak aktualnego źródła bez retroaktywnych typów.

**Odczyt GitHub Actions i dowody, stan wejściowy:**
- Najnowszy zarejestrowany **udany** `GitHub Models V2 — A/B/C | daily forecast and audit`: [#45246471045](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45246471045), uruchomiony 23.11.2026. Brak udanego runu ABC z 24.11 po wdrożeniu PR #91 na moment kontroli.
- `Superbet OddsPapi market layer`: ostatni udany [#45261236775](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45261236775), 23.11; brak potwierdzonej nowej oferty Superbet na 24.11. Generator 2-PDF prawidłowo odrzuca wczorajszą kolejkę, [#45328381165](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45328381165), `queue_not_today_warsaw`.
- PitchAPI nie jest zupełnie niedostępny: **odrębny** pipeline prematch context [#45418595675](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45418595675) zakończył się SUCCESS; archiwum `pitchapi-prematch-context` zawiera datowane konteksty na 24.11 (47 fixture), 25.11 (45), 26.11 (56) i 27.11 (59). To **nie** jest wynik nowego A/B/C, nie zawiera gwarantowanych notowań i nie upoważnia do typowania bez zamrożenia.
- Audyt rzeczywistych, wycenionych archiwów [#45328390911](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45328390911) nadal 673 rozliczone A/B/C z 58 różnych meczów, 195 SHADOW z 42 meczów; nie zwiększać tych liczb bez nowego niezależnego rozliczenia.

**Wykonanie w PR przygotowującym kontrolowane uruchomienie normalnego pipeline:**
- `.github/workflows/github-models-v2-daily-audit.yml`: dodany jawny test `Verify Warsaw-day frozen ABC queue and preserve source health` przed tworzeniem PDF i archiwizacją. Weryfikuje `FROZEN_AT == queue.generated_at_utc`, seven-day Warsaw dates, maks. 6 h, poprawne przedmeczowe `kickoff_utc` i unikalne ID. Zapisuje `reports/github_models/coverage/CYCLE_SOURCE_HEALTH_DAY.json`, status i liczności per dzień do istniejącego artefaktu forecast oraz `GITHUB_STEP_SUMMARY`.
- Aktualizacja **samego** pliku workflow wyzwala istniejący `push.paths` na `main`, więc po scaleniu jest to **jednorazowe, zwykłe uruchomienie istniejącego ABC**, bez nowego cyklicznego cron i bez uruchomienia dodatkowego skanera OddsPapi w teście; dotychczasowa normalna łańcuchowa integracja Oddspapi z quota guard pozostaje bez zmian. Nie włączamy dawnego API-Football.
- Test reguł kolejki na świeżych oraz przeterminowanych danych w `tests/test_multimodel_current_cycle.py`, CI na PR przez `multimodel-current-cycle-ci.yml`.
- [ ] Po CI PASS i ewentualnym merge odczytać faktyczny **nowy** run ABC, oryginalną kolejkę/freeze, status 3 A5, kolektor (czas, limit, exact-match) i 2-PDF. Gdy run nie powstanie albo źródła nie spełnią warunków — pozostawić blokadę i zapisać stan. Nie deklarować nowej oferty bez artefaktów; brak = brak, nie „0 trafień”.


### Potwierdzone uruchomienie produkcyjne po PR #92 — 24.11.2026

- [x] [PR #92](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/92) **MERGED** do `main`, squash [`bf2881fd4454483300f6ee98e00b643eb21e1f00`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/bf2881fd4454483300f6ee98e00b643eb21e1f00). Zmiany jedynie dla chronologii źródła i kontrolowanego uruchomienia zwykłego workflow — wagi prognoz, zamrożone archiwa i plany płatnych skanów bez zmian.
- [x] [CI #45421444860](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45421444860): **SUCCESS, 13+13 testów**. Nowy test uruchamia rzeczywisty kod diagnostyki ABC na świeżej kolejce testowej i weryfikuje, że stary cutoff jest odrzucony, a plik `CYCLE_SOURCE_HEALTH_*.json` powstaje. To test kodu, nie nowa realna prognoza.
- [x] **Rzeczywisty push-run ABC został uruchomiony:** [#45421765716](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45421765716), trigger `push`, SHA `bf2881fd`, start `2026-11-24T15:07:11Z`. Odczyt podczas pracy: krok `Install isolated dependencies` IN_PROGRESS, wcześniejsze checkout/setup zakończone sukcesem. Nie wpisywać `SUCCESS`, nowej liczby propozycji, plików 3 A5 ani kursów Superbet przed faktycznymi artefaktami i zakończonym downstream.
- [ ] Po ABC: zweryfikować `CYCLE_SOURCE_HEALTH_2026-11-24.json` w artefakcie forecast; `multimodel-three-day-a5` (trzy A5 z dat 24, 25, 26); normalny `oddspapi-daily` z kolejką tego samego dnia i dokładnymi archiwalnymi kursami; `multimodel-final-two-pdfs`. Wszystkie nieobecne źródła oznaczyć jako SOURCE_BLOCKED, bez powrotu do wczorajszych prognoz. W tym sprawdzeniu nie wykonano żadnych bezpośrednich płatnych wywołań providerów.


## 25.11.2026 — Wymaganie funkcjonalne prywatnego panelu WWW: AUDYT I KALIBRACJA (specyfikacja, bez zmiany silnika)

**Dyspozycja użytkownika (rozwinięcie projektu React/PWA na OPPO z ręcznym przyciskiem odświeżenia):** audyt ma graficznie i opisowo wskazywać, *które kategorie prognoz sprawdzają się lepiej, a które gorzej*. Kalibracja ma prezentować osiągnięcie lub etap osiągania **każdego przyjętego warunku** oraz umożliwiać wykorzystanie zweryfikowanych rezultatów do dopracowania modelu. Panel prywatny, łatwy w modyfikacji, bez Base44, bez dodatkowych zapytań do płatnych API przy odświeżaniu UI. Niniejsza sekcja jest wymaganiem produktowym, **nie twierdzeniem, że panel już wdrożono**.

### A. Audyt — diagnoza skuteczności, a nie tylko licznik trafień

- Widoki graficzne *i* tekstowe dla: A/B/C i SHADOW; wyniki 1X2/1X/X2/12, bramki O/U, BTTS, handicap, rożne, faule O/U, kartki (tylko jeżeli definicja źródła jest zweryfikowana), strzały tylko jako SHADOW z niezależnie potwierdzonym event-level wynikiem.
- W każdej kategorii osobno: konkretna linia (np. faule >19.5 vs <19.5), liga, model, próg oceny, przedział rzeczywiście zamrożonych kursów (kurs >=1.20), okres/wersja. Użytkownik może przejść od kategorii do listy meczów i pełnego dowodu frozen prediction -> source final -> exact settlement. Kategorie bez dowodów pokazywać jako BRAK DANYCH / NIEROSTRZYGNIĘTE, nie 0% skuteczności.
- Grafika: ranking kategorii z próbką, wskaźnik trafień, krzywe kalibracji prognozowanych vs rzeczywistych częstości, Brier, Log Loss, przedziały niepewności, trend 7/30/90 dni i audyt historyczny, tabelaryczne rozliczenia. Każdy wykres z krótkim wnioskiem po polsku: „w tej próbce lepiej/gorzej/za mało danych”, plus dowody, data audytu i definicje rynku.
- Porównywać jakościowo tylko zgodne rynki/metody/okresy i identyczne zasady selekcji; nie mylić wysokiej surowej trafności niskich kursów ze skutecznością lepszą od prawidłowego benchmarku; podawać Brier/Log Loss wobec baseline i kursu z marżą (po normalizacji, jeżeli dostępna).
- Pokazywać liczbę *pozycji* osobno od *różnych meczów*; skorelowane rynki/linie jednego fixture nie są niezależnymi obserwacjami. Wyniki o małej liczebności otrzymują neutralną etykietę „wstępne”, brak arbitralnych rankingów.
- ROI wyłącznie jako symulacja na utrwalonym kursie prematch (z jawnie zdefiniowaną stawką), nie jako realny zysk ani oficjalne rozliczenie Superbet bez dowodu. Brak danych o jednostkach fauli/kartki/Bookings = brak potwierdzonego rozliczenia.

### B. Kalibracja — tablica założeń, etapów i użycia poprawek

- Każde założenie jako osobny „warunek/gate” ze stanem: BRAK DANYCH -> ZBIERANIE -> DIAGNOSTYKA -> PRÓG DO PRZEGLĄDU -> HOLDOUT GOTOWY -> EKSPERYMENT -> WALIDACJA -> KANDYDAT DO AKCEPTACJI -> WDROŻONE (lub BLOKADA/ODRZUCONE). Podać licznik i mianownik, brakujące dowody, daty i link do źródłowych artefaktów.
- Obowiązkowe kamienie milowe: zamrożenie predykcji przed kickoff, jednoznaczna identyfikacja fixture, niezależny finał i statystyka rynku, dokładna jednostka rynku bukmacherskiego, minimum 20 różnych meczów dla diagnostyki, próg przeglądu 100 **niezależnych meczów** (również per rynek), spójność i jakość danych, oddzielny chronologiczny holdout całymi meczami, brak leakage i overlap, ocena stabilności w czasie/ligach, porównanie Brier i Log Loss z niezmienionym baseline.
- Dla każdego warunku wyraźnie oznaczać „osiągnięty/nieosiągnięty/zablokowany/nie dotyczy”; nie stosować zielonej zgody tylko na podstawie 100 meczów; brak potwierdzonego holdoutu lub jednostki rynku blokuje odpowiednie użycie.
- Funkcja **„Przygotuj eksperyment kalibracji”**: osobny, wersjonowany kandydat (np. Platt, isotonic, wariant modelu/range) trenowany tylko na dozwolonym fragmencie historycznym; SHADOW/out-of-sample na następnych różnych meczach; wykres „przed vs po”, zmiana Brier/Log Loss, liczebność i przedziały niepewności per rynek oraz konserwatywna decyzja GO/NO-GO. Bez „naprawy” zamrożonych starych prognoz nowym kalibratorem.
- **„Zgłoś do zatwierdzenia”** i **„Wdróż zaakceptowaną wersję”** mają być celowymi, uwierzytelnionymi czynnościami uruchamianymi dopiero po wymaganych testach i zgodzie użytkownika (PR, CI, linki do porównania i rollback). Nie pozwalać lokalnemu PWA ani samemu renderowi uruchamiać uprzywilejowanych zmian na GitHubie z osadzonym tokenem. W razie braku bezpiecznego mechanizmu w v1: eksport opisowego wniosku/Issue/PR do ręcznego potwierdzenia.
- Rejestr wersji modeli, dat obowiązywania, dowodów i możliwości rollback; odrębna konfiguracja UI (filtry/układ) od matematyki modeli, tak aby zmiany wizualne nie przeliczały prognoz ani nie zacierały historii.

### C. Architektura i kolejność realizacji

- Repo GitHub zostaje źródłem obliczeń; po audycie publikuje tylko gotowe, wersjonowane, odczytowe JSON: AUDIT_DASHBOARD, CALIBRATION_READINESS, CALIBRATION_EXPERIMENTS, DATA_PROVENANCE. PWA pobiera je po naciśnięciu „Pobierz dane” i może przechować lokalnie na telefonie. Żadnych nowych wywołań PitchAPI/OddsPapi dla samego panelu.
- Repo i artefakty pozostają prywatne. Nie osadzać PAT, kluczy GitHub/odds/PitchAPI w kliencie; do synchronizacji użyć bezpiecznego dostępu lub pierwszej wersji z lokalnym importem archiwum.
- Kolejność: **I** audytowe JSON z aktualnego liczenia (bez zmiany logiki wyników), **II** mobilne widoki i komentarze opisowe, **III** karta postępu gate'ów kalibracji, **IV** odseparowane kalibratory eksperymentalne i holdout, **V** mechanizm świadomej akceptacji, wersjonowania i rollback. Brak zgody na samoczynne modyfikowanie produkcyjnych wag z poziomu UI.
- Aktualny stan kodu w chwili wpisu: `github_models/multimodel_calibration_gate.py` liczy Brier i Log Loss dla BTTS/handicapów, porównuje dokładną unii różnych fixture i zawsze ustawia `calibration_authorized=false`, `model_weights_changed=false`, `holdout_evidence_available=false`. Jest to **diagnostyka**, nie działający kalibrator. Ostatni audyt [#45540568991](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45540568991) był w trakcie, bez zatwierdzonego nowego wyniku liczebności.


## 25.11.2026 — MM-01 — audyt integracyjny (tylko odczyt)

**Status:** inwentaryzacja źródeł i kodu wykonana; pełna walidacja zawartości ZIP oraz kontraktu eksportowego przechodzi do MM-02. Bez zmian silnika, wag, progów, istniejących archiwów i workflow. Bez nowych wywołań dostawców API.

- Stan repozytorium przy odczycie: main `e9c37957fae6c0e914f59468a1bce6f4793d2531`; metadane GitHub zwracają visibility=public. Nie zmieniono widoczności ani uprawnień. Wstrzymać publikację nowych prywatnych danych do czasu rozwiązania kontroli dostępu. Nie umieszczać sekretów w kliencie.
- Silnik ABC jest wykonywany przez workflow `github-models-v2-daily-audit.yml` z kodem na `codex/multimodel-v2`; rozszerzenia raportowania, settlement i gate znajdują się również na main. Nie dublować istniejących obliczeń.
- Źródła eksportu: `reports/github_models/queues/*.json` (fixture, kickoff, źródło), `predictions/*.json`, `markets/*.json`, `filters/ABC_*.json`, `shadow/*.json`, `filters/AUDIT_*.json`, `shadow/SHADOW_AUDIT_*.json`, `data/github_models/settlement_verified_results.json`, `settlement_verified_events.json`, `coverage/CYCLE_SOURCE_HEALTH_*.json` i manifesty. Potwierdzono przykładowe nagłówki kolejki i zamrożonych predykcji; większe JSON i ZIP wymagają osobnej pełnej inspekcji.
- Trwałe zamrożenia: branch `research/github-models-frozen`, katalogi `queues/`, `frozen/`, `markets/`, `shadow/`, ścieżki data/run_id.json. Przykład: 24.11 run 45463976377. Istnienie plików potwierdzone, nie wykonano pełnego audytu wszystkich rekordów. Artefakty ABC mają retencję 30 dni; OddsPapi i audyt 90 dni, więc nie traktować samych artefaktów jako trwałego archiwum.
- Warstwa OddsPapi: `pitch_queue.json`, `collection.json`, `market_overlay.json`, `market_gaps.json`, `market_health.json`, `SHADOW_SUPERBET_OVERLAY.json` (opcjonalny). Zachować exact match i zgodność czasową ze źródłową kolejką, wzorując się na `multimodel-two-pdfs.yml`. Nie dopisywać kursów do dawnych prognoz.
- Audyt: `REPLAY_AUDIT.json`, `PRICED_SHADOW_SETTLEMENT.json`, `DISCIPLINARY_SOURCE_COVERAGE.json`, manifesty źródeł i `MULTIMODEL_CALIBRATION_READINESS.json`, generowane przez `oddspapi-audit.yml`. Diagnostyka w `github_models/multimodel_calibration_gate.py`: 20/100 różnych meczów, dokładna unia fixture, miary eksploracyjne BTTS/handicap; holdout nie jest skonstruowany ani oceniony, autoryzacja kalibracji=false. Brak gotowego systemu eksperymentów i promocji.
- Odczyt Actions: ABC 45463976377, OddsPapi 45474771818, trzy A5 45474771621, dwa PDF 45475070115 (wszystkie SUCCESS, 24.11); niezależny audyt 45543443825 i audyt OddsPapi 45540568991 (SUCCESS, 25.11). Log job 138957772554 potwierdził CALIBRATION_DISTINCT_MATCHES_FOR_GATE=59, CALIBRATION_EXACT_FIXTURE_UNION=True, CALIBRATION_GO=false oraz PRICED_SHADOW_SETTLED=195. Do progu przeglądu 41 różnych meczów, nie do automatycznej kalibracji. ABC 45669953949 w toku przy odczycie; nie przypisywać mu końcowego sukcesu.
- Wniosek: ponownie wykorzystać istniejące JSON i mechanizmy odczytu; brak jednolitego, wersjonowanego pakietu aplikacyjnego z kompletnym manifestem oraz pełnej walidacji jego integralności. MM-02: sprawdzić faktyczną zawartość ZIP, mapować istniejące źródła do kontraktu danych, określić klucze rekordów, statusy braków, zgodność cutoff i run ID, sumy kontrolne, testy importu i ochronę przed starszą migawką. Najpierw odczyt/import lokalny; automatyczną synchronizację dopiero po zapewnieniu kontroli dostępu. Nie publikować nowych danych w publicznym repo.
- Testy: odczyt metadanych repo, katalogów, kodu, fragmentów dwóch rzeczywistych zamrożeń, statusów runów, listy artefaktów i logu udanego audytu. Nie uruchamiano nowych testów CI, nie weryfikowano całej zawartości binarnych ZIP ani wszystkich historycznych rekordów. Nie deklarować ukończenia MM-02.


## 25.11.2026 — MM-02 — kontrakt eksportu i prototyp pakietu

**Status:** prototyp transportu lokalnego wykonany i sprawdzony na rzeczywistych danych; PR #93 draft, bez wdrożenia produkcyjnego. Pełne zamknięcie MM-02 wymaga uzupełnienia poniższych blokad.

- Odczytano MM-01; pobrano i otwarto cztery istniejące ZIP: ABC forecast 14953708712, ABC complete 14958667707 (run 45463976377), OddsPapi 14958553479 (run 45474771818), rolling audit 14990018488 (run 45540568991). CRC wszystkich poprawne. Kolejki ABC i OddsPapi identyczne bajtowo. Zamrożenie 24.11, audyt 25.11; nie przedstawiać pakietu jako bieżącego.
- Kontrole rekordów: 559 fixture, 585 predykcji bazowych, 7360 wierszy event markets, 5240 kandydatów ABC, 1752 SHADOW; brak nieznanego fixture, późnego freeze lub różnego cutoff w sprawdzonych wierszach. 1354 porównania ABC z kursami (191 poniżej 1.20, zachować do archiwum, nie do TOP), 122 wycenione wiersze SHADOW; żadnego kursu po kickoff w sprawdzonych overlay. 32341 ofert w kolekcji to nie liczba rekomendacji. Audyt 679 rozliczonych pozycji ABC z 59 różnych meczów, 195 SHADOW z 42; unia 59, brak 41 do przeglądu, kalibracja zabroniona.
- Wykryto `v2_score=not_computed` w ABC; nie zastępować oceną p*100. TOP 67/100 blokowany. `reports/github_models/api_final_manifest.json` zawiera literalne znaki backslash-n po obiekcie (JSON Extra data); opcjonalny manifest odizolowany w SOURCE_HEALTH z hashem, źródło niezmienione. Wyniki i eventy mają obce identyfikatory dostawcy; nie łączyć automatycznie po nazwie.
- [PR #93](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/93) — gałąź feat/mm02-panel-export, head d064e7c14653a93315705a8c2b62e907df75f136: `github_models/panel_export.py`, `tests/test_multimodel_panel_export.py`, `docs/MULTIMODEL_PANEL_EXPORT_V1.md`. Kod eksportera na GitHub ma blob 84b8acb5305d86da0e1488eca1c36e1a70edd4bf, identyczny z uruchomionym lokalnie.
- Wygenerowano lokalny ZIP 1899857 B, dziewięć sekcji + MANIFEST (SHA-256, rozmiary, source run IDs, hashe ZIP i członów, cutoff prognoz i niezależny as-of audytu). Zachowane oryginalne struktury danych, brak eksperymentów oznaczony jawnie, wersje modeli częściowe. Nie opublikowano ZIP ani danych na publicznym GitHubie. Brak płatnych wywołań API, brak zmian silnika i harmonogramów.
- Lokalny test rzeczywistego eksportu i ponownego odczytu PASS; 8 testów jednostkowych PASS (poprawny pakiet, modyfikacja, obcy plik, nieznany schemat, starsze forecast/audit, duplikat klucza, NaN). Nie uruchamiano dedykowanego CI na GitHubie; PR nie został scalony. Walidator transportu nie potwierdza autentyczności nadawcy ani pełnego znaczenia wszystkich sekcji; ID runów dostarcza operator.
- Pozostałe: poprawić źródłowy manifest w odrębnym PR, formalnie rozwiązać definicję oceny 67/100, ustalić dokładne klucze i zweryfikowane wiązanie ABC/SHADOW z kursami i wynikami per linia, rozszerzyć walidację schematów i testy negatywne budowania, zabezpieczyć import przy identycznych znacznikach czasu lecz różnych hashach, dodać trwałe prywatne archiwum i uwierzytelnienie w odpowiednim etapie. MM-03 może wykorzystywać kontrakt do prototypu lokalnego bez TOP i bez publikacji, ale pełne zamknięcie MM-02 pozostaje otwarte.


## 25.11.2026 — MM-02.1–02.4 — zamknięcie technicznego eksportu lokalnego

**Decyzja:** budowa aplikacji nie czeka na 100/150 meczów. Rozdzielić gotowość panelu od gotowości matematyki modeli. MM-02 w zakresie lokalnego transportu i widoku badawczego gotowy do MM-03; nie oznacza pełnej produkcyjnej synchronizacji ani potwierdzenia wszystkich źródłowych rynków.

- Odczytano istniejący rejestr, PR #93 i rzeczywiste ZIP. Polityka na codex/multimodel-v2: A=.70, B=.75, C=.80, zgodność modeli maks. 10 pp dla wyników; v2_score=not_computed pending validated features. Nie wyliczać fikcyjnej oceny 67/100 i nie utożsamiać p z jakością. Widok badawczy możliwy na obecnych kryteriach; pole quality_score=null, top_eligible=false do uzgodnienia i walidacji osobnej oceny.
- PR #93 rozszerzony o panel_links.py: klucz fixture, market, selection, line, model, variant, freeze; zgodność źródłowego p z tolerancją 1e-5 jak w dotychczasowym PDF, Superbet, dokładny identyfikator rynku/wyboru ABC, wycena nie wcześniej niż freeze i przed kickoff, brak arbitralnego wyboru przy niejednoznacznym dopasowaniu. SHADOW pozostaje badawczy, overlay może nie zawierać ID źródłowej oferty; nie twierdzić, że to oficjalne rozliczenie. Nie mapować wyników po nazwie. Zachowano istniejące rozliczone dowody SHADOW z source_fixture_id; szczegółowe rozliczenia ABC nie są eksponowane przez obecny audyt (tylko agregaty), więc pozostają jawnie niedostępne.
- Wykonano lokalną próbę na poprzednim rzeczywistym pakiecie z 24.11 (audyt 25.11) za pomocą identycznego pliku panel_links.py (blob b67be67d2516f347a86b80b9fe7d316d33c232d4). 6992 wiersze ABC/SHADOW, 459 archived_research_quote (337 ABC, 122 SHADOW), 517 below_minimum_odds, 6016 missing_verified_quote, 195 zachowanych rozliczonych historycznych dowodów SHADOW. Wiersze wariantów nie są liczbą niezależnych meczów. Nie jest to aktualna oferta. Lokalny ZIP review zaktualizowany z istniejącego pakietu i zweryfikowany CRC/SHA-256, bez publikacji danych. Nie wykonano w tym przebiegu pełnego nowego wywołania zmienionego build() na trzech źródłowych ZIP.
- Exporter dodatkowo weryfikuje schemat event i SHADOW; odrzuca różne payload hashes przy identycznym cutoff forecast i audit, zachowuje idempotentny import. Dodano 8 testów (łącznie 16) i odizolowany workflow CI bez providerów. [CI 45687166249](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45687166249) SUCCESS, log job 139462699411: 16/16 OK. [PR #93](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/93) scalony squash do main: 70045dd48b63b2913ba39c43b0528467614e7363. Nie zmieniono wag ani harmonogramów.
- Naprawa literalnego backslash-n w źródłowym generatorze JSON przygotowana w odrębnym [PR #94](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/94), commit f64fcbec684dd64b7e37e75c9e16ed1a8c2d8a1b. Na rzeczywistym uszkodzonym pliku potwierdzono, że zamiana samej końcówki na newline daje poprawny JSON. PR #94 pozostawiono draft, ponieważ merge workflow uruchamia normalny ABC i potencjalnie płatny downstream; nie zmieniać harmonogramu w celu obejścia. Archiwalny plik nadal odizolowany, nie nadpisany.
- Otwarte ograniczenia nieblokujące MM-03: pełny semantyczny import PWA, mapowanie szczegółowych wyników ABC, pełna historia wersji, osobna zatwierdzona ocena jakości, prywatne przechowywanie i uwierzytelnienie (MM-05), formalna kalibracja/holdout. Publicznego repo nie zmieniono; żadnych nowych prywatnych danych ani tokenów na GitHub. Zero wywołań płatnych API w tej pracy. Następny krok MM-03: mobilne PWA z importem lokalnym, wykazem rynków i jawnie oznaczonymi brakami; TOP z wymaganiem 67/100 pozostaje zablokowany, widok badawczy działa.


## 25.11.2026 — MM-03 — pierwsza aplikacja mobilna React/PWA

**Status:** kod i kompilacja pierwszej PWA gotowe, PR scalony. Testy importera i rzeczywistego pakietu zaliczone. Instalacja na OPPO, pełny test przeglądarkowy IndexedDB/service worker i prywatny hosting nadal niepotwierdzone; nie deklarować aplikacji już zainstalowanej.

- Osobny katalog `panel/`: React 19.1.1, TypeScript 5.8.3, Vite 7.2.2, JSZip 3.10.1, polski responsywny UI. Start, import lokalny, daty i wyszukiwanie meczów, szczegóły, widok badawczy ABC/SHADOW z filtrem rynku/odds ≥1.20, wstępne liczniki audytu i kalibracji, usunięcie lokalnych danych. TOP 67/100 pozostaje jawnie niedostępny; żadnych zmian matematyki. Pełna prezentacja bazowych i wszystkich ocenionych rynków oraz rozliczeń przypada na MM-04; audyt i kalibracja rozbudowane w MM-06/07.
- Import: preflight katalogu ZIP, limity deklarowanej wielkości, CRC, SHA-256, ścisły JSON (duplikaty, niekończone liczby), spójność źródeł, fixture i candidate identity, zakres p, chronologia kursów, nieuprawniona promocja oraz rollback i konflikty snapshot. Zapis jednej migawki w transakcji IndexedDB, weryfikacja poprzedniej migawki w transakcji. Manifest PWA, ikony PNG 192/512, service worker wersjonowany hashem plików aplikacji, cache shell, brak cache danych źródłowych w SW. Hash nie uwierzytelnia nadawcy; importować tylko zaufane ZIP, dane w IndexedDB nie są szyfrowane przez aplikację.
- [PR #95](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/95) scalony do main, squash `f309cb611dd4082808e8e8d73f9dc5cf1e6274f7`. [CI #45688663586](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45688663586) SUCCESS, log job 139467946667: 13/13 testów JS, typecheck, Vite production build, kontrola manifestu, ikon i składni SW. Artefakt kodu aplikacji 15057656358, 103878 B, retencja 30 dni; verifier 15057063344, retencja 7 dni. Brak danych użytkownika w artefaktach. Bez dodatkowych zapytań dostawców sportowych, bez modyfikacji harmonogramu silnika. Bez publikacji hostingu.
- Pobrany z CI rzeczywisty moduł JS importera uruchomiono lokalnie na `MULTIMODEL_PANEL_MM02_REVIEW.zip`: PASS, 559 fixture, 6992 pozycje, 459 z archiwalnym kursem ≥1.20, w tym 122 SHADOW, 59 różnych meczów rozliczonych. Migawka prognoz 24.11 / audyt 25.11, nie aktualna oferta. Test przeglądarkowy Chromium przerwany przed załadowaniem strony przez ERR_BLOCKED_BY_ADMINISTRATOR dla localhost; nie potwierdzono renderowania, IndexedDB po przeładowaniu ani działania SW offline. Lokalny npm również bez dostępu do rejestru; kompilacja wykonana w CI. Bez obiecywania niepotwierdzonych testów.
- Pozostałe: lockfile npm, browser E2E na syntetycznych danych, test na OPPO/komputerze, prywatny HTTPS hosting i bezpieczna synchronizacja w MM-05. Publicznego repo nie zmieniono, nie umieszczono tokenów ani nowych prywatnych danych. PR #94 poprawki manifestu pozostaje osobny. Gotowość techniczna do MM-04 bez czekania na nowe mecze.


## 25.11.2026 — MM-04 — kompletne widoki spotkań i rynków

**Status:** kod, kompilacja i regresje gotowe; PR #96 scalony. Test lokalny rzeczywistego pakietu zaliczony. Nie jest to instalacja na OPPO ani uruchomiona prywatna synchronizacja.

- Wersja panelu 0.2.0. Dodano `panel/src/markets.ts`, `panel/src/match-detail.tsx`: rozwijane wszystkie kategorie meczowe, surowe 1X2 (trzy oceny na rekord modelu) i event markets, odrębne warianty A/B/C i SHADOW, blokady źródłowe, niezależne historyczne dowody SHADOW tylko po ścisłej tożsamości fixture, rynku, linii, strony, freeze i źródłowego rozliczenia. Brak wyników indywidualnych ABC, brak danych o strzałach w obecnym pakiecie i brak surowych ocen double chance poza kandydaturami — jawne ograniczenia. Nie dopasowywać kursów do surowych ocen bez zweryfikowanego powiązania. Nie zamieniać p na ocenę jakości 67/100. TOP pozostaje zablokowany.
- Filtry: liga, mecz, dzień, rynek, linia, wariant, surowe p, minimalny kurs, status dopasowania. Próg kursu >=1.20 egzekwowany w widoku badawczym; niższy kurs pozostaje wyłącznie w szczegółach jako odrzucony. Podgląd max 3 różnych pozycji/mecz, bez dublowania wariantów tej samej pozycji w danej ścieżce; pełne dane zachowane, kolejność chronologiczna meczów. Widok badawczy nie jest listą zatwierdzonych typów ani ofertą live. Jawnie oznaczono częściowe i brakujące dni kalendarza.
- [PR #96](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/96), scalony squash do main `744458dc2b3ef64e3273b1c50d7233311605d671`. [CI #45689499994](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45689499994): SUCCESS, log job 139470879777, 21/21 testów (13 wcześniejszych + 8 nowych), TypeScript, Vite 7.2.2, kontrola shell PWA. Artefakt aplikacji 15056638563, 107648 B, ZIP bez błędów CRC; verifier 15058331146. Bez danych użytkownika w artefaktach.
- Pobrane z CI moduły importera i markets uruchomiono lokalnie na rzeczywistym `MULTIMODEL_PANEL_MM02_REVIEW.zip` (24.11 prognozy, 25.11 audyt). PASS: 559 fixture, 6992 kandydatury, 9115 surowych ocen (1755 1X2 z 585 rekordów modeli; 2920 bramki, 2220 rożne, 1110 kartki, 1110 faule). 459 wierszy z kursem >=1.20; 6475 wierszy widocznych w trybie z kursem lub bez (517 odrzuconych poniżej 1.20); 61 spotkań z wyceną, 183 pozycji w skrócie; pełny tryb zachowuje 459 wycenionych wierszy. 3015 wpisów blokad (nie unikalne mecze), 4 częściowe dni: 25, 26, 29, 30.11. Żadna z 195 historycznych rozliczonych pozycji SHADOW nie ma fixture ID obecnego w aktualnej kolejce tego pakietu; nie dopisywano wyników do niepowiązanych spotkań.
- Nie zmieniano silnika, polityki A/B/C, kursów, archiwów, harmonogramów ani limitów dostawców. Nie uruchamiano płatnych API i nie publikowano nowych danych. Nadal brak testu przeglądarkowego całego interfejsu, IndexedDB/SW na urządzeniu, lockfile, prywatnego HTTPS, pełnego importu strzałów i dokładnych indywidualnych rozliczeń ABC. PR #94 pozostaje odrębny. Następny etap MM-05: bezpieczny, jednoprzyciskowy dostęp do aktualnego pakietu bez osadzania kluczy i bez nowych wywołań API sportowych. Nie uzależniać budowy aplikacji od zbierania 100 spotkań.


## 25.11.2026 — MM-05 — kod prywatnej synchronizacji i publikatora

**Status:** kod i testy mechanizmu gotowe, PR #97 scalony. Produkcyjna synchronizacja jednoprzyciskowa jeszcze NIEAKTYWNA: brak skonfigurowanego prywatnego konta/hosta HTTPS, polityki dostępu, bucketu i pierwszej publikacji. Nie deklarować uruchomienia synchronizacji ani automatycznego publikatora. MM-06 może ruszać niezależnie na lokalnym pakiecie.

- Wybrano wariant serverless: prywatne R2 Standard + Cloudflare Worker + Access z allowlistą jednego właściciela. Nie zmieniano publicznej widoczności repo ani harmonogramów. Nie aktywowano konta, subskrypcji, domeny, bucketu ani płatności; brak połączonego Cloudflare. R2 może wymagać włączenia rozliczeń, a domena/limity mogą kosztować; właściciel musi zatwierdzić konfigurację i warunki dostawców. Wariant jest decyzją architektoniczną, nie działającą usługą.
- Panel 0.3.0: `panel/src/sync.ts`, przycisk „Pobierz dane”, odnowienie sesji w osobnym oknie, awaryjny import ZIP. Wyłącznie ustalony endpoint HTTPS tego samego origin `/api/panel/latest`, brak przekierowań, no-store, kontrola rozmiaru i nagłówków, limit 100 MB, 30 s timeout pobierania, dotychczasowy importer CRC/SHA-256/semantyka/rollback, transakcyjny zapis. API i logowanie wyłączone z service worker; build ma allowlistę plików shell, nie dodawać pakietów do dist.
- `panel/worker.mjs`: weryfikacja RS256 JWT podpisu, issuer, audience, exp/iat/sub/email właściciela (jose 6.2.18, zaufane JWKS), fail closed dla braku konfiguracji i innego origin. Odczyt tylko ustalonego prywatnego klucza R2, brak endpointu zapisu, brak cache/CORS, auth również dla plików aplikacji. `wrangler.example.jsonc` to konfiguracja przykładowa bez sekretów; workers.dev/preview wyłączone, run_worker_first=true. Po zalogowaniu dane pozostają lokalnie offline; odwołanie sesji nie kasuje pobranego pakietu, IndexedDB nie ma szyfrowania aplikacyjnego.
- `tools/panel_prepare.py`: lokalne przygotowanie z jawnie wskazanych zakończonych sukcesem runów właściwych workflow i artefaktów, bez dispatch i bez zapytań sportowych. `tools/panel_publish.py`: domyślnie dry-run, jawne --publish-private, weryfikacja istniejącego pakietu i obu cutoff, identyczna zawartość = brak zapisu, warunkowy S3 PutObject IfNoneMatch/IfMatch (ETag), brak automatycznego retry konfliktu. Sekrety tylko w środowisku zaufanego operatora/prywatnego CI. Nie uruchomiono gh prepare ani prawdziwej publikacji R2; narzędzia testowano na syntetycznych danych i atrapach magazynu. Instrukcja `panel/DEPLOY_PRIVATE.md`. Automatyczny wybór cyklu i harmonogram publikowania po aktywacji prywatnego środowiska pozostają otwarte.
- [PR #97](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/97) scalony squash do main `b6c663b8b3de410f21aac1e52472a31e7499ec52`. [CI #45690375248](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45690375248) SUCCESS, job 139473921379: 36/36 JS (21 poprzednich + 15 nowych), 7/7 Python, TypeScript/Vite, shell. Testy podpisów prawdziwymi kluczami syntetycznymi, negatywne przypadki, mock R2, bez rzeczywistego Cloudflare. Artefakt 15057468046 (108721 B, ZIP CRC OK), verifier 15058366938, bez prywatnych danych.
- Lokalny test skompilowanych z CI modułów sync-verifier.mjs i verifier.mjs na rzeczywistym archiwum MM-02 review (1995304 B): 559 fixture, 6992 kandydatury, 459 kursów >=1.20, freeze 24.11 18:55:45 UTC, audit 25.11 03:55:24 UTC; symulowana odpowiedź HTTPS, zapis mock, ponowny import tego samego pakietu PASS, uszkodzony pakiet odrzucony i poprzedni zachowany. Nie testowano prawdziwego HTTPS, logowania Access, R2, IndexedDB/SW w przeglądarce/OPPO, pełnej nowej generacji z trzech źródłowych ZIP ani publikacji na żywo.
- Bez nowych płatnych zapytań do API, zmian modeli, danych na publicznym GitHubie lub aktywacji płatnego hostingu. Dalsze zadanie MM-05: uzgodnić i skonfigurować konto/host, test bez danych rzeczywistych, prywatna publikacja, test na urządzeniu; potem harmonogram publikacji w zaufanym środowisku. MM-06: graficzny i opisowy audyt na już istniejących danych — nie czekać na wdrożenie hostingu lub 100 meczów.

## 25.11.2026 — MM-05 — konfiguracja startowa workers.dev

Użytkownik pokazał prywatny R2 (Standard, Public Access Disabled), wybrał nazwę mm-data według instrukcji (nazwa niewidoczna na ostatnim ekranie bucketu), po ponownej autoryzacji GitHub widzi kb-score-model w Cloudflare. Dodano `panel/wrangler.workers-dev.jsonc` w main, commit de5acfafe4c062682c44df83627125d5b7c19e26: Worker multimodel-private, workers_dev=true, preview_urls=false, keep_vars=true, ASSETS run_worker_first=true, R2 PANEL_BUCKET=mm-data. Bez domeny i bez wartości sekretów lub zmiennych uwierzytelniania; istniejący worker odmawia dostępu 503 bez pełnej konfiguracji, także do plików statycznych. Wskazać root panel, build npm install --no-audit --no-fund && npm run build, deploy npx wrangler deploy --config wrangler.workers-dev.jsonc. Następnie skonfigurować Access wyłącznie dla właściciela, APP_ORIGIN, ACCESS_ISSUER, ACCESS_AUD i sekret OWNER_EMAIL, sprawdzić odmowę dostępu i poprawne logowanie przed publikacją danych. Nie uruchomiono deploy, nie testowano wrangler ani hostingu na żywo, nie zmieniono silnika ani harmonogramu, nie publikowano danych. Jeśli nazwa bucketu inna, skorygować binding.


## 26.11.2026 — MM-05 — pierwsza synchronizacja produkcyjna i automatyczny wybór źródeł

- Użytkownik skonfigurował Worker workers.dev, Access z logowaniem Google oraz cztery runtime variables (na ekranie OWNER_EMAIL był zwykłą zmienną; zalecono zmianę na Secret, wykonanie niepotwierdzone). R2 mm-data: Public Access Disabled na zrzucie. Po logowaniu aplikacja wyświetlała interfejs, endpoint synchronizacji zgłaszał brak prywatnego pakietu. Użytkownik ręcznie wgrał latest.zip do multimodel/ i potwierdził pobranie danych 26.11. Po ERR_FAILED przy linku z parametrem utm_source użytkownik otworzył czysty adres bez błędu. Potwierdzenie użytkownika, nie niezależny test HTTP. Pakiet archiwalny, nie dzisiejsze prognozy. Nie potwierdzono testu anonimowego/wrong-owner, odwołania sesji, cache offline, pełnej ścieżki na ekranie ani instalacji. Nie publikować nowych danych automatycznie do zamknięcia testów dostępu.
- [PR #98](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/98), draft, head f92d0232b6b7df5a202196368db758c428902f6c: tools/panel_auto_prepare.py wybiera najnowszy udany OddsPapi na main, tylko aktualny dzień Europe/Warsaw, do 10 udanych ABC (kolejka identyczna bajtowo), najnowszy udany audyt (maksymalny as-of nie starszy niż 48 h, nie z przyszłości), następnie istniejący build/check. Nie uruchamia dostawców, nie publikuje sam. Brak zgodnych danych oznacza odmowę przygotowania nowego pakietu, nie zastępowanie poprzedniego. Dodano 6 syntetycznych testów i odizolowane PR CI. Stan testów niepotwierdzony przy wpisie.
- panel/private-publisher.workflow.example.yml to nieaktywny szablon dla odrębnego prywatnego repo, ręczne workflow_dispatch z dry-run domyślnie, pin kodu silnika do zatwierdzonego SHA do uzupełnienia; publikacja tylko po jawnej zgodzie i konfiguracji sekretów. Brak nowych publicznych artefaktów danych. Nie tworzono tokenów ani prywatnego repo, nie aktywowano harmonogramu. Kolejne kroki: test CI, przegląd i merge; prywatne repo/runner z Actions read źródła i bucket-scoped R2 read/write; sprawdzenie odmowy dostępu i OWNER_EMAIL Secret; dry-run na aktualnym rzeczywistym cyklu, warunkowa publikacja, test na telefonie; dopiero potem harmonogram (propozycja po cyklach ABC/Odds i audytu). Nie zmieniano modeli, progów, workflow dostawców ani nie wykonywano nowych zapytań API sportowego.

- Aktualizacja: [CI selektora 45788170623](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45788170623) SUCCESS, job 139800153657, krok unittest SUCCESS. CI PWA 45788170464 nadal in_progress przy sprawdzeniu. PR #98 pozostaje draft do zakończenia regresji i przeglądu. Brak testu automatycznego przygotowania na rzeczywistych nowych artefaktach, brak automatycznej publikacji.


- 26.11 — właściciel utworzył osobne prywatne repo multimodel-private-sync i dodał do wybranych repo w integracji ChatGPT Codex Connector. Metadane API potwierdzają visibility=private, push=true. CI PWA 45788170464 i selektor 45788170623 SUCCESS; PR #98 scalono squash do main cbc0985fb47952bcd0caaa02138317dc3e39a548 po sprawdzeniu czterech zmienionych ścieżek (wyłącznie kod selektora, testy, odizolowane CI, szablon). W repo prywatnym dodano .github/workflows/publish-panel.yml (commit 8765d9fe0abfd12de829166882dcd6747527504f) z pinem ww. SHA, wyłącznie workflow_dispatch, dry-run domyślny, jawny gate vars.MM_PUBLICATION_ENABLED=true przed zapisem i warunek prywatnego repo/main; README z instrukcją (888f79b4dcf23c9e0d0aafef0c2b4cabb41c35d4). Brak harmonogramu, sekretów i uruchomienia workflow; nie twierdzić, że dry-run na rzeczywistych danych lub zapis R2 został wykonany. Następny krok: właściciel tworzy fine-grained PAT tylko kb-score-model, Actions read, zapis bezpośrednio w Actions secret MM_SOURCE_ACTIONS_READ_TOKEN prywatnego repo. Potem dry-run; R2 credentials i testy odmowy dostępu przed włączeniem publikacji. Nie wykonywano nowych zapytań API sportowego ani zmian matematyki.

- 26.11 — właściciel potwierdził zapis sekretu MM_SOURCE_ACTIONS_READ_TOKEN w prywatnym repo. Dwa pierwsze manualne dry-run (#1 45866723554, #2 45866950977) zakończyły się przed startem runnera; UI annotation wskazał payments/spending, ekran rozliczeń pokazał pełne $18/$18 compute w abonamencie, budżet Actions $0; właściciel ustawił $5 miesięcznie z blokadą i alertami (budżet konta, nie tylko MultiModel). Ponowienie #2 job 140076650690: checkout, Python, 6/6 testów selektora SUCCESS; przygotowanie przerwane `ValueError: no_current_warsaw_day_odds`. Odczyt istniejącego archiwum OddsPapi i metadanych działa; nie wykonano kompletnego build/check na aktualnych danych ani zapisu R2. Odczyt listy runów silnika: ostatni widoczny udany ABC 45463976377 i OddsPapi 45474771818 (24.11); ABC 45669953949 z 25.11 cancelled na audycie SHADOW, OddsPapi 45685253104 skipped; audyt OddsPapi 45744830393 z 26.11 SUCCESS. Brak widocznego udanego bieżącego cyklu ABC/OddsPapi przy sprawdzeniu. Selektor prawidłowo odmówił użycia starego pakietu jako bieżącego. Nie zmieniać warunku świeżości, nie ponawiać automatycznie dostawców; najpierw sprawdzić przyczynę braku bieżącego cyklu. Bez nowych zapytań sportowych, bez publikacji R2. Nie włączać harmonogramu przed kompletnym dry-run i testami bezpieczeństwa.


## 26.11.2026 — MM-05 — diagnoza przerwanego cyklu źródłowego i optymalizacja audytu (draft)

- Log ABC 45669953949, job 139402207175: prognozy/freeze zapisano na research/github-models-frozen commit a1613b4, cztery pliki 25.11/run 45669953949 (queues/frozen/markets/shadow), cutoff 18:00:16 UTC. Audyt ABC trwał od 18:13:46 do 19:18:08 UTC (64 min 22 s); SHADOW od 19:18:08 do anulowania 19:26:33 UTC. Czas od uruchomienia 17:56:18 niemal dokładnie 90 min, zgodny z timeout-minutes:90. Log potwierdza anulowanie, limit jest silnym wnioskiem z chronologii, nie osobnym komunikatem o timeout. Końcowy artefakt 15055364229 został przesłany mimo anulowania, nie kwalifikuje się jako kompletny sukces; nie pomijać gate. OddsPapi 45685253104 skipped wskutek cancelled. Brak udanego cyklu ABC/Odds 26.11 w odczytanej liście runów; przyczyna braku dzisiejszego uruchomienia harmonogramu nieustalona. Audyt OddsPapi 45744830393 i niezależny PDF 45747046495 SUCCESS 26.11. Brak nowego aktualnego kursu nie jest błędem PAT ani R2. Nie uruchamiano ponownie płatnych workflow.
- [PR #99](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/99), draft do faktycznej gałęzi silnika codex/multimodel-v2, head edbe2044a318f9138c3311eefa65d3a75e95925a. Propozycja wydajnościowa: CachedHistoricalPool tworzy raz na cutoff indeks wierszy spełniających oryginalne warunki publikacji/FINISHED, odrębny klucz znormalizowanej ligi dla resolvera i kanonicznej ligi/dokładnych uporządkowanych drużyn dla rozliczenia. Zachowany bezpośredni tor referencyjny, istniejące reguły i kolejność kandydatów, brak zmian wag/identyfikacji/okresu audytu. Dodano osiem testów parytetu (aliasy, konflikty, duplikaty, cutoff, provider ID, data i kolejność), CI offline na PR do gałęzi silnika. Status CI niepotwierdzony przy zapisie; przed merge wymagane testy regresji i pomiar na rzeczywistym archiwum, porównanie wyników z bezpośrednim torem. Nie zmieniano produkcyjnego kodu ani harmonogramu. Nie publikowano danych, nie dodawano sekretów. Kolejny krok: przegląd CI, benchmark i parytet na archiwum, odseparowanie długiego audytu od świeżego freeze jako osobny projekt bez osłabiania bramek; potem aktualny normalny cykl i dry-run publikatora. R2 nadal z poprzednim pakietem.


- 26.11 — [CI 45868960760](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45868960760), job 140079057429 SUCCESS; log potwierdza 8/8 parytetu syntetycznego, 4/4 regresji github_models settlement, 40/40 native MultiModel settlement, razem 52/52. W PR #99 dodano tools/mm_audit_real_benchmark.py (3832de550c9888b20e402a781dec28321fc8456e) oraz rozszerzono offline CI (0783f264916072596af5f1c742f8204224a08d65). Benchmark: niezmienne archiwum a1613b4514f34643812b3630d57c5e049fb4b8ad i istniejący artefakt 15055364229 z weryfikacją SHA256, history results/events z anulowanego cyklu wyłącznie do benchmarku, cutoff 25.11 18:13:46 UTC. Deterministyczna próba do 48 przypadków z różnych lig, dwa zbiory dowodów, porównanie pełnych wyników/wyjątków i pomiar czasu obu ścieżek; min 24 przypadki, brak różnic i przyspieszenie wymagane. To próba, nie dowód parytetu całego archiwum ani pomiar całego audytu ABC/SHADOW. CI 45869918811 queued przy sprawdzeniu. Żadne płatne API, żaden zapis R2, żadne zmiany produkcyjne ani ponowienie cyklu. Próba odczytu metadanych workflow dla wyjaśnienia braku harmonogramu 26.11 niedostępna przez integrację (odrzucony endpoint), przyczyna nadal otwarta. PR #99 nie scalony. Kolejne kroki: odczytać benchmark, rozszerzyć porównanie pełnego audytu na zamrożonych źródłach, dopiero potem wdrożenie i rozdzielenie generowania od audytu.


- 26.11 — [CI real sample 45869918811](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45869918811), job 140082361862 SUCCESS, log: 52/52 testów syntetycznych/regresji powtórnie; 48 przypadków, 29 lig, 96 porównań na dwóch zbiorach. Results 42 754 wiersze, 46 dopasowań/2 bez dopasowania, 23.735 s -> 0.956 s; events 25 759 wierszy, 28 dopasowań/2 bez dopasowania/18 blokad, 10.527 s -> 0.724 s. 0 rozbieżności, 34.262 s -> 1.680 s, 20.39x w próbie. To nie jest pomiar całego audytu. PR #99 uzupełniono o tools/mm_audit_full_parity.py (5c957b89442136a11724de21ec27d7fdbd7136e9) i job full-replay (40412f2c9eb9ca95d61b00e8639167d5bc4f1c03), zależny od sample parity; dwa osobne procesy z kodem kandydackim i referencyjnym pinem 5b8053df5de088844654ce1674fceb0e68f8d80c, identyczne archiwum a1613b4514f34643812b3630d57c5e049fb4b8ad, dowody 15055364229 ze sprawdzonym SHA256, identyczny cutoff. Porównanie SHA256 pełnych raportów, uporządkowanego transkryptu dopasowań/wyjątków, liczby wywołań i rekordów ABC/SHADOW, pomiar czasu; bez upload raportów, bez sekretów dostawców, offline po pobraniu archiwum. Publiczne repo i standardowy runner; limit zadania 150 min wyłącznie na test referencyjny. Wynik pełnego replay niepotwierdzony. PR pozostaje draft, brak produkcyjnego merge, zapisu R2 i nowych zapytań sportowych. Harmonogram publikatora nadal wyłączony.


- 26.11 — [CI full replay 45870290818](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/45870290818) SUCCESS, job 140084317593: ABC 36 archiwów, 11 083 rekordy, 13 341 wywołania lookup; 3399.302 s -> 102.768 s (33.08x). SHADOW 8 archiwów, 3486 rekordów, 968 lookup; 686.806 s -> 16.709 s (41.10x). Identyczne SHA256 pełnych raportów i uporządkowanych transkryptów wyników/wyjątków, 14 309 lookup, zero różnic. Łącznie 4086.108 -> 119.477 s (~34.2x). Wynik dotyczy pełnego zamrożonego archiwum z 25.11 przy konkretnym cutoff i tych samych dowodach, nie gwarancja przyszłego czasu. Ponowny parity SUCCESS. Po sprawdzeniu niezmienionych head/base i pięciu ścieżek PR #99 scalony squash do codex/multimodel-v2 commit 318b52db89c1baae1bc3288eaf3e60623b7fe382. Main workflow github-models-v2-daily-audit.yml odczytany: checkout codex/multimodel-v2, schedule 07:17 UTC, push tylko main i dokładna ścieżka workflow, więc poprawka dostępna dla następnego normalnego cyklu bez edycji workflow. Nie uruchamiano ręcznie nowych zapytań dostawców. Nie potwierdzono jeszcze nowego cyklu produkcyjnego ABC/Odds, pełnej synchronizacji aktualnego pakietu ani przyczyny braku harmonogramu 26.11. Nie zmieniono matematyki, progów, harmonogramów, kluczy R2 ani danych R2. Dalsze kroki: weryfikacja następnego normalnego cyklu, oddzielenie audytu od bieżącej generacji z zachowaniem bramek, dry-run aktualnego pakietu i testy bezpieczeństwa przed publikacją.


- 26.11 — stwierdzono nowy udany cykl ABC 45869887783, job 140082252031, artefakt complete 15146696479; cutoff 17:46:06 UTC, 512 fixture (20/57/184/165/28/33/25 na 26.11–02.12), daty 29–30.11 częściowe, brak missing/invalid. Freeze zapisano 4d92455. Cykl wystartował przed merge PR #99; nie jest dowodem produkcyjnej wydajności nowego indeksu. Audyt ABC/SHADOW zakończony sukcesem (SHADOW settled 1680). OddsPapi 45878745603, job 140112383569, artefakt 15146786684 SUCCESS; log SELECTED_FROZEN_QUEUE=frozen_source/queues/2026-11-26/45869887783.json; downstream PDF 45878745756 i 45878869098 SUCCESS. Istniejący audyt 45744830393, artefakt 15083881638 SUCCESS. To zastane runy, nie uruchomiono ich w tym kroku. Ponowiono wyłącznie nieudany job prywatnego dry-run 45866950977 (wcześniejszy gate publikacji skipped, publish=false) przez API, odpowiedź success=true; brak zapisu do R2, brak dodatkowych wywołań dostawców. PR #94 nadal draft/open, nie scalono, bo jego zmiana workflow main uruchomiłaby dostawców; możliwy malformed optional api_final_manifest nadal wymaga weryfikacji eksportu. Rozdzielenie generowania i audytu odłożono do odrębnego przeglądu zależności: OddsPapi gate workflow_run success, PDF i panel wymagają complete artifact oraz audytu; nie wolno po prostu osłabić gate na cancelled. Priorytet najpierw poprawny aktualny dry-run i R2, potem kontrolowany refaktor. Nie zmieniono harmonogramu ani modeli.

- 26.11 — prywatny dry-run 45866950977 job 140127842688 SUCCESS. Log potwierdza 6/6 testów, wybór bieżącego dnia Warsaw: odds 45878745603, audit 45744830393, abc 45869887783; przygotowanie pakietu i końcowa walidacja SUCCESS, forecast cutoff 2026-11-26T17:46:06.251096+00:00, audit 2026-11-26T03:07:35Z. Krok Conditional write to private R2 skipped, pakiet tymczasowy usunięty. Nie wykonano dodatkowych zapytań do sport API ani zapisu R2. MM-05 przechodzi do bramki bezpieczeństwa: test anonimowy oraz uprawnionego właściciela endpointu /api/panel/session i /api/panel/latest, test innego konta, weryfikacja OWNER_EMAIL Secret i R2 Public Access Disabled. Potem bucket-scoped R2 Object Read & Write token tylko mm-data i trzy sekrety prywatnego repo. MM_PUBLICATION_ENABLED nadal nie aktywowano; ręczny publish po udokumentowanych testach, następnie harmonogram. Brak bezpośredniej integracji z Cloudflare w dostępnych narzędziach; potrzebne czynności właściciela. Rozdzielenie audytu pozostaje osobnym etapem.

- 26.11 — testy Access potwierdzone przez właściciela: zalogowany /api/panel/session zwrócił komunikat aktywnej sesji; po zamknięciu incognito niezalogowane /api/panel/session i /api/panel/latest skierowały do ekranu logowania. Próba innego Google account zwróciła niewłaściwy email/hasło, więc nie potwierdza odmowy przez Access po poprawnym uwierzytelnieniu. Właściciel odczytał konfigurację polityki Access i potwierdził, że tylko on ma dostęp; zrzut niedostępny. Nie oznaczać testu wrong-owner jako end-to-end PASS; istnieją testy jednostkowe JWT/email. Przed aktywacją R2 sprawdzić typ OWNER_EMAIL w runtime Worker i wyłączony publiczny dostęp do bucketu. Publikacja nadal nieaktywna. Żadnych sekretów w rejestrze.

- 26.11 — właściciel zdecydował o uproszczeniu konfiguracji prywatnej aplikacji. Rezygnacja z dodatkowego testu poprawnego logowania obcym kontem (pozostaje niepotwierdzony E2E) oraz wymogu zmiany OWNER_EMAIL z Text na Secret (adres nie jest credential). Zachować istniejącą autoryzację Access/JWT, ograniczenie właściciela, prywatny R2, sekrety kluczy w prywatnym GitHub i walidację pakietów. Dotychczasowe potwierdzenia właściciela uznano za wystarczające do przejścia do konfiguracji tokenu R2 Object Read & Write wyłącznie mm-data. Żadnych zmian produkcyjnych w tym kroku; publikacja nadal nieaktywna do skonfigurowania kluczy i pierwszego ręcznego zapisu. Brak nowych zapytań dostawców.

- 26.11 — właściciel utworzył Account API token R2 MultiModel Sync z Object Read & Write wyłącznie mm-data (potwierdzenie UI). Dane uwierzytelniające były widoczne na przesłanych zrzutach; zalecono unieważnienie i wymianę, właściciel świadomie zdecydował pozostawić obecny token. Właściciel potwierdził zapis trzech sekretów MM_R2_ACCESS_KEY_ID, MM_R2_SECRET_ACCESS_KEY, MM_R2_ACCOUNT_ID w prywatnym repo. Wartości nie są odczytywane ani zapisywane w rejestrze. Następny krok: właściciel ustawia Actions repository variable MM_PUBLICATION_ENABLED=true, uruchamia manualny workflow z publish=true, sprawdzić wynik warunkowego zapisu i synchronizację urządzenia. Harmonogram jeszcze nieaktywny; nie wykonano zapisu R2 w tym kroku.

- 26.11 — pierwsza publikacja manualna 45899433229, job 140181299747 FAILURE. Gate aktywacji skipped, selector/build/check/dependency SUCCESS. Conditional write to private R2 zatrzymany przed utworzeniem klienta S3: ValueError invalid_private_storage_config. Kod pinned cbc0985 sprawdza account ID jako dokładnie 32 znaki hex i nazwę bucketu; workflow ma stałe prawidłowe mm-data, zatem najprawdopodobniej nieprawidłowa wartość MM_R2_ACCOUNT_ID. Nie testowano jeszcze rzeczywistego uwierzytelnienia R2 ani zapisu, pozostałe klucze niezweryfikowane. Właściciel ma poprawić wyłącznie sekret account ID (sam identyfikator, bez URL/spacji). Nie zmieniono kodu, nie wykonano dodatkowych zapytań sportowych ani zapisu R2.

- 27.11 10:06 Warsaw — druga próba 45899433229 job 140182611806 (26.11 21:41 UTC): pakiet aktualny i poprawny, GetObject R2 odrzucony InvalidArgument: Credential access key has length 13, should be 32. Account ID przeszedł walidację formatu, uwierzytelnienie jeszcze niepotwierdzone. Właściciel następnie potwierdził poprawienie kluczy S3 w GitHub. Odczyt listy runs 27.11: audit 45930590218 SUCCESS, ostatni ABC 45869887783 i odds 45878745603 nadal z 26.11, brak dzisiejszego cyklu ABC/odds. Nie ponowiono publikacji, ponieważ selektor wymaga bieżącego dnia Warsaw. Kolejny test po normalnym cyklu, bez dodatkowego uruchamiania dostawców. Harmonogram publikacji wciąż nieaktywny; żadnego zapisu R2 nie potwierdzono.


- 27.11 — właściciel zatwierdził niezbędne wywołanie OddsPapi w celu naprawy cyklu. PR #94 draft nie był mergeable; zastosowano wyłącznie jego jednoliniową poprawkę manifestu na aktualnym main, commit 7ed6c2451126a2596a9a24a061a49f267c82d82a. Istniejący push-path powinien uruchomić normalny ABC i po sukcesie OddsPapi; brak potwierdzenia startu i wyniku, integracja nie udostępnia pełnej listy runów. Nie uruchamiać dodatkowego cyklu w ciemno. Zachowano harmonogram, matematykę, limity i bramki. Następnie sprawdzić aktualny cykl, publikację R2, przyczynę nieregularnego schedule i zaprojektować rozdzielenie audytu bez osłabienia complete artifact. Nie potwierdzono zapisu R2.


- 28.11 14:12 Warsaw — ABC 46143751500 SUCCESS (complete artifact 15263278288), OddsPapi 46145785656 SUCCESS (artifact 15263856289, kolejka Warsaw 2026-11-28), audit 46099122861 wybrany i zwalidowany przez publikator. Po korekcie kluczy ponowiono wyłącznie nieudane zadanie publikacji 45899433229, job 140989001445 FAILURE. Walidacja aktualnego pakietu SUCCESS; GetObject R2 zwrócił SignatureDoesNotMatch. Brak potwierdzonego zapisu R2. Właściciel powinien zweryfikować zgodność pary S3 Access Key ID / Secret Access Key i konta R2, w razie potrzeby wygenerować nową parę dla mm-data. Nie ponawiać przed potwierdzeniem korekty. Nie uruchomiono dostawców ani nie zmieniono modeli lub harmonogramu.


- 28.11 14:28 Warsaw — po potwierdzonej wymianie pary kluczy S3 ponowiono wyłącznie nieudane zadanie prywatnej publikacji 45899433229. Job 140993489724 SUCCESS, selektor potwierdził bieżący dzień Warsaw i źródła ABC 46143751500, OddsPapi 46145785656, audit 46099122861. Conditional write to private R2 SUCCESS; końcowy log 13:28:06 UTC: published. Pierwszy rzeczywisty zapis R2 potwierdzony. Nie wykonywano dodatkowych zapytań do dostawców ani zmian modeli, harmonogramu lub walidacji. Następny krok: test przycisku Pobierz dane w aplikacji, sprawdzenie daty synchronizacji i widoczności aktualnych prognoz, kursów oraz audytu. Monitoring pierwszej publikacji można zakończyć; harmonogram GitHub pozostaje bez zmian.


- 28.11 — właściciel potwierdził w aplikacji w trybie incognito komunikat „Pobrano i zweryfikowano pakiet”. Pierwszy test pobrania i walidacji po publikacji R2 zakończony sukcesem według relacji właściciela. Zwykły Chrome wcześniej ERR_FAILED; przyczyna nieustalona. Brak niezależnego potwierdzenia daty synchronizacji, zawartości ekranów i trwałości offline. Następnie zweryfikować te elementy, zwykłą sesję Chrome oraz stabilność wdrożeń. Bez zmian modeli, harmonogramu i dodatkowych zapytań API.


## 28.11.2026 — plan dalszych prac po pierwszej publikacji (backlog, nie wdrożenie)

Właściciel potwierdził, że aplikacja po synchronizacji w incognito działa i wyświetla dane. Nie potwierdzono niezależnie trwałości offline ani zwykłej sesji Chrome. Priorytety do zatwierdzenia:
1. MM-05: automatyczny prywatny publikator po kompletnym bieżącym cyklu ABC/OddsPapi i dopuszczalnym audycie; bez duplikacji, zachować poprzedni pakiet, osobne daty źródeł, statusy i powiadomienia tylko o błędach wymagających działania. Proponowany test odbioru: trzy kolejne poprawne dzienne cykle bez ręcznej obsługi. Nie włączać harmonogramu przed zatwierdzeniem i sprawdzeniem zależności.
2. Stabilizacja: diagnoza nieregularnego schedule, budżetu i timeoutów; zaprojektować niezależne generowanie/freeze/kursy oraz rozliczenie/audyt, zachować bramki kompletności, aktualności, zgodności kolejki i limitów. Nie powtarzać zakończonej optymalizacji PR #99 (34.2x, zero różnic). Testy regresji, parytetu i awarii; rejestr statusów cyklu. Bez dodatkowych płatnych zapytań.
3. MM-06: audyt graficzny i opisowy ABC/SHADOW per model, rynek, linia, przedział p, liga (gdy próba wystarcza), okres; liczba niezależnych meczów i pozycji, trafność, Brier, log loss, kalibracja, symulowany ROI tylko dla zweryfikowanych kursów i rozliczeń; jawne braki, push/void i nieporównywalne próby. Najpierw sprawdzić aktualny audyt i kontrakt; szczegółowe rozliczenia ABC nadal wymagają ekspozycji i ścisłego powiązania, bez dopasowania po nazwie. Testy na istniejących danych, bez zmiany matematyki.
Backlog pozostały (nie wykonywać w tym kroku):
- MM-07: odczytać aktualną liczebność niezależnych meczów, progi 20/100 i chronologiczny holdout; panel postępu, eksperymenty Platt/izotoniczna/wagi ABC tylko po spełnieniu odpowiednich bramek, porównanie out-of-sample, brak automatycznej promocji. Historyczny wpis 59/100 nie jest aktualnym pomiarem.
- Osobna definicja i walidacja quality_score 67/100; nie utożsamiać z p*100. TOP pozostaje zablokowany do zatwierdzenia; kurs >=1.20, maks. 3 różne pozycje/mecz, dokładne linie Superbet.
- Uzupełnienie strzałów ogółem/celnych oraz brakujących rynków i ocen double chance, wyłącznie przy zweryfikowanych źródłach.
- Rozbudowa prywatnego archiwum, historii wersji modeli, szczegółowych rozliczeń i identyfikatorów źródłowych.
- Test normalnego Chrome, instalacja PWA na OPPO i komputerze, trwałość IndexedDB po przeładowaniu i offline, browser E2E, lockfile npm, kontrola niepotrzebnych deploy po zmianach dokumentacji/danych. Nie przebudowywać działającego Access/R2 bez potrzeby.
- Zachować istniejące ograniczenia dostępu, nie ujawniać sekretów; wcześniejsze zalecenie rotacji ujawnionych kluczy pozostaje aktualne, bez wymuszania zmian w tym kroku.
Wpis planistyczny na polecenie właściciela; nie zmieniono modeli, workflow, harmonogramów, danych ani konfiguracji Cloudflare; brak dodatkowych wywołań API sportowych.

- 28.11 — rozpoczęto etap 1 po zgodzie właściciela. Prywatny PR #1 feat/scheduled-publication (draft): osobna bramka MM_SCHEDULE_ENABLED, zachowana MM_PUBLICATION_ENABLED, pin silnika, concurrency i walidacja. Proponowane dwa sprawdzenia 10:47 i 14:47 UTC; brak bieżącego cyklu w trybie schedule oznacza oczekiwanie bez zapisu R2, inne błędy pozostają błędami, manualny tryb zachowuje rygor. Przegląd potwierdził zależność OddsPapi od pełnego sukcesu ABC i limit audytu 48h. Nie scalono ani nie aktywowano harmonogramu; testy CI i ocena budżetu pozostają otwarte. Brak nowych wywołań sport API i zmian modeli. Etapy 2–3 nadal otwarte.

- 28.11 — prywatny PR #1: CI 46162672584, 6/6 testów selektora OK, błędna nazwa pliku test_panel_publish.py spowodowała NO TESTS RAN (exit 5), test workflow pominięty. Poprawka b22af0386b1877e41e0601a85dd38c2c94345a37: jawne testy rzeczywistego compare/publish z atrapą R2 (identyczny, nowszy, starszy, konflikt, awaria, IfMatch), zachowano testy selektora i skryptu workflow. Nowy commit powinien wyzwolić PR CI; przy pierwszym odczycie brak run. PR #100 zawiera projekt rozdzielenia, implementacja dopiero po zielonym CI zgodnie z poleceniem właściciela. Bez aktywacji harmonogramu, zmian modeli i zapytań sport API.


- 29.11 — diagnoza zgłoszenia starej migawki 28.11: odczyt list runów obu repo wykazał brak bieżącego cyklu ABC/OddsPapi, ostatnie udane ABC 46163510526 i odds 46164801542 z 28.11, ostatni zapis R2 45899433229. Audit 46210143421 anulowany po ok. 30 min na Replay A/B/C, downstream PDF skipped. CI prywatnego PR #1 46198724016 SUCCESS (job 141145769167: 6/6 selector, publisher regression, 7 przypadków skryptu przygotowania). PR #1 po sprawdzeniu diff/head scalony squash 6a36c0d601d883641505e45562eb10e495237fa2. Dodatkowy commit 9708ed447784d537ec5a0a70ed6880e89cd63c3b: druga pora publikacji 19:47 UTC zamiast 14:47 UTC ze względu na faktyczne późne zakończenia źródeł; pierwsza bez zmian 10:47 UTC; użycie istniejącej bramki MM_PUBLICATION_ENABLED zamiast osobnej MM_SCHEDULE_ENABLED, bez zmian autoryzacji i weryfikacji pakietu. To korekta konfiguracji po CI; odczyt main potwierdza zapis, osobnego CI jeszcze nie wykonano. Audit workflow commit b5b23c1ce6ec6108fc6389ea4e0775624fdcdc0f: limit 60 zamiast 30 min jako ograniczona naprawa timeout, bez zmian matematyki i bez płatnych wywołań OddsPapi; push-path powinien uruchomić audit, nie potwierdzono końcowego sukcesu. Nie potwierdzono aktualnego cyklu ABC/OddsPapi ani publikacji 29.11; nie zmieniać reguły świeżości. Integracja nie umożliwia nowego workflow_dispatch; jeśli normalny cykl nie wystartuje, właściciel może go ręcznie wywołać. Monitorować audyt, cykl i publikację w istniejącym zadaniu. Rozdzielenie źródeł i audytu oraz optymalizacja czasu replay nadal otwarte. Nie zmieniono kluczy, progów ani danych R2.

- 29.11 — PR #100: rozpoczęto implementację na feat/mm-split-forecast-audit. Dodano nieaktywne workflow mm-split-forecast-candidate.yml (92e9616, e55f80f) i mm-split-audit-candidate.yml (d0553bb). Oba joby mają bezwarunkowe if false; brak schedule i triggerów płatnych. Forecast zachowuje dotychczasowe kroki i przekazuje verified results/events oraz SHA silnika, archiwum przed zapisem i po freeze. Audit odtwarza kroki rozliczenia z przypiętych SHA i danych handoff, bez dostawców. Wymaga jeszcze bramki metadanych udanego run/attempt, deterministycznego cutoff i daty, testu parytetu oraz dostosowania OddsPapi i kontraktu panelu; nie jest gotowy do aktywacji. Dotychczasowy main i płatne triggery bez zmian w tej iteracji. CI publikatora 46198724016 już zapisane wcześniej, nie powtarzano. Nie potwierdzono budżetu ani nowych cykli publikacji.


- 29.11 23:13 Warsaw — odczyt kandydatów PR #100 potwierdził zapis daty Warsaw, AUDIT_AT, SHA256 handoff i kontrolę metadanych udanego run/attempt (poprzednie commity 5579a62 i 799e52c). Dodatkowy commit 92e82fd16e6660a880f0f8a70bfdbd4b65dc5680 sprawdza bezpośredniego rodzica freeze SHA i obecność nowych wpisów frozen/queues/markets dla dokładnego run/day oraz ich brak w archiwum przed zapisem. CI dla 799e52c nie zwróciło runów PR; brak potwierdzenia testów nowej poprawki. Oba workflow nadal if false. Następne: offline testy handoff i lineage, parytet, OddsPapi i kontrakt panelu. Budżet bieżący niezweryfikowany; bez nowych wywołań dostawców i aktywacji. CI 46198724016 już zapisano, nie powtarzano.

- 30.11 — PR #100 commit 79ff0f53eabd0020369762c80d39008901e70b5a: usunięto continue-on-error dla SHADOW, dodano obowiązkową kontrolę niepustych raportów ABC/SHADOW/PDF/manifestu oraz parsowalności trzech JSON przed upload. Workflow nadal bezwarunkowo nieaktywny. CI dla 92e82fd nie zwróciło runów; nowa poprawka nieprzetestowana. Prywatny PR #1 potwierdzony jako merged; trzy cykle i bieżący budżet nadal niepotwierdzone. Bez zmian produkcyjnych i wywołań dostawców. Następnie offline testy handoff, parytet oraz zależności OddsPapi/panelu.


- 30.11 — P0 aktualność: zrzut właściciela z działającej aplikacji na komputerze pokazuje import 30.11 14:08, prognozy 28.11 13:20, audyt 28.11 04:05, 79 różnych rozliczonych meczów w tej migawce (nie aktualna próba). Cloudflare Deployments Ready, ponowne buildy również po zmianach dokumentacji; telefon nadal zgłaszał 404. Prywatny workflow main odczytany: schedule 10:47/19:47 UTC, gate MM_PUBLICATION_ENABLED, brak świeżego źródła zachowuje poprzednią migawkę. Brak pełnego listowania aktualnych runów i rozliczeń w dostępnym konektorze; wyszukiwanie powiadomień Gmail nie ujawniło nowszych wiadomości dla tych repo po 28.11, nie jest to dowód braku uruchomień. PR #100 nadal draft, brak widocznego PR CI dla 79ff0f53. Dodano tests/test_mm_split_handoff.py na gałęzi PR #100, commit 362d7f8c81b9ca130553ef3746e8aff9b5cb6a53. Lokalnie 9/9 testów na skopiowanym dokładnym bloku pins workflow i pliku testów; Git blob pliku testowego zgodny z repo (4cf0ba5eef8ec3a258993cb356fa00a0682d6350). Test syntetyczny, nie pełne CI ani parytet archiwum. Brak PR CI dla nowego commitu przy odczycie. Następne: pełny odczyt dzisiejszych runów ABC/Odds/audyt/publikator przez gh/Codex i kontrola budżetu; dopiero na aktualnych istniejących źródłach ewentualne ponowienie samej publikacji. Kontynuować testy lineage, offline parytet i migrację kontraktu PR #100. Bez zmian harmonogramu, produkcyjnego kodu, kluczy i wywołań sport API. Nie oznaczać P0 jako zamkniętego.

## 30.11.2026 — P0: aktualność R2 i testy PR #100

**Stan o 17:49 czasu warszawskiego.** Paginowany odczyt `gh api` obu repozytoriów za 29–30.11 objął uruchomienia utworzone do tej godziny, ich próby, zadania, kroki i listy artefaktów. Godziny w tabeli są w Europe/Warsaw.

| Dzień i proces | Uruchomienie i wynik |
|---|---|
| 29.11, audyt OddsPapi | [46210143421](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46210143421), 02:13–02:43, anulowany na replay ABC. Adnotacja joba 141181795187 potwierdza przekroczenie limitu 30 min. Artefakt 15289104970 jest częściowy. Niezależny PDF [46212504616](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46212504616) pominięty. |
| 29.11, audyt OddsPapi po zwiększeniu limitu do 60 min | [46269820577](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46269820577), 14:53–15:27, sukces, artefakt 15315181202. Niezależny PDF 46272961091 sukces. |
| 29.11, cykl ręczny ABC → OddsPapi | ABC [46280609045](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46280609045), 16:50–17:11, sukces, 374 fixture / 53 na dzień zamrożenia, complete 15318577936. OddsPapi [46282578322](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46282578322), 17:11–17:12, sukces, artefakt 15318980960, kolejka dokładnie tego runu ABC. 3 A5 / dwa PDF / reguły rynków (46282578318 / 46282674677 / 46282674691) sukces. |
| 29.11, cykl harmonogramu ABC → OddsPapi | ABC [46282697358](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46282697358), 17:12–17:30, sukces, 364 fixture / 43 na dzień zamrożenia, complete 15319004228 i forecast 15318784838. OddsPapi [46284432004](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46284432004), 17:30–17:31, sukces, artefakt 15319396678, kolejka dokładnie tego runu ABC. 3 A5 / dwa PDF / reguły rynków (46284432105 / 46284530889 / 46284530868) sukces. |
| 29.11, niezależny smoke ABC | [46284372079](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46284372079), 17:30–18:15, anulowany podczas rozliczeń. Adnotacja Actions potwierdza limit 45 min. Publikator korzysta z innego workflow ABC podanego wyżej. |
| 30.11, prywatny publikator | [46336144490](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/46336144490), 02:39, job 141576812953 zakończony sukcesem technicznym. Selektor zapisał `Waiting for current source cycle; previous R2 snapshot retained.` Walidacja pakietu, instalacja zależności publikatora i krok zapisu do R2 miały status `skipped`. Jedyne widoczne uruchomienie publikatora w badanym oknie. |
| 30.11, audyt OddsPapi | [46337714225](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46337714225), 02:55–03:40, sukces, artefakt 15341953976, 79 różnych rozliczonych meczów w bramce kalibracji. Niezależny PDF 46342331198 sukces. Brak uruchomienia ABC lub OddsPapi dla nowego cyklu 30.11 w chwili odczytu. |

**Przyczyna zachowania pakietu 28.11.** Źródła z 29.11 zakończyły się sukcesem, ale 29.11 Actions nie zarejestrował uruchomienia publikatora. Automatyczny publikator został scalony o 14:52, po skonfigurowanej godzinie 11:47. Odczytany pierwszy run harmonogramu wystartował po północy, kiedy najnowsza kolejka OddsPapi miała datę 29.11. Selektor wymaga bieżącego dnia Europe/Warsaw i pominął zapis. Tym samym ostatnim potwierdzonym zapisem pozostaje run 45899433229, próba 4, z 28.11. Audit z 30.11 jest poprawny, ale sam nie stanowi kompletnej migawki.

- **Harmonogram.** ABC ma cron 08:17 i aktywny workflow. Na 29.11 run schedule powstał o 17:12, z odchyleniem 8 h 55 min. Prywatny wydawca ma na main godziny 11:47 i 20:47. API GitHub potwierdza typ `schedule` dla uruchomienia o 02:39, lecz nie wskazuje instancji crona ani wewnętrznej przyczyny opóźnienia. Żaden z dwóch cykli ABC/OddsPapi z 29.11 nie osiągnął limitu czasu. Timeout audytu został potwierdzony w adnotacji Actions. Dwa przebiegi po podniesieniu limitu z 30 do 60 min przeszły w około 34 min 33 s i 45 min 04 s.
- **Budżet.** Prywatny runner wystartował i zrobił testy selektora, co potwierdza dostępność wykonania o 02:39. Endpointy rozliczeń Actions i użycia na koncie zwróciły 403 dla bieżącego tokenu integracji. Odczyt aktualnej kwoty budżetu pozostaje otwarty. Historyczna nastawa 5 USD z 26.11 nie jest odczytem salda.
- **Publikacja.** Sumy SHA-256 i CRC pięciu istniejących ZIP zgodne. Kolejka z ostatniego ABC z 29.11 była bajtowo identyczna z kolejką OddsPapi. Selektor i walidator przypięte przez wydawcę zbudowały lokalny pakiet przy odtworzonym czasie 29.11 17:33. W czasie rzeczywistym 30.11 selektor zwrócił `no_current_warsaw_day_odds` przed pobraniem ABC lub utworzeniem nowego pakietu. Aktualny zestaw wymaga udanego ABC z dokładną kolejką OddsPapi z bieżącego dnia oraz audytu w limicie 48 h. Odczyt R2 opiera się na historii publikatora i zgłoszeniu właściciela. W tym kroku wykonano zero zapisów do R2 i zero nowych wywołań płatnych dostawców.

**PR #100.** [Commit bf8f793](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/bf8f79394fcfbb4309b55bb559a1457ab326d850) wiąże handoff z dokładnym runem i próbą, zachowuje oryginalny cutoff i manifest obserwacji oraz sprawdza wyłączny bezpośredni przyrost archiwum i SHA-256 zamrożonych plików. Artefakt audytu dostarcza JSON ABC/SHADOW, PDF, dowody rozliczeń i manifest pochodzenia. Oba joby pozostają z `if: false`, PR pozostaje draft. Produkcyjna migracja konsumentów OddsPapi i panelu jest odrębnym krokiem.

- **Offline, 97/97 testów ukierunkowanych:** handoff i archiwum 20, selektor 6, integralność eksportu 10, regresje bieżącego cyklu 13, indeks audytu 8, rozliczenia native 40. Oba pliki workflow parsują się i mają wyłącznie ręczny trigger z nieaktywnym jobem. Szeroki zestaw silnika `test_github_models*.py` na produkcyjnym pinie `318b52d` uzyskał 217/222. Pięć niepowodzeń w istniejących testach dotyczy oczekiwanych liczności filtrów ABC, tożsamości obiektu cache i liczby generowanych rynków. PR #100 nie zmienia tego silnika. Brak runu PR CI w odczycie po publikacji poprawki.
- **Parytet na rzeczywistym archiwum.** Z ABC 46282697358 odtworzono wejście dla kandydackiego audytu. Archiwum przed zapisem `9ed2a83c3c82ec8007ec250db5a5b5beaa7694f5`, freeze `ff5fe9af19fa993b21e8d1ab5fea2a57f711e4d0`, silnik `318b52db89c1baae1bc3288eaf3e60623b7fe382`, freeze 29.11 17:17:00.577218, cutoff audytu 17:27:09. Zgodne bajtowo: 23 wspólne pliki prognoz, cztery utrwalone wpisy Git, raport ABC (42 migawki, 84 687 rekordów przed deduplikacją), SHADOW (14 migawek, 1 800 rozliczonych prognoz), dwa JSON dowodów i manifest obserwacji. Zgodność treści PDF potwierdzono przez `pdftotext -layout`. Złożone lokalnie wejście forecast+audit dało dziewięć sekcji panelu identycznych bajtowo z połączonym przebiegiem. Zewnętrzne połączenia Pythona były zablokowane, a Git używał lokalnego archiwum. Test stanowi dowód dla tego zamrożenia, z odtworzonym handoff, przed integracją zależności produkcyjnych.

## 30.11.2026 — Rozdzielenie cyklu MultiModel i publikacja po gotowości

**Kandydat do kontrolowanego wdrożenia.** [PR #100, commit 58218ef](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/100) rozdziela prognozowanie i zamrożenie danych od audytu historycznego ABC/SHADOW. Prognozy mają jedno wejście dzienne. Po udanej próbie OddsPapi i niezależny audyt mogą pracować równolegle. Audyt zachowuje oryginalny cutoff, pre-write SHA i dowody rozliczeń. Identyfikator i numer próby prognoz spajają OddsPapi, raporty i eksport panelu. Tryb łączony zachowano pod przełącznikiem do wdrożenia etapowego i powrotu. [Instrukcja przełączenia i rollbacku](https://github.com/karolbarankiewicz1984-ui/kb-score-model/blob/58218ef01292489347cf4b07cbcfdd86e8066be1/docs/MULTIMODEL_SPLIT_DESIGN.md)

- **Koszt i odporność.** Przed dotychczasowym płatnym krokiem ABC/OddsPapi jest atomowa dzienna rezerwacja Git, wspólna dla obu trybów. Równoległa druga próba, ponowienie joba i niepewny stan rezerwacji zatrzymują dostęp do dostawcy. Po udanym dostępie potok dalszych raportów, audytu i publikacji korzysta z zachowanych artefaktów. Cron ABC pozostaje punktem normalnego startu. Koordynator publikacji reaguje na gotowość danych, a linkowane uruchomienie prywatne sprawdza ten sam dzień Warszawy. Przy włączonym trybie zdarzeniowym jeden dispatch dziennie zastępuje poranne sprawdzenie, a wieczorne sprawdzenie jest zapasem.
- **R2 i panel.** [Prywatna gałąź f5c8355](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/tree/feat/multimodel-split-event-publication) jest przypięta do testowanego commitu 58218ef. Zapis wymaga kompletu źródeł, aktualności sprawdzanej po odczycie poprzedniej migawki oraz warunku ETag. Brak audytu, opóźnione zdarzenie, pomylenie próby i konflikt R2 chronią poprzedni obiekt. Panel pokazuje osobno dzień zamrożenia prognoz, zakres dat dopasowanych kursów oraz wiek komponentów audytu. Pakiety łączone i rozdzielone zachowują kontrakt dziewięciu sekcji.
- **Pięć testów silnika.** Cztery oczekiwania pochodziły sprzed zatwierdzonego commitu 5b8053d. Pomijały podwójną szansę oraz dodatkowe linie bramek i rożnych. Piąte oczekiwanie dotyczyło tożsamości listy przekazywanej do funkcji, którą po PR #99 zastępuje indeks. Testy w [PR #101, commit e58807b](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/101) sprawdzają konkretne pozycje, progi i prawdopodobieństwa, pełny zatwierdzony zestaw linii, tożsamość drużyn i parytet faktycznych wyników z wejściem bez indeksu. Odtworzono przyczyny w historii kodu. Obliczenia silnika na tych ścieżkach są zgodne z kontraktem, a zmiany w tej gałęzi dotyczą czterech plików testowych.
- **Wyniki offline.** Python 760/760 na PR #100 (w tym 138 testów MultiModel), 1 285/1 285 na gałęzi silnika (w tym poprzednio czerwony zestaw 222/222), 38/38 testów panelu i build TypeScript/Vite, 4/4 testów dokładnego skryptu workflow prywatnego. Zmodyfikowane workflow przechodzą actionlint. Przypadki awaryjne obejmują wyścig rezerwacji, nieudane ponowienie, brak audytu, przerwany handoff, zmianę północy Warszawy oraz warunkowy konflikt zapisu R2.
- **Parytet na zapisanym cyklu.** Wykorzystano zachowane archiwa ABC 46282697358, OddsPapi 46284432004, audytu 46269820577 i wynik poprzedniego odtworzenia historycznego ABC/SHADOW. Nowy selektor i eksporter połączyły dokładne źródła, zachowały cztery role w manifeście i wyprodukowały dziewięć sekcji identycznych bajtowo z trybem łączonym. Dwa PDF renderowane oboma drogami miały zgodny tekst po `pdftotext -layout`. Materiał wejściowy pochodzi z 29.11. Próba była historyczna i offline.
- **Stan wdrożenia i blokery.** PR-y #100 i #101 pozostają draft, a prywatna gałąź pozostaje kandydatem. Do kontroli przed uruchomieniem produkcyjnym są aktualny komplet źródeł i prywatny dry-run, dostępność budżetu Actions w istniejącym limicie oraz konfiguracja chronionego środowiska GitHub z poświadczeniem dispatch ograniczonym do prywatnego repo. Instrukcja zachowuje rezerwacje i ostatnią poprawną migawkę przy rollbacku. W tej iteracji wykonano 0 dodatkowych płatnych wywołań API i 0 zapisów do R2. Produkcyjne harmonogramy, sekrety R2 i ustawienia budżetu bez zmian.
- **GitHub Actions na dokładnym head 58218ef.** Wszystkie 6 sprawdzeń PR #100 zakończyło się sukcesem. Runy 46479985143 (selektor, handoff, integralność i integracja), 46479984690 (eksport), 46479985203 (PWA), 46479984700 (bieżący cykl), 46479985100 (rzeczywiste archiwum) i 46479985421 (SHADOW strzały). PR #101 ma pełny wynik lokalny, a w odczycie GitHub nie miał uruchomienia CI. Testy prywatnej gałęzi wykonano lokalnie. [Sprawdzenia PR #100](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/100/checks)
- **Odczyt produkcji około 19:05 Warsaw.** Na 30.11 na main widoczny jest zakończony audyt kursowy 46337714225. Nadal brak ABC/OddsPapi bieżącego dnia. Jedyny run prywatny 46336144490 to opisane wyżej pominięcie zapisu. Aktualnej migawki do weryfikacji produkcyjnej w tym kroku nie było.


- 30.11 — przegląd przed wdrożeniem po drugiej sesji Codex. PR #100 58218ef01292489347cf4b07cbcfdd86e8066be1: 25 ścieżek, draft, mergeable według API; main względem head ma 15 własnych commitów (dane, rejestr oraz niezależny limit audytu), brak nakładających się ścieżek w porównaniach. Nie scalono: nadal brak bieżących źródeł/dry-run i potwierdzenia budżetu, nie zweryfikowano ustawień bramek ani kolejki produkcyjnej. PR #101 e58807b: sprawdzono diff czterech testów, zatwierdzone linie i rzeczywisty parytet cache zamiast tożsamości obiektu; brak CI dla head, lokalny wynik opisany wcześniej. Dodano ograniczone publiczne CI offline na jego gałęzi (commit 93bd2a7f776e42b3c905edb63b94a085bf814802), standardowy runner, limit 10 min, cztery zmienione moduły i istniejące testy parytetu indeksu, blokada połączeń socket, brak sekretów dostawców. Pierwszy odczyt nowego CI nie zwrócił runu; nie oznaczać jako PASS. Prywatna gałąź feat/multimodel-split-event-publication: wykryto błąd CI, sed zastępował literalny SHA zamiast __REVIEWED_ENGINE_SHA__; naprawiono i dodano kontrolę dokładnego pinu (99bd92a5e20a70c2f73df4b64eee80552dd87640). Odczyt obu plików potwierdził identyczność szablonu po podstawieniu pinu; nie jest to wynik prywatnego CI. Nie otwarto prywatnego PR, który uruchomiłby runner, przed potwierdzeniem dostępnego budżetu. Następne: potwierdzić saldo/limit w UI właściciela, uruchomić prywatny CI i dry-run na aktualnych źródłach, zweryfikować CI #101, wykonać kontrolowane przełączenie zgodnie z instrukcją, bez podwójnych płatnych triggerów. Nie zmieniono produkcyjnych workflow, matematyki, sekretów ani R2; zero dodatkowych wywołań sport API.


- 30.11 — właściciel przesłał ekran GitHub Billing: Actions billable usage $0.05, compute $18/$18 included, storage 0.4/2 GB, reset limitów za 1 dzień. Ekran nie pokazuje aktualnego ustawienia budżetu ani blokady $5; nie zwiększano limitu, prywatny CI i przełączenie nadal czekają na potwierdzenie. PR #101 head 93bd2a7f776e42b3c905edb63b94a085bf814802: CI 46481651126, job 142070291235 SUCCESS, krok testów zmienionych modułów i parytetu bez sieci SUCCESS. Sprawdzono dokładny head, bazę 318b52d bez rozbieżności oraz pięć ścieżek (cztery pliki testowe i offline CI). Oznaczono ready i scalono squash do codex/multimodel-v2, commit aff5610842803417f6823f0d08bfd3e62eca06bf. Nie zmieniono obliczeń silnika ani workflow płatnych dostawców. PR #100 i prywatna gałąź publikatora nadal oczekują na kontrolowane wdrożenie. Nie uruchomiono dodatkowych dostawców ani zapisu R2.


- 30.11 — właściciel przesłał ekran Budgets and alerts: budżet Actions na poziomie konta $5.00, wykorzystanie $0.05 (1%), pozostała kwota względem budżetu $4.95; ekran nie potwierdza ustawienia stop usage po osiągnięciu limitu. Nie zmieniano budżetu. Utworzono prywatny [PR #2](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/2) draft, head 99bd92a5e20a70c2f73df4b64eee80552dd87640, pin silnika 58218ef, testy offline z limitem 10 min. Otwarcie PR umożliwia CI; pierwszy odczyt nie zwrócił runów. Brak scalenia i aktywacji; PR #100 nadal draft, #101 potwierdzony jako merged. Przed przełączeniem konieczne: wynik prywatnego CI, aktualny komplet źródeł i dry-run, potwierdzenie bramek i kontrola kolejki płatnych zadań, chroniony dispatch. Bez dodatkowych wywołań sport API, zmian produkcyjnych workflow, kluczy i zapisów R2.


- 30.11 — prywatny PR #2 head 99bd92a5e20a70c2f73df4b64eee80552dd87640: CI 46482582212, job 142073555792 SUCCESS. Potwierdzono sukces wszystkich trzech kroków: zgodność szablonu z przypiętym wydaniem, test dokładnej orkiestracji bez GitHub/R2, selekcja i warunkowy zapis na danych lokalnych. PR #2 nadal draft, mergeable według API. PR #100 head 58218ef ma wcześniej potwierdzone 6/6 CI, bieżące pole mergeable=false; porównania gałęzi wskazują 18 commitów po stronie main i 11 po stronie kandydata, bez nakładających się ścieżek, przyczyna statusu mergeable nieustalona. Nie scalono żadnego PR ani nie zmieniono bramek. Wciąż wymagane sprawdzenie bieżących runów źródłowych i prywatny dry-run na aktualnych artefaktach, weryfikacja ustawień kolekcji/dispatch oraz kolejki przed przełączeniem. Testy prywatne offline nie potwierdzają rzeczywistego zapisu R2. Bez nowych zapytań do dostawców i zmian produkcyjnych.


- 30.11 — etap wdrożeniowy: po pozytywnym CI prywatnego PR #2 dodano w prywatnym repo na main osobny workflow preflight-split-publication.yml, commit 94578053ac35af19e25e191c09921de095818ff1. Wyłącznie workflow_dispatch, warunek private/main, limit 15 min, pin 58218ef, istniejący token tylko do odczytu artefaktów w kroku przygotowania, ponowna lokalna walidacja aktualności, usunięcie ZIP; brak sekretów R2, brak dostawców, brak schedule i upload. Nie uruchomiono preflight — konektor nie udostępnia workflow_dispatch i nie potwierdzono bieżącego kompletu źródeł. PR #100 nadal draft/mergeable=false, prywatny #2 draft/mergeable=true, #101 merged. Kolejne: na bieżących zakończonych źródłach uruchomić preflight w prywatnym Actions, potwierdzić jego końcowy PREFLIGHT_OK, aktualne bramki i kolejkę płatnych zadań, dopiero potem scalanie i aktywacja według instrukcji. Bez zmian istniejących produkcyjnych workflow, matematyki, budżetu, kluczy, R2; żadnych dodatkowych wywołań sport API. P0 otwarte.

## 01.12.2026 — P0: przyczyna nieudanego preflightu i poprawka kandydata

Pełne archiwum logów [preflightu 46530891547, próba 1](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/46530891547/attempts/1) pobrano z GitHub Actions i sprawdzono jego CRC. Job `142244193256` potwierdził git SHA `58218ef01292489347cf4b07cbcfdd86e8066be1`. Przygotowanie zakończyło się `no_current_warsaw_day_odds`, a ponowna kontrola pakietu została pominięta. Godziny w poniższej tabeli są w `Europe/Warsaw`.

| Czas | Zdarzenie i stan danych |
|---|---|
| 30.11 08:17 → 21:11:12 | Planowany cron ABC i zarejestrowany start [46503352673](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46503352673), próba 1. Odchylenie 12 h 54 min 12 s. Czasy `created_at` i `run_started_at` są równe. API nie ujawnia przyczyny opóźnienia przed utworzeniem runu. |
| 30.11 21:15:39 | Zamrożenie 445 spotkań w kolejce ABC. Jedyny wpis na 30.11 to Mushuc Runa–Técnico Universitario o 21:30. Prognozy 33 spotkań z 01.12 mają cutoff z 30.11. Artefakt źródłowy PitchAPI `15418924527`, prognozy `15420941303`, komplet ABC `15420986801`. Kolejka, prognozy bazowe, rynki i SHADOW są bajtowo zgodne z zamrożeniem Git `a023472323dfaca0d50af4542a8a7a593f83c69f`. |
| 30.11 21:27:34 → 21:28:14 | ABC zakończył łączony audyt i uruchomił [OddsPapi 46506342404](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46506342404), próba 1, job `142157494523`. Podczas selekcji do kickoff pozostało 1 min 46 s, poniżej wymaganego wyprzedzenia ponad 5 min. Krok kolekcji został pominięty, płatne próby OddsPapi wyniosły 0, lista artefaktów jest pusta. Pominięto [reguły rynku 46506475018](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46506475018) i [dwa PDF 46506475036](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46506475036). |
| 30.11 23:49:40 | Prywatny preflight użył ostatniego udanego OddsPapi [46284432004](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46284432004), artefakt `15319396678`, kolejka ABC `46282697358`, próba 1, artefakt `15319004228`. Data kolejki 29.11 jest wcześniejsza od dnia preflightu. Odtworzenie na tych samych bajtach potwierdziło odmowę przed pobraniem ABC lub złożeniem nowego ZIP. |
| 01.12 00:42:36 | Najnowszy do chwili kontroli [prywatny publikator 46538999701](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/46538999701), próba 1, job `142272445324`, zakończył oczekiwaniem na komplet źródeł. Walidacja pakietu i zapis R2 zostały pominięte. |

- **Źródła i zależności.** Dzień 30.11 miał świeże ABC oraz udany rolling audit [46337714225](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46337714225), artefakt `15341953976`, cutoffy 02:58:41 i 03:35:40 czasu Warszawy. Nie powstały bieżące kursy. Osobny smoke `46506803389` anulowano po około 45 min podczas rozliczeń. Źródłowy ABC zakończył się sukcesem, więc przerwanie smoke pozostaje bez wpływu na jego pochodzenie. Dostęp użyty w preflighcie pozwolił pobrać i odczytać istniejący artefakt kursowy. Odczyt ZIP przez integrację GitHub potwierdził zgodność rozmiarów, CRC i SHA-256 dziesięciu wskazanych artefaktów ABC, PitchAPI, OddsPapi i audytu z metadanymi GitHub.
- **Poprawka w [PR #100](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/100).** Włączono aktualny `main` do gałęzi roboczej (`e97d9878b5815b47c8dbd66a42d8b1b3d6d876d8`), zachowując produkcyjny limit 60 min niezależnego audytu. Commit [`035a293`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/035a2934dbeccf967bcf7acf238def93f8111d80) przenosi przygotowanie PDF i SHADOW za kolekcję, wybiera dokładny run i próbę oraz sprawdza istniejące okno kursowe przed rezerwacją i bezpośrednio przed kolektorem. Brak uprawnionego meczu ma odrębną przyczynę od niekompletnego archiwum. Cron i umowny limit pozostają na dotychczasowych wartościach. Zależność od godziny faktycznego startu ABC pozostaje ograniczeniem GitHub Actions. Wcześniejszy bieg samego kolektora po zamrożeniu 30.11 nie potwierdzałby dostępności ofert tego meczu. Kod kraju `ECU` jest poza mapą dopasowania w przypiętym adapterze.
- **Testy.** Lokalnie 82/82 regresji selektora, okna meczu, kontroli prób, audytów, integralności, PDF i warunkowego R2 oraz 4/4 testy skryptu prywatnego wydawcy. `actionlint` zaliczył zmienione workflow. Na prawdziwej kolejce 30.11 wyprzedzenie przechodziło o 21:24:59, wygasło o 21:25:00 i było zamknięte przy rzeczywistej selekcji o 21:28:14. O 00:00 następnego dnia ten sam cutoff został odrzucony. Testy obejmują równoległą rezerwację, niezgodne próby, brak audytu, niepełny ZIP, awarię i konflikt zapisu oraz zachowanie poprzedniego obiektu. Lokalna rekonstrukcja nie uruchamiała dostawców ani R2.
- **CI.** Na pierwotnym `58218ef` 6/6 sukcesów. Prywatny [PR #2](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/2) zachowuje zgodny bajtowo czytnik z `58218ef` oraz udany [CI 46482582212](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/46482582212) na `99bd92a`. Próba [46592107718](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46592107718) na `035a293` zatrzymała się przed testami z `Unable to locate package poppler-utils`. Commit [`3ca6e2b`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/3ca6e2b990d8f2d13a293b0c126db480c9a01c54) odświeża indeks pakietów przed instalacją w tym istniejącym CI. Status wszystkich kontroli jest dostępny na [PR #100](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/100/checks). [PR #101](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/101) jest już scalony do gałęzi silnika (`aff5610`), bez potrzeby powtarzania jego wdrożenia.
- **Ostatni potwierdzony zapis.** [45899433229, próba 4](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/45899433229/attempts/4), 28.11 o 14:28:06, job `140993489724`, wynik `published`. Odtworzone wejścia tej publikacji przeszły kontrolę dziewięciu sekcji manifestu. Daty w lokalnej rekonstrukcji to prognozy 28.11 13:20:18, snapshot kursów 28.11 13:40:44 oraz audyt 28.11 04:05:06. Data prognoz i audytu jest zgodna z wcześniejszym odczytem aplikacji przez właściciela. Bezpośredni odczyt aktualnego R2 i sesja właściciela aplikacji są poza dostępnymi połączeniami. Po tej publikacji oba widoczne przebiegi harmonogramu wydawcy pominęły zapis.
- **Bramki.** W kontroli 01.12 przed 08:00 brak nowego cyklu ABC/OddsPapi i brak aktywnych lub oczekujących zadań produkcyjnych. Tę kontrolę trzeba powtórzyć w dniu przełączenia. API zwróciło pustą listę środowisk publicznego repo, `404` dla `mm-publication-dispatch` i `403` dla repozytoryjnych zmiennych i odczytu rozliczeń konta. Ostatnie udokumentowane ustawienie budżetu Actions z 30.11 wynosiło 5 USD przy wykorzystaniu 0,05 USD. Bieżące ustawienie limitu i stan zmiennych pozostają niepotwierdzone. Oba PR-y wdrożeniowe pozostają draftami. Preflight na bieżącym komplecie i aktywacja podlegają kolejności z `MULTIMODEL_SPLIT_DESIGN.md`. W tej iteracji liczba dodatkowych wywołań API dostawców i zapisów R2 wyniosła 0.
- **Otwarte po P0.** Najnowszy odczytany audyt utrzymuje 79 różnych rozliczonych spotkań w unii A/B/C i SHADOW, w tym 62 w SHADOW, oraz 21 brakujących do progu przeglądu 100. MM-06 pozostaje otwarte w zakresie graficznych porównań i szczegółowego powiązania rozliczeń ABC. MM-07 pozostaje otwarte w zakresie chronologicznego holdoutu i walidacji eksperymentów. `calibration_authorized=false`, ocena jakości w pakiecie pozostaje `not_computed`, w konsekwencji TOP jest zablokowany.
- **Odbiór trzech dni.** Liczenie zaczyna się od pierwszego nowego zapisu zweryfikowanego odczytem R2 i importem w PWA. Dla każdej kolejnej daty Warszawy w rejestrze należy zapisać istniejące runy, próby, artefakty i rezerwacje ABC/OddsPapi, zgodność audytów, wynik warunkowego zapisu oraz odczytany manifest i trzy daty w aplikacji. Brak pełnego cyklu przerywa serię. Odbiór korzysta z istniejących uruchomień i odczytów, bez dodatkowych cykli dostawców. Aktualny licznik nowej serii 0/3.

**Potwierdzenie CI na `16266100877174f7c65ea8ae9c453b96f87c30fd`.** Wszystkie sześć zadań zakończyło się `success`. Testy selektora `46592629348`, eksportu `46592629357`, PWA `46592629486` (artefakty `15460400739`, `15460161234`), bieżącego cyklu i PDF `46592629443` (`15459648204`), SHADOW strzały `46592629370` (`15459483667`), integracja SHADOW na archiwum `46592629307` (`15459489046`). Prywatny czytnik zachował ten sam pin i kontrakt danych. [Sprawdzenia przetestowanego commitu](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/16266100877174f7c65ea8ae9c453b96f87c30fd/checks)


- 01.12 — niezawodność ABC: ponowny odczyt main i historii Actions ujawnił brak dzisiejszego runu ABC/OddsPapi (widoczny jedynie PitchAPI companion 46600598082), ostatni ABC 46503352673 z 30.11 o 21:11 Warsaw, publikator 46613196284 o 10:06 01.12 zachował starą migawkę; preflight 46530891547 failure no_current_warsaw_day_odds. Właściciel utworzył środowisko mm-publication-dispatch ograniczone do main, sekret o wymaganej nazwie z tokenem Actions write tylko dla prywatnego repo (ważny do 01.03.2027, wartość nieodczytywana), wyłączył bypass; publiczne MM_COLLECTION_ENABLED, MM_SPLIT_ENABLED, MM_EVENT_PUBLICATION_ENABLED=false na zrzucie, prywatne MM_PUBLICATION_ENABLED=true na zrzucie oraz MM_EVENT_PRIMARY=false według potwierdzenia właściciela. Niezweryfikowane bezpośrednio wartości administracyjne pozostają do potwierdzenia przy aktywacji. PR #100 04c1fee miał 6/6 CI, prywatny #2 99bd92a CI success. Przygotowano w istniejącej gałęzi PR #100 nieaktywny niezależny zegar ABC w ops/abc-watchdog: jeden dopuszczalny slot 08:43 Warsaw (DST), obserwacja bez tokenu, fail-closed na brak ochrony main, istniejący run, rezerwację lub błąd, opcjonalny dispatch z oczekiwanym dniem. ABC kontroluje datę przed setup, rezerwacją i kolekcją; zachowuje atomową dzienną granicę. 24/24 przypadków JS z atrapą GitHub zaliczone w izolowanym wykonaniu, rozszerzono istniejące offline CI; brak jeszcze CI nowego head i odbioru Cloudflare. Instrukcja ops/abc-watchdog/README.md. Domyślnie off, bez deployu i bez nowych sekretów; po wdrożeniu P0 konieczny rzeczywisty observe w istniejącym limicie oraz osobny ograniczony token publicznego repo do aktywacji. Brak gwarancji czasu startu runnera. Bez zmian main, produkcyjnych workflow, dostawców, budżetu, R2 i matematyki; 0 płatnych wywołań sport API. P0, MM-06, MM-07 i ocena jakości pozostają otwarte. Rejestr kandydata obejmuje wcześniejsze wpisy Codexa.

- 01.12 — po potwierdzeniu właściciela, że limity Actions odnowione i zgodzie na etapową naprawę uruchamiania: GitHub pokazuje publiczne aktywne repo, brak ABC/OddsPapi w dniu, brak queued/in_progress przy odczycie, audyt 46615787707 oraz PDF 46625651286 SUCCESS. PR #100 f2cd1a8 ma 6/6 SUCCESS, prywatny #2 99bd92a pozostaje draft z wcześniej zielonym CI. Wydzielono kandydacki etap 1 z aktualnego main 025db5d: identyczny moduł atomowych rezerwacji i zegar z PR #100, osobna bramka MM_COLLECTION_ENABLED dla istniejących ABC i OddsPapi, usunięcie push trigger ABC, odrzucenie starej daty dispatch, ponowna kontrola okna przed pobraniem kursów, bez zmian formatu artefaktów ani matematyki. Zegar Cloudflare domyślnie off. Instrukcja ops/abc-watchdog/README.md wymaga przed scaleniem kontroli bramek i wyłączenia starych workflow na okres migracji, po scaleniu uruchomienia tylko w kolejnej normalnej dobie; aktualny preflight pozostaje wymagany dla PR #100/publikacji. Dodano regresje offline do istniejącego CI; brak jeszcze CI tego etapu. Nie uruchomiono dostawców, nie zmieniono budżetu, main, R2 ani ustawień produkcji. Nie uznawać P0 za zamknięte.


- 01.12 — etap 1 wdrożony na main: PR #102 d6d5127125ce250d6d54c30b04e0fc735e817ae2, trzy wymagane CI SUCCESS (46715907561, 46715907787, 46715907528). Właściciel potwierdził wyłączenie obu dotychczasowych workflow ABC/OddsPapi; wcześniejszy stan MM_COLLECTION_ENABLED=false wg właściciela, brak bezpośredniego odczytu ustawień (API konektora odmawia). Sprawdzono brak queued/in_progress przed scaleniem, brak dopasowania zmienionych ścieżek do pozostałych push triggerów dostawców. Squash 125db8d57be117b39a3f4c3e28ceea7a8b3fa085, GitHub potwierdza merged. Odczyt main potwierdza identyczność obu workflow, modułu rezerwacji i kodu zegara z przetestowanym kandydatem; ABC_WATCHDOG_MODE=off. Po scaleniu widoczne tylko trzy wcześniejsze dzisiejsze runy, żadnej nowej kolekcji. NIE uruchamiać cyklu ani nie włączać workflow w dniu 01.12. Następna czynność w normalnej dobie Warszawy od 02.12: kontrola aktualnej kolejki, potwierdzenie MM_COLLECTION_ENABLED i bramek, przywrócenie obu workflow oraz normalnej kolekcji (MM_COLLECTION_ENABLED=true; MM_SPLIT_ENABLED i MM_EVENT_PUBLICATION_ENABLED nadal false). Brak uprawnień konektora do włączenia workflow/zmian zmiennych — właściciel wykonuje w UI. Cloudflare jeszcze nie wdrożony, następnie tylko observe, bez dispatch do czasu odbioru warunków etapu 1. PR #100 i private #2 nadal nie scalone; preflight na aktualnych źródłach nadal obowiązkowy dla publikacji, PR #100 wymaga synchronizacji z main i ponownego CI. Odbiór R2 0/3, MM-06/MM-07 i ocena jakości pozostają otwarte. Zero dodatkowych płatnych zapytań API, brak zmian budżetu/matematyki/R2.


- 02.12 11:43 Warsaw — właściciel potwierdził ponowne włączenie obu workflow i ręczne uruchomienie. ABC 46861172280 in_progress: rezerwacja dzienna, kolekcja, generacja, freeze i zapis archiwum SUCCESS; audyt ABC w toku. Ręczny OddsPapi 46861141877 FAILURE na selekcji kompletnej kolejki, przed rezerwacją i pobraniem kursów (oba kroki skipped). Nie ponawiać: oczekiwać na automatyczny downstream po sukcesie ABC. Preflight 46530891547 z 30.11 FAILURE no_current_warsaw_day_odds; najnowsza prywatna publikacja 46839781433 z 02.12 SUCCESS techniczny, walidacja pakietu i zapis R2 skipped, nie jest odbiorem. PR #100 f2cd1a8 nadal open/mergeable=false, 6/6 CI SUCCESS; private #2 99bd92a open/mergeable=true, CI 46482582212 SUCCESS. Nie potwierdzono pozostałych ustawień bramek. P0 i odbiór 0/3 pozostają otwarte. W tym kroku zero dodatkowych wywołań dostawców, brak zmian budżetu, matematyki, workflow i R2.


- 02.12 12:23 Warsaw — ABC 46861172280 SUCCESS, complete 15594658077, forecast 15593419471. Automatyczny OddsPapi 46864523060 SUCCESS, artefakt 15595860048; job 143402229816 potwierdza selekcję kompletnej kolejki, dzienną rezerwację, kolekcję i zapis dowodów SUCCESS. PDF 46864522937/46864727915 i reguły 46864727858 SUCCESS. Ostatni audyt kursowy 46615787707 SUCCESS, artefakt 15473768962 z 01.12; świeżość i zgodność całego pakietu wymagają preflight. PR #100 f2cd1a8 ponownie 6/6 CI SUCCESS, mergeable=null w odczycie; private #2 99bd92a open/mergeable=true, wcześniejszy CI 46482582212 SUCCESS. Poprzedni preflight 46530891547 nadal ostatni, FAILURE. Właściciel powinien uruchomić wyłącznie preflight-split-publication.yml na private main na istniejących źródłach; konektor nie udostępnia dispatch. Nie ponawiać ABC/OddsPapi, dzienne próby wykorzystane. Przełączenie najwcześniej kolejnej doby po potwierdzeniu bramek i synchronizacji PR. Nie potwierdzono nowego zapisu R2, odbiór 0/3. Zero dodatkowych zapytań dostawców, brak zmian budżetu/matematyki/produkcji.

## 02.12.2026 — potwierdzony zapis R2 i synchronizacja kandydatów

- **Źródła i zapis.** [Preflight 46879483164](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/46879483164), próba 1, job `143454410513`, zwrócił `PREFLIGHT_OK` o 13:17:14 czasu Warszawy. [Publikator 46919049642](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/46919049642), próba 1, job `143595052381`, zapisał migawkę o 16:48:56, status `published`. Oba runy użyły ABC `46861172280` (complete `15594658077`, forecast `15593419471`), OddsPapi `46864523060` (`15595860048`) i audytu `46615787707` (`15473768962`). Ręczny wcześniejszy OddsPapi `46861141877` zakończył się przed rezerwacją i zapytaniem. W Git istnieją po jednej rezerwacji `mm-paid-forecast-2026-12-02` i `mm-paid-odds-2026-12-02`. ABC został uruchomiony ręcznie przez właściciela, a OddsPapi i zapis R2 nastąpiły automatycznie.
- **Preflight kandydata na tych samych danych.** Pięć ZIP-ów pobrano i sprawdzono ich rozmiary, CRC i SHA-256 z metadanymi GitHub. Pliki źródłowe ABC odpowiadają archiwum Git, a wspólna kolejka ABC/OddsPapi ma 478 spotkań, z czego 21 w dniu Warszawy. Z poziomu rozwiązanego PR #100 selektor na rzeczywistych danych zweryfikował wszystkie dziewięć sekcji o 21:21 czasu Warszawy. Prognozy mają cutoff 02.12 11:30:16, kursy 02.12 11:47:15, a audyt 01.12 11:14:25. Najstarszy składnik audytu ma cutoff 01.12 10:25:20 i mieścił się w 48 godzinach. Zawartość gotowego pakietu sprawdzono lokalnie przy użyciu pobranych artefaktów. Bieżące daty w zalogowanej PWA wymagają potwierdzenia po imporcie z R2.
- **Audyt 02.12.** [46922262137](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/46922262137), job `143606810800`, przekroczył limit 60 minut. Sam replay A/B/C trwał 57 min 23 s, a SHADOW został przerwany. Artefakt `15632598629` zawiera częściowy replay i manifesty źródłowe. Selekcja oparła się na wcześniejszym, zakończonym sukcesem audycie `46615787707`. Po wygaśnięciu jego 48-godzinnego okna potrzebny będzie kolejny kompletny audyt.
- **Konflikt i zabezpieczenia PR #100.** Włączono `main` z etapem 1, PR #102, do gałęzi roboczej. Zachowano ochronę `MM_COLLECTION_ENABLED`, brak wyzwolenia ABC przez push, wejście `expected_warsaw_day`, dzienne rezerwacje i ponowną kontrolę dnia przed oboma dostawcami. Rozwiązanie zachowuje ścieżkę rozdzieloną, bajtowe powiązanie kolejki z dokładną próbą ABC oraz silniejszy wybór artefaktów. Zegar pozostaje w przygotowanym trybie `off`. Lokalnie 87 testów Pythona PASS, test zegara Node PASS i `actionlint` PASS dla zmienionych workflow.
- **Środowisko dispatch.** GitHub REST potwierdził istnienie `mm-publication-dispatch` i dokładnie jedną regułę, gałąź `main`. Właściciel potwierdził obecność sekretu. Integracja otrzymała `403` przy odczycie jego metadanych i wartości bramek Actions. W istniejącym koordynatorze przygotowano ręczny test tokenu, dostępny z `main` przy wyłączonej publikacji zdarzeniowej. Wysyła prywatne `publish=false`, bez rezerwacji publikacji. Test lokalny sprawdził dokładne argumenty i brak wywołania przy pustym tokenie. Próba z rzeczywistym tokenem jest możliwa po wprowadzeniu kontrolera na `main` zgodnie z kolejnością wdrożenia.
- **Bramki, odbiór i backlog.** W odczycie około 21:16 brak aktywnej lub oczekującej kolekcji. Próby na 02.12 są wykorzystane, a aktualne limity finansowe i stany zmiennych nie są dostępne przez API integracji. Przełączenie oczekuje na kolejną dobę Warszawy i potwierdzenie bramek. Zapis 02.12 stanowi dowód działania wydawcy w trybie łączonym. Dzień nie spełnia odbioru samodzielnego cyklu, bo ABC uruchomiono ręcznie i brakuje potwierdzenia PWA. Licznik automatycznego odbioru 0/3. Na kolejne dni stosuje się decyzję z sekcji z 01.12, z osobnym odnotowaniem typu startu ABC i powiązania z opublikowaną migawką. Audyt zawiera teraz 135 różnych rozliczonych spotkań w unii A/B/C i SHADOW, w tym 118 w SHADOW. Próg przeglądu 100 osiągnięty, holdout niepotwierdzony, `calibration_authorized=false`. MM-06 nadal wymaga porównania jakości i powiązania szczegółowych rozliczeń ABC. MM-07 i TOP oczekują odpowiednio na niezależny holdout oraz zweryfikowaną ocenę jakości.

- **PR i CI.** [PR #100](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/100) na `a3fabc20d0d690aedbb64f815691c3424e364391` zawiera `main` `a5905e2c921437c6d5c0cada51458aa0131113d3`. GitHub potwierdził brak konfliktu i 6/6 sukcesów. Selektor i bramki `46962880771`, cykl `46962880626` (artefakt `15647989413`), PWA `46962880602` (`15650141396`, `15647684623`), eksport `46962880628`, strzały SHADOW `46962880588` (`15648492823`), SHADOW na rzeczywistym archiwum `46962880578` (`15649632015`). [Sprawdzenia publiczne](https://github.com/karolbarankiewicz1984-ui/kb-score-model/commit/a3fabc20d0d690aedbb64f815691c3424e364391/checks)
- **Synchronizacja prywatna.** [PR #2](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/2) na `dee955ff98cca6898dd72b578d38225c41e904f2` zawiera prywatny `main` `94578053ac35af19e25e191c09921de095818ff1`. Publikator, preflight i CI używają tego samego publicznego pinu `a3fabc2`. W CI `46963382198`, job `143757397560`, przeszła kontrola pinu i zgodności szablonu, orkiestracja offline oraz selekcja i testy warunkowego zapisu. Cztery testy prywatnego wydawcy i `actionlint` przeszły także lokalnie. Dotychczasowy produkcyjny preflight użył starego pinu, zgodnie ze stanem `main` podczas uruchomienia. Zaktualizowany kandydat przeszedł lokalny preflight na tych samych źródłach. Oba PR-y pozostają draftami. W tej iteracji wykonano zero dodatkowych wywołań dostawców, dispatchów publikacji, zapisów R2 i zmian budżetu. [Sprawdzenia prywatne](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/46963382198)
- **Ocena jakości.** W kompletnym artefakcie ABC `15594658077` wszystkie 4867 kandydatur mają `v2_score=null`. Dane audytu obejmują 2485 rozliczonych pozycji A/B/C oraz 555 SHADOW. Pozycje rozkładają się odpowiednio na 135 i 118 spotkań, z czego 118 jest wspólne. Modele i ich parametry kalibracji mają nadal dotychczasowe wartości.

## 03.12.2026 — instalacja kontrolerów i próba dispatch

- **Kontrola przed scaleniem.** Właściciel potwierdził wyłączenie wymaganych bramek, budżet GitHub Actions 5 USD przy wykorzystaniu 0 USD i obecność wymaganego sekretu w istniejącym środowisku `mm-publication-dispatch`. GitHub REST potwierdził jedną regułę wdrożeniową, gałąź `main`. O 07:49 czasu Warszawy w obu repozytoriach kolejki były puste. Dla 03.12 nie było rezerwacji ABC ani OddsPapi. Publiczne CI na `0c529a759f89d8a3cb9b50ce9717baf5446b021c` miało 6/6 sukcesów (`46963697574`, `46963697631`, `46963697567`, `46963697602`, `46963697645`, `46963697612`), a prywatne CI na `dee955f` miało sukces w `46963382198`.
- **Aktualność źródeł.** Ostatnie udane ABC `46861172280` i OddsPapi `46864523060` są z 02.12. W artefakcie kursowym `15595860048`, zweryfikowanym ponownie przez CRC i SHA-256, cutoff kolejki to 02.12 11:30:16. Próba na danych dostępnych 03.12 zakończyła się `no_current_warsaw_day_odds` przed utworzeniem pakietu. Najnowszy kompletny audyt `46615787707` osiąga granicę 48 godzin 03.12 o 10:25:20 czasu Warszawy. Audyt `46922262137` pozostaje częściowy po anulowaniu.
- **Instalacja przy wyłączonych bramkach.** Po sprawdzeniu pozytywnego preflightu z 02.12 (`46879483164`) potwierdzono identyczność kodu jego czytnika z pinem `a3fabc2`. Najpierw scalono [prywatny PR #2](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/2) jako `975158589d4b267a0a798c78eeb203e872403808`, następnie [publiczny PR #100](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/100) jako `b7da22dbc29acc7bca39749c47500f31ce2c3bcc`. Drzewa obu commitów na `main` odpowiadają wcześniej wyliczonym drzewom scalenia. Publiczna podstawa `9a2d309` zawierała dwie dodatkowe zmiany danych PitchAPI, bez zmian sprawdzonych workflow lub czytnika. Instalacja wykorzystała zaliczony preflight na źródłach aktualnych w chwili tego testu. Aktywacja zdarzeń nadal wymaga bieżącego kompletu.
- **Próba `publish=false`.** Ręczny [MultiModel publication readiness `47053309841`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/47053309841), próba 1, job `144070391260`, potwierdził rzeczywiste użycie istniejącego środowiska i poświadczenia komunikatem `DISPATCH_VERIFICATION_ACCEPTED` o 07:52:00. Job `notify` został pominięty. Powiązany [prywatny `47053325799`](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/actions/runs/47053325799), próba 1, job `144070452027`, wystartował na `main`. Selektor odrzucił pakiet z 02.12 przez `no_current_warsaw_day_odds`. Walidacja ZIP i `Conditional write to private R2` miały stan `skipped`, a sprzątanie zakończyło się sukcesem. Nie powstał artefakt z testu. Dispatch jest potwierdzony, dzisiejszy preflight nie ma kompletu źródeł.
- **Stan po instalacji.** Istniejący generator [PDF `47053223534`](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/47053223534), wyzwolony scaleniem, także odrzucił kolejkę z 02.12 i pominął publikację raportów. Do odczytu o 07:54 nie powstała rezerwacja płatnej kolekcji ani automatycznego dispatchu publikacji na 03.12. Wykonano zero dodatkowych wywołań dostawców i zero zapisów do R2. Budżet, bramki i poświadczenia pozostały na ustawieniach potwierdzonych przed instalacją. Ostatni potwierdzony zapis R2 to `46919049642` z 02.12, odbiór kolejnych samodzielnych dni pozostaje 0/3. Dalsza aktywacja wymaga źródeł z normalnego cyklu, kompletnego audytu w limicie świeżości i udanego preflightu na nowym pinie.

## 03.12.2026 — P0 Cloudflare ABC Watchdog

- **Kod i testy offline.** Sprawdzono instrukcję i kod na `main` `64d1eda16dc85452390ee67037d34b4138e33cac`. Przeszły 24 scenariusze Watchdoga i 51 testów Pythona z zestawu CI, w tym równoległa atomowa rezerwacja dla prognoz i kursów, odmowa przy ponowieniu lub niepewnej rezerwacji i blokada starej daty przed wywołaniem dostawcy. Osiem dodatkowych sprawdzeń na granicach zmian czasu 28–29.03 i 24–25.10 potwierdziło kontrolę o 08:43 czasu Warszawy i zero żądań w drugim slocie.
- **Odczyt GitHub.** Około 11:04 czasu Warszawy oba workflow były aktywne, brak dzisiejszych lub niezakończonych runów ABC/OddsPapi w odczytanej historii oraz tagów rezerwacji na 03.12. Odczyt `MM_COLLECTION_ENABLED` zwrócił `403`. Lokalne odtworzenie kontroli 08:43 na bieżących odpowiedziach publicznego GitHub REST dało `would_dispatch` po trzech GET (`200`, `200`, `404`) i zero POST.
- **Walidacja paczki.** Wrangler 4.170.0 `deploy --dry-run` zakończył się sukcesem, 4,68 KiB (gzip 1,90 KiB). Weryfikowana konfiguracja `multimodel-abc-watchdog` użyła oryginalnego `worker.mjs`, trybu `observe`, Workers Logs i dwóch Cron Triggerów `43 6 * * *` oraz `43 7 * * *`. `workers_dev` i `preview_urls` mają wartość `false`. Przełącznik `observe` ustawiono w konfiguracji tymczasowej na potrzeby walidacji.
- **Cloudflare i stan wdrożenia.** Workers Free ma limit pięciu Cron Triggerów na konto i 10 ms CPU na wywołanie cron. Watchdog wymaga dwóch wolnych slotów. Cloudflare API zwróciło `403` przy odczycie konta bez uwierzytelnienia. Wygasło pięciominutowe żądanie autoryzacji Wrangler. Plan i zużycie Cron Triggerów na koncie MultiModel czekają na potwierdzenie. Liczba wdrożeń Watchdoga i zweryfikowanych logów produkcyjnych `observe` wynosi 0. [Limity Cloudflare Workers](https://developers.cloudflare.com/workers/platform/limits/)
- **Odbiór.** Po autoryzacji właściciela należy potwierdzić pojemność konta, wdrożyć wyłącznie `multimodel-abc-watchdog` w `observe` i odczytać logi normalnego wywołania o 08:43 Europe/Warsaw wraz z czasem CPU. Tryb `dispatch` oczekuje na odbiór `observe` i potwierdzenie bramek z instrukcji. Liczba dodatkowych płatnych wywołań dostawców, dispatchów, zmian istniejącej aplikacji Cloudflare, konfiguracji R2, zapisów do R2 i zmian budżetu wyniosła 0. [Instrukcja Watchdoga](../ops/abc-watchdog/README.md)

## 05.12.2026 — odbiór #103/#104, naprawa czasu audytu i przygotowanie dostarczania MM-06

- Odczytano rejestr main oraz #103. Main `5c0a823d0faee3ce9de0d985beb04acab69abbce`
  różni się od podstawy #103 `c34a0f0` wyłącznie sześcioma plikami danych PitchAPI;
  brak nowych zmian kodu/workflow/rejestru. PR #103 `9bc8cb469b722ee43378e5551e347a8cf5338652`
  ma mergeable=true/clean oraz 3/3 SUCCESS: `47370939432`, `47370939488`, `47370939456`.
  PR #104 `92c007ca965fcbde5a0242892c4917c18c7c19ed` ma mergeable=true/clean i CI
  `47369879421` SUCCESS. Ponowny przegląd normalizacji nie zmienia wcześniejszego
  odbioru 601 zestawów. Ceny/frozen pozostają nienaruszone; nie aktywowano #104.
- Pobrano pełny log anulowanego runu `47467377980`, job `145507420821`, oraz
  artefakt `15911609442` (6892 B, CRC/SHA sprawdzone). Run rozpoczął się 05.12
  o 02:24:52 UTC; replay ABC 02:28:22–03:25:07 UTC został przerwany na granicy
  60-minutowego limitu joba. SHADOW/kalibracja nie wykonały się. Artefakt zawiera
  tylko manifest źródeł, manifest bridge i coverage; brak wyników wejściowych i
  pełnego replayu. Nie da się odtworzyć dokładnych etykiet tego runu z tego ZIP-a.
- Przyczyna w kodzie: przypięty adapter `db83245` przekazuje zwykłe listy do ABC,
  a jego `settlement.py` nie zawiera indeksu PR #99. Checkout SHADOW `aff5610`
  w podkatalogu nie zmienia rootowej ścieżki importu. Osobny [PR #105](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/105),
  `72d9f32397e2fb5dd90929f57c106ad09fedb0df`, kopiuje dokładny zatwierdzony cache
  `aff5610` i współdzieli go między archiwami. Nie zawiera matematyki #104.
  Lokalnie 29 testów adaptera i 12 cache/index PASS; CI `47497477802` SUCCESS.
  Pełny pomiar referencyjny na identycznych 25 archiwach i wynikach z 04.12 trwa;
  kandydat ABC 35,774 s + SHADOW 27,073 s. Do zakończenia porównania pełnych
  raportów i śladu lookupów nie uznawać pinu audytu za odebrany.
- Poprawiono kolejność #103: receipt przed instalacją zależności i replayem.
  Dodano zapis rzeczywistego czasu odbioru cech jakości, odrzucanie niepoprawnego p
  i panel postępu oparty również na dacie utworzenia artefaktu GitHub. Nie
  odtworzono żadnego historycznego dowodu przedmeczowego. Zarejestrowany początek
  holdoutu pozostaje 05.12 00:00 Europe/Warsaw; niezależnie zwalidowane mecze 0.
- Przygotowano opcjonalną automatyczną generację MM-06 w istniejącym prywatnym
  publikatorze i dostarczenie przez `AUDIT.mm06` w obecnym dziewięciosekcyjnym ZIP.
  Brak nowego workflow, endpointu, klucza R2 lub sekretu. Raport wykorzystuje
  wyłącznie zamknięty baseline `bc77240`, więc nie ujawnia wyników przyszłego
  holdoutu w tabelach. Cena, frozen, osiem pozostałych payloadów, bramki świeżości,
  blokada tego samego cutoff oraz ETag nie zmieniają się. Błąd wzbogacania zachowuje
  pakiet podstawowy, a klient zachowuje wcześniejszy lokalny raport.
- Rzeczywisty test lokalny: bazowy ZIP 1 991 436 B; rozszerzony 3 520 992 B.
  Importer przyjął obie wersje, 6130 bieżących pozycji identycznych, 20 801 wierszy
  MM-06. Niezależna kontrola: 14 159 rozliczeń, 795 meczów, 782 tabele i cztery
  główne CI PASS. Cała automatyczna ścieżka przy zastąpieniu wyłącznie transportu
  GitHub już zweryfikowanymi plikami lokalnymi: 194,349 s, 3 527 789 B, identyczne
  liczby rozliczeń; to NIE jest prywatny run produkcyjny ani zapis R2.
- Dotychczasowe testy tej iteracji: 51 testów cyklu, 16 panelu i finalnie 51 jakości
  (w tym rzeczywiste dane oraz 11 testów nowego dostarczania/proweniencji)
  PASS. PWA: sześć plików testowych PASS, rzeczywisty raport w testach i React SSR
  z dwoma wykresami PASS, TypeScript/Vite PASS. `actionlint` zmienionych workflow PASS.
  Nowe testy wykazały dodatkowo błąd weryfikatora dla pustej próby — naprawiony bez
  zmiany metryk; pusta/mała próba nie dostaje przedziału, Python -O jest odrzucany.
- REST ponownie potwierdził istniejące `mm-publication-dispatch` i dokładnie jedną
  regułę gałęzi `main`. Odczyt metadanych sekretów oraz MM_* variables nadal 403;
  nie tworzono środowiska ani tokenów. Prywatne main `9751585` nadal używa pinu
  `a3fabc2`. Ostatnie udane źródła widoczne w odczytanej historii są z 04.12
  (`47283976595`, `47285926633`, split `47285926674`). Drugie ABC `47370173316`
  z 04.12 zatrzymało się na rezerwacji dziennej przed dostawcą; nie ponawiano go.
  Brak dowodu aktualnego kompletu z 05.12 — test historyczny nie uprawnia do
  publikacji jako danych dzisiejszych.
- Procedura osobnej aktualizacji pinu matematycznego i ograniczenia retencji
  receipt opisane w `MULTIMODEL_QUALITY_AUDIT.md`. Produkcyjny pin kolektora to
  `f9aa943`, pin audytu `db83245`; są rozróżnione. Instalacja PWA, prywatny dry-run,
  rzeczywisty zapis R2 i daty aplikacji pozostają etapami odbioru. Zero dodatkowych
  zapytań dostawców, zmian budżetu, TOP, wag, progów i wdrożeń Watchdoga.

### Domknięcie pomiaru i CI — 06.12.2026 (bez wdrożenia)

- Pełny referencyjny replay zakończył się: ABC 3418,117 s, SHADOW 441,470 s,
  razem **3859,587 s (64 min 20 s)**; kandydat **62,847 s**, przyspieszenie
  **61,41×**. Identyczne wszystkie 7388 lookupów (wyniki i wyjątki) oraz całe
  raporty ABC i SHADOW. SHA-256 ABC `fcc92d6068d712c54fef587505e41a0aec3136ca562bfd42868170877b1f63ef`,
  SHADOW `7d8a2142c15f89f6f705843ab7fa203c785a5d6e327cbc49f5a3c66c54c39c1c`,
  ślad `708f413be6d93f9bcc86c2d912fc7b65df7faae8c3a483f6b2d77d979e741bfc`.
  3381 rozliczonych kursów ABC / 173 spotkania. Dodatkowo zbudowano oba PDF-y
  i bramki kalibracji: tekst PDF i JSON bramki identyczne; kalibracja false.
  Koszt tych końcowych kroków 0,505 s / 0,225 s. Pomiar nie obejmuje transportu
  GitHub ani zbierania danych dostawców. Pełne metadane zapisano w
  `MULTIMODEL_AUDIT_BENCHMARK_2026-12-05.json`. Dokładny input anulowanego runu
  05.12 nadal niedostępny; użyto identycznych zachowanych danych 04.12 dla obu wersji.
- Publiczny kod `c98514ca79cabbce8506d4f686215bbe7542373c` ma 3/3 CI SUCCESS:
  `47498684898` (panel/jakość), `47498684895` (cykl), `47498684946` (PWA).
  Finalnie lokalnie 51 testów jakości wraz z rzeczywistymi danymi PASS.
  Sprawdzenie każdej etykiety źródłowej rozszerzonego ZIP-a także PASS.
- Utworzono [prywatny PR #3](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/3),
  commit `ae5c3b2f48d6d8ede590b1c01f787b710146b5a1`, pin publiczny `c98514c`.
  CI `47624936140` SUCCESS; sześć testów prywatnych i actionlint lokalnie PASS.
  Dedicated preflight wymaga MM-06 i pozostaje bez zapisu R2. W normalnej
  publikacji enrichment jest opcjonalny; wykonany test dokładnego skryptu shell
  potwierdza zachowanie bazowego ZIP przy błędzie. Nie scalono ani nie aktywowano PR.
- Main na końcowym odczycie `e7eae58bc5f6285aa9d818ac1bafe62bebf1f834`; od
  poprzedniego odczytu zmieniło się tylko 11 plików danych/raportów PitchAPI.
  `git merge-tree` #103 z bieżącym main bez konfliktu (drzewo `ed90df70d9e2c797424ce92760f469b1d203ebcc`
  przed dopisaniem niniejszego wyniku dokumentacyjnego). Brak nowego kodu produkcyjnego.
- Normalny cykl 05.12 zakończył się późno: ABC `47541477177` SUCCESS, start
  16:20:49 UTC; OddsPapi `47542918067` i split audyt `47542918032` SUCCESS.
  Nie uruchomiono go w ramach tych prac. Kolektor #103 nie był wtedy na main,
  więc nie ma prawa dopisywać wstecz przedmeczowych receiptów tego cyklu.
  Nocny audyt `47594228116` z 06.12 ponownie cancelled, a readiness `47599413662`
  skipped. Brak potwierdzonego aktualnego kompletu z 06.12 w odczytanej historii.
- Stan odbioru: #103 i #105 mają przetestowany kod; #104 nadal oddzielnie wymaga
  zatwierdzenia matematyki. Piny i szablon prywatnego wydania są przygotowane,
  ale aktualny strict preflight, bramki/budżet, wdrożenie istniejącej PWA i zapis
  R2 pozostają niepotwierdzone. Nie usuwano zabezpieczeń ani tagów rezerwacji.
  Odbiór trzech kolejnych dni i niezależny holdout nie są zaliczone. Dodatkowe
  płatne zapytania/ponowienia, zapisy R2, zmiany budżetu i wdrożenia Watchdoga: 0.

## 06.12.2026 — kontrolowane scalenie #105 (bez aktywacji pinu)

- Na polecenie właściciela rozpoczęto kontrolowane wdrożenie. PR #105, head `72d9f32397e2fb5dd90929f57c106ad09fedb0df`, base `db83245f2504c1d3b11159bb049d3199a0e9d820`, CI `47497477802` SUCCESS, brak konfliktów. Zweryfikowano zakres sześciu zmienionych ścieżek (indeks/cache, replay i testy offline) oraz wyzwalacze workflow na gałęzi docelowej. Pełny benchmark udokumentowany przez Codex: 25 istniejących archiwów, 7388 lookupów, identyczne hashe pełnych raportów ABC i SHADOW oraz transkryptu; 3859,587 s → 62,847 s (61,41×), bez korekty matematycznej #104. Nie odtwarzano benchmarku w tej iteracji.
- GitHub potwierdził rzeczywiste scalenie #105 metodą merge do `codex/oddspapi-odds-layer`: `0063c802dc78d44fef00e4ebdfab416c70705e34`. Trzy uruchomienia push dla tego dokładnego commitu: `47625189105`, `47625189338`, `47625189164` SUCCESS; wyłącznie testy offline/na zachowanym archiwum. Produkcyjny pin audytu nadal `db83245`, płatnego kolektora `f9aa943`. PR #103 przypina przetestowany head #105 `72d9f32`, nie ruchomą gałąź.
- PR #103 `c98514ca79cabbce8506d4f686215bbe7542373c` pozostaje open, CI 47498684946/47498684898/47498684895 SUCCESS. Prywatny PR #3 `ae5c3b2f48d6d8ede590b1c01f787b710146b5a1` open, CI 47624936140 SUCCESS, pin publiczny c98514c. PR #104 `92c007c` open, CI 47369879421 SUCCESS; osobne zatwierdzenie korekty matematycznej nadal wymagane. W main od podstawy #103 zmieniły się tylko dane/raporty PitchAPI przed tym wpisem. Scalenie #103 uruchomi istniejący audyt historyczny przez push zmienionego workflow, nie kolektor ABC/OddsPapi. Przed aktywacją wydania obowiązuje aktualny komplet źródeł, potwierdzenie bramek i budżetu oraz strict prywatny preflight zgodnie z dokumentacją. Nie aktywowano kolektora holdoutu.
- Produkcja: 05.12 automatyczny ABC 47541477177, OddsPapi 47542918067, split audit 47542918032 SUCCESS. Prywatny harmonogram 47556789402, job 145788778342, log potwierdził pakiet tych źródeł z audytem kursowym 47197027858 i faktyczne `published` 05.12 19:58:26 Warsaw. Bez potwierdzenia aktualizacji PWA ani trybu event-primary nie zaliczać do odbioru 3 kolejnych dni w trybie docelowym. 06.12 publikator 47592249788, job 145901064956: `no_current_warsaw_day_odds`, zapis skipped. Nocny audyt 47594228116 ponownie cancelled, na starym pinie; brak aktualnego kompletu z 06.12 w chwili kontroli. Rezerwacje ABC i OddsPapi na 06.12 nie były obecne w odczycie. Brak aktywnego płatnego przebiegu w sprawdzonej historii. Odczyt ustawień administracyjnych i dispatch pozostają niedostępne przez konektor, zgodnie z wcześniej udokumentowanym ograniczeniem.
- Dalszy krok: potwierdzić bieżące ustawienia MM_* i dostępność budżetu Actions; po sprawdzeniu kolejki oraz warunków wydania przejść do #103, następnie strict prywatnego preflight dla #3 i wdrożenia PWA. Nie scalać #104, nie zmieniać TOP, progów, wag, frozen, bramek i R2 na podstawie samego benchmarku. Zero dodatkowych płatnych zapytań do dostawców, brak zwiększenia budżetu i wdrożenia Watchdoga. Wpis wyłącznie dokumentacyjny; sprawdzono wyzwalacze na main, brak dopasowania ścieżki rejestru do push dostawców.

### Kontrola warunków wydania #103 i prywatnego #3 — 06.12.2026, 09:01–09:05 CET

- Potwierdzono `#105 → 0063c802dc78d44fef00e4ebdfab416c70705e34` na `codex/oddspapi-odds-layer` i sukces trzech uruchomień `47625189105`, `47625189338`, `47625189164`. Kod i testy tego scalenia są identyczne z pinem audytu `72d9f32` proponowanym w #103. Publiczny `main` to `4a8bbc9`, prywatny PR #3 to `ae5c3b2`, CI `47624936140` SUCCESS. #3 nadal wskazuje `c98514c`.
- Na gałęzi #103 włączono bieżący `main` i rozwiązano konflikt tylko w rejestrze, zachowując wpis o #105, pełny benchmark i pozostałe wpisy. Kod, testy i konfiguracja wydania są bajtowo identyczne z przetestowanym `c98514c`. Dane i raporty pozostały zgodne z `main`. Lokalnie ponownie zaliczono 51 testów jakości na zachowanych rzeczywistych danych, 51 testów cyklu, sześć zestawów PWA, build, render obu wykresów na rzeczywistym raporcie i actionlint. Aktualizacja gałęzi #103 nie scala wydania.
- W obu repozytoriach brak przebiegów queued, waiting i requested. Brak płatnych zadań in_progress. Widoczny był tylko offline CI `47625194567` na gałęzi adaptera. Brak tagów rezerwacji ABC i OddsPapi dla 06.12 w odczycie `git ls-remote`. Ochrona środowiska `mm-publication-dispatch` nadal zawiera dokładnie jedną regułę, `main`.
- Najnowszy zakończony komplet to ABC `47541477177`, OddsPapi `47542918067` i split audit `47542918032`, wszystkie próba 1 z 05.12. Pobrany artefakt kursowy `15941862886` ma poprawne CRC i SHA-256 zgodny z metadanymi GitHub. `SOURCE_CYCLE.json` wskazuje dokładny run i próbę ABC. Cutoff kolejki to 05.12 17:25:06 CET. Produkcyjny selektor użyty lokalnie odrzucił ten ZIP dla 06.12 z `no_current_warsaw_day_odds`. CLI nie pobrało ZIP-a przez przekierowanie, pobranie zadziałało przez konektor GitHub. Prywatny run `47592249788` zwrócił ten sam powód i pominął zapis R2. Najnowszy udany rolling audit `47197027858` pochodzi z 03.12 i przekracza 48 godzin. Dwa kolejne runy `47467377980` i `47594228116` anulowano.
- REST zwrócił `403 Resource not accessible by integration` przy odczycie zmiennych Actions w obu repozytoriach i rozliczeniach konta. Próba odczytu budżetu zakończyła się HTTP 404. Panel GitHub dostępny z tego środowiska pokazał 404 z opcją zalogowania. Wartości bramek i bieżące zużycie budżetu pozostają niepotwierdzone. Sukces split joba z 05.12 potwierdza historyczny przebieg, nie aktualne ustawienia.
- Brak świeżych źródeł i bezpośrednio potwierdzonych bramek/budżetu zatrzymał scalenie #103 i prywatnego #3. Strict preflight, uruchomienie kolektora holdoutu, aktualizacja PWA i zapis R2 oczekują na warunki odbioru. Ostatni potwierdzony zapis to `47556789402` z 05.12. Zero dodatkowych płatnych zapytań lub dispatchów, zmian budżetu, Watchdoga i zmian matematyki, wag, progów lub TOP.

- Po aktualizacji gałęzi GitHub potwierdził #103 bez konfliktów (`mergeable=true`, `clean`) na commicie `23aaa521c25d84063e87e5beb00f08ee268fb904`. Wszystkie trzy zadania tego commitu zakończyły się SUCCESS: `47626068474` (cykl), `47626068511` (jakość i panel), `47626068523` (PWA). Prywatny PR #3 pozostaje bez konfliktów i z zielonym `47624936140`. Sprawdzono zgodność szablonu publicznego z rzeczywistym plikiem prywatnego wydawcy oraz ponownie wykonano sześć testów prywatnych. Dodatkowy odczyt historii `main` nadal nie wykazał źródeł ABC lub OddsPapi z 06.12. Ten wpis zmienia wyłącznie dokumentację.

## 06.12.2026 — potwierdzenie bramek i niezależna aktywacja pinu audytu

- Właściciel przekazał aktualne zrzuty ustawień GitHub: publiczne MM_COLLECTION_ENABLED=true, MM_SPLIT_ENABLED=true, MM_EVENT_PUBLICATION_ENABLED=false; prywatne MM_EVENT_PRIMARY=false, MM_PUBLICATION_ENABLED=true. Budżet Actions 0,00/5,00 USD (0%). Nie zmieniano zmiennych ani budżetu. Zrzuty stanowią dowód odczytu właściciela, nie bezpośredni odczyt API administracyjnego.
- Przed zmianą sprawdzono historię obu repozytoriów: brak aktywnej płatnej kolekcji w odczytanej historii, brak rezerwacji ABC i OddsPapi na 06.12. PR #103 head `48459563723067e965288eb0a215e3256a30f603`, trzy CI SUCCESS (47626164176/47626164153/47626164150), mergeable clean. Prywatny #3 nadal open, CI 47624936140 SUCCESS. Pełny dodatkowy offline parity 47625194567 w toku. Dzisiejszy komplet źródeł niepotwierdzony; poprzedni udany audyt poza limitem świeżości.
- Aby usunąć zależność kołową (stary wolny audyt blokuje świeże dane wymagane do wydania), wydzielono wyłącznie już zatwierdzoną i sprawdzoną zmianę wydajnościową #105 z #103. Na main commit `1c65c5f06f42d986f0bc7d071fd1eb0424634d91` zmienia jedną linię .github/workflows/oddspapi-audit.yml: pin `db83245f2504c1d3b11159bb049d3199a0e9d820` → `72d9f32397e2fb5dd90929f57c106ad09fedb0df`. GitHub potwierdził zapis, dokładną jednoliniową różnicę i odczyt nowego pinu na main. Nie wdrożono pozostałych zmian #103 ani #104. Płatny kolektor nadal f9aa943; żadnych zmian matematyki, cen, frozen, progów, TOP, kontroli świeżości i walidacji. Wykazano, że oddspapi_outcomes pobiera nieodpłatne publiczne CSV football-data.co.uk, bez zapytań do płatnego OddsPapi; workflow audytu czyta istniejące artefakty GitHub i wyniki publiczne. Włączony wcześniej push workflow uruchomił tylko niezależny audyt `47627636918` (in_progress przy weryfikacji). Nie wysyłano osobnego dispatch/rerun. Publikacja zdarzeniowa nadal wyłączona, dotychczasowe bramki niezmienione. Nie wykonano dodatkowych płatnych zapytań sportowych, zmian budżetu ani zapisu R2 w tym kroku.
- Odbiór tej naprawy wymaga sukcesu 47627636918 z kompletnym artefaktem oddspapi-rolling-audit, nienaruszonymi bramkami kalibracji oraz potwierdzeniem źródeł. Pełne wydanie #103/#3, strict preflight, PWA i odbiór 3 dni pozostają osobno zablokowane do spełnienia warunków. W razie problemu cofnąć wyłącznie pin audytu, bez ponawiania kolekcji i bez modyfikacji rezerwacji. Przed scaleniem #103 uwzględnić bieżący main oraz niniejszy wpis, uniknąć zdublowania pracy i ponownie potwierdzić dokładny kod/CI.

## 06.12.2026 — produkcyjny odbiór naprawy wydajności audytu

- Run `47627636918` na `1c65c5f06f42d986f0bc7d071fd1eb0424634d91` zakończony SUCCESS (start 08:23:33 UTC, zakończenie 08:27:38 UTC, 245 s). Job 146012647879: wszystkie kroki SUCCESS; log potwierdza 25 archiwalnych overlayów, DISCIPLINARY_COVERAGE_EVIDENCE=PASS, PRICED_SHADOW_SETTLEMENT_GATES=PASS, MULTIMODEL_CALIBRATION_READINESS=PASS. Artefakt oddspapi-rolling-audit 15978581321, 125849 B, SHA256 wg metadanych GitHub aef54c2c9b25ac4e536032ebd7f34cbadcdc9c966ab8b41ed7339ae7fb477109. W tej kontroli odczytano logi i metadane, nie rozpakowywano ZIP-a lokalnie. Odbiór wykonania produkcyjnego naprawy #105 pozytywny; pełny replay referencyjny offline 47625194567 nadal w toku.
- Następczy niezależny PDF 47627993642 SUCCESS, artefakt 15977419940. Readiness 47627993610 skipped przy wyłączonej publikacji zdarzeniowej. Nie jest to dowód zapisu R2 ani dzisiejszych kursów. Dzisiaj brak rezerwacji ABC i OddsPapi w odczycie i brak ukończonego kompletu 06.12. Odbiór automatycznego trybu zdarzeniowego pozostaje 0/3.
- PR #103 head 4845956 po aktualizacji main ma mergeable=false/dirty; przed kolejnym scaleniem uzgodnić rejestr i już aktywowaną jednoliniową zmianę pinu, bez dublowania implementacji. Prywatny PR #3 pozostaje open/clean, CI 47624936140 SUCCESS. Nie scalono #103/#3/#104, nie zmieniono matematyki, bramek, budżetu i R2, nie uruchomiono dodatkowych płatnych zapytań API. Kolejny krok: aktualny normalny cykl ABC/OddsPapi, synchronizacja #103 i ponowne CI, następnie strict prywatny preflight i odbiór wydania.

## 06.12.2026 — synchronizacja PR #103 z main po odbiorze #105

- Synchronizacja na polecenie właściciela: head `48459563723067e965288eb0a215e3256a30f603`, main `216842d68846f4192c9cb47076eb741b56ca54e3`, wspólny przodek `4a8bbc91c2ed17ee9efdda4acb786735007b97d9`. Zmiany main od wspólnego przodka obejmują wyłącznie jednoliniowy pin audytu i dwa nowe wpisy rejestru. Kandydat #103 już zawiera identyczny pin 72d9f32 i dodatkową retencję dowodów; zachowano jego kod i workflow bez zmian. Do rejestru kandydata dołączono obie nowe sekcje main bez usuwania wcześniejszych wpisów. Merge commit z dwoma rodzicami, aktualizacja wyłącznie feat/mm-quality-audit, bez force push. Wymagane ponowne CI dokładnego commitu i kontrola zgodności z prywatnym pinem. Brak scalenia do main, zmian ustawień, matematyki, budżetu, R2 i płatnych zapytań API.

## 11.12.2026 — ABC Watchdog: odbiór częściowy i poprawka redirect

- Zrzuty właściciela z Cloudflare potwierdzają utworzenie Workera, dwa Cron Triggers (43 6 * * *, 43 7 * * *), włączone logi i zmienną produkcyjną ABC_WATCHDOG_MODE=observe. Widoczne fragmenty kodu zgodne z repozytorium przed poprawką; brak niezależnego odczytu pełnej wersji produkcyjnej.
- Logi 11.12: 07:43:42.078 CET — outside_warsaw_window (PASS); 08:43:49.321 CET — Invalid redirect value. Use "follow" or "manual" (FAIL). Flaga fetch_redirect_error niedostępna w panelu wg właściciela. Niepotwierdzony czas CPU i brak udanego odczytu GitHub w tym wywołaniu.
- Właściciel potwierdził ręczne wklejenie kompletnego kodu z redirect:"manual" w obu żądaniach i Deploy; brak niezależnego potwierdzenia identyfikatora wersji po wdrożeniu. Repozytorium synchronizuje tę minimalną zmianę GET/POST i dodaje asercję redirect oraz cztery scenariusze odpowiedzi 3xx. Przebieg 28 scenariuszy z atrapami odpowiedzi PASS w izolowanym JS (adaptacja importów/eksportów na potrzeby wykonania, nie uruchomienie node --test). Statusy 3xx nie są akceptowane i nie powodują ponowienia POST. Nie wysyłano żądań do dostawców ani dispatch, nie zmieniano harmonogramów, budżetu, R2 ani matematyki modeli.
- Kolejny odbiór: 12.12 o 07:43 i 08:43 CET, sprawdzić wynik ABC_WATCHDOG, błędy, CPU, wersję produkcyjną i brak POST. Tryb observe pozostaje aktywny; dispatch niezatwierdzony do spełnienia warunków z instrukcji Watchdoga. Nie zaliczać testu z 11.12 do odbioru pełnego.

## 11.12.2026 — synchronizacja kandydata MM-06 po poprawce Watchdoga

- Synchronizacja wyłącznie gałęzi feat/mm-quality-audit: main 67dd116a265efe59fb2ed6a5675d03adec729a03, poprzedni head 95574a4aa9db096c64eec11111dc0060dfa809c4, wspólny przodek 216842d68846f4192c9cb47076eb741b56ca54e3. Jedyny wspólny zmieniony plik to rejestr; zachowano wszystkie dopisane linie obu stron. Pozostałe pliki kandydata kopiowane przez SHA blob na drzewo aktualnego main, zachowując dane PitchAPI i poprawki Watchdoga. Wymagane CI nowego head i repin prywatnego #3; bez scalenia do main, bez zmian matematyki, budżetu, R2 lub uruchamiania płatnych kolekcji.

## 11.12.2026 — GO administracyjne i instalacja MM-06

- Zrzuty właściciela z godz. 14:24 CET: budżet Actions 0,00/5,00 USD (0%), publiczne MM_COLLECTION_ENABLED=true, MM_SPLIT_ENABLED=true, MM_EVENT_PUBLICATION_ENABLED=false (nazwa skrócona w tabeli UI), prywatne MM_EVENT_PRIMARY=false, MM_PUBLICATION_ENABLED=true. Nie zmieniano zmiennych ani budżetu. Zrzuty stanowią dowód odczytu właściciela, nie bezpośredni odczyt administracyjny API. Strict preflight na 38d67aa i import PWA PASS wg wpisu odbioru z 11.12. W odczytanej historii obu repozytoriów nie było aktywnych przebiegów przed scaleniem. Od odbioru main publiczny c2395c2 zmienił wyłącznie dokumentację (14 dopisanych linii).
- Publiczny PR #103 scalony metodą merge na dokładnym head 38d67aaf2de3eb6a007db2fc4ac3a2e987289665; nowy main 015f494b8f642dd52cddef7e64c7bbdfdd89613f. Porównanie z testowanym head potwierdziło wyłącznie 14 linii dokumentacji różnicy, zachowanie wpisu preflight. Push uruchomił niezależny rolling audit 48791944838. Przed scaleniem prywatnym ponownie odczytano kolejkę prywatną (brak aktywnych runów). Prywatny #3 oznaczono ready, scalono na dokładnym head dd1178d60214e45f551cf1536570237422283c18; nowy main a1768b0a960eb3db56d1b7b2c685fd7663a7496b, drzewo identyczne z testowanym head. Zweryfikowano produkcyjne piny i bajtową zgodność wydawcy z szablonem. Nie uruchomiono ręcznego dispatch, płatnej kolekcji, nie zapisano R2, nie zmieniono matematyki, budżetu, Watchdoga ani TOP. Holdout prospektywny w zainstalowanym workflow czeka na normalny przyszły cykl; nie dopisywać receiptów wstecz.
- Następne kroki: read-only strict preflight na prywatnym main (PREFLIGHT_MM06_OK), kontrola audytu 48791944838, wdrożenie istniejącej PWA, następnie nowy kompletny pakiet z prawidłowymi cutoffami i potwierdzony zapis R2 oraz odczyt w telefonie. Nie nadpisywać pakietu o identycznych cutoffach. Odbiór MM-06 w produkcji oraz MM-07/kalibracja/TOP nadal otwarte. Brak uprawnienia do uruchomienia workflow dispatch przez dostępny konektor; operator może uruchomić preflight z GitHub Actions.

## 11.12.2026 — pozytywny odbiór MM-06 w produkcyjnym GitHub

- Prywatny read-only preflight 48792392991, job 150008607467, na main a1768b0a960eb3db56d1b7b2c685fd7663a7496b: wszystkie kroki SUCCESS. Log o 14:33:58 CET potwierdza PREFLIGHT_MM06_OK. Niezależny weryfikator: 20114 rozliczeń, 1029 różnych meczów, 814 tabel miar, 4 zestawy CI, Decimal precision 40, tolerancja 1e-12, PASS. ZIP 3760173 B; tymczasowy pakiet usunięto; zero zapisów R2 w preflight.
- Publiczny rolling audit 48791944838, job 150007037763, SUCCESS: 28 archiwów, 225 różnych rozliczonych meczów, 986 dokładnie wycenionych rozliczeń SHADOW, exact fixture union=true, CALIBRATION_GO=false. Artefakt 16525163730, SHA256 wg GitHub 6cc2e44dfc5c30907c2d641a64c78fe5c412350786cc6a331ccf40e646e33b7c. Odczyt logów i metadanych, bez ponownego rozpakowania ZIP. Odbiór produkcyjnego mechanizmu GitHub PASS; wdrożenie PWA na istniejącym multimodel-private, publikacja wzbogaconego pakietu przy nowych cutoffach i odbiór mobilny pozostają otwarte. Nie nadpisywać pakietu o identycznych cutoffach; nie zmieniać ustawień Access, bindingów R2 i Watchdoga. Kalibracja i TOP nadal zablokowane.

## 12.12.2026 — P0 stabilność PWA i dostarczenie MM-06

- Odbiór użytkownika 11.12 wieczorem: Cloudflare Ready dla wydania MM-06 i późniejszych buildów, ale zwykły Edge zwraca ERR_FAILED dla / i /index.html, natomiast /api/panel/session potwierdza aktywną sesję. InPrivate otwiera panel 0.3.0, pobiera pakiet i wyświetla nową sekcję MM-06. Zrzuty: prognozy 11.12 01:10, kursy 01:23, zakres audytów 10.12 09:51–11.12 01:22 CET, ABC 4533 pozycji/221 meczów, SHADOW 969/204; brak osadzonego raportu MM-06 i dowodów holdoutu. To odbiór interfejsu PWA, nie pełnej publikacji. Konektor nadal pokazuje ostatni prywatny zapis z poprzedniego pinu oraz udany read-only preflight nowego wydania; nie potwierdzono późniejszego runu wydawcy ani przyczyny opóźnienia.
- Hipoteza PWA: generator vite zapisuje index.html przez Cache.addAll (domyślnie follow), Cloudflare domyślnie kanonizuje /index.html do /, a SW zwraca zapisany Response dla nawigacji z manual redirect; przeglądarka może odrzucić redirected response. Hipoteza zgodna ze zrzutami, nie jest jeszcze dowodem rzeczywistej przyczyny. Plan: kanoniczny /, zweryfikowany shell bez przekierowań i odpowiedzi Access, network-first tylko dla właściwej nawigacji, zachowanie danych IndexedDB, kontrolowana aktywacja, odzyskanie wyłącznie cache/SW, testy regresji i rzeczywisty Edge/Android. Dokumentacja: https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/ .
- Osobny etap publikacji: obserwowalność pełny MM-06 / podstawowy fallback / brak świeżych źródeł / wynik zapisu. Zachować obecne harmonogramy, bramki, ochronę Warsaw-day/48h, same-cutoff i ETag; nie wymuszać ponownej płatnej kolekcji. Potwierdzić publikację i receipt MM-07 na przyszłym normalnym cyklu, bez backfill. PR #104 i matematyka pozostają oddzielne; kalibracja/TOP zablokowane. Właściciel zlecił realizację i rejestrację wszystkich zmian. Prace przygotowywane w odrębnych gałęziach, bez bezpośredniego wdrożenia nieprzetestowanego kodu.

### 12.12.2026 — realizacja P0: poprawki, testy i wydanie diagnostyki MM-06

- PWA [PR #106](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/106): `0179b2f` implementacja i `efc7218` korekta testu kolejności listy. Zmieniono generator Vite, wydzielono `panel/sw-template.js`, kanoniczny / zamiast /index.html, ścisły odczyt shell (same-origin, brak przekierowań, marker autoryzowanego Workera, typ treści, SHA-256 każdego pliku przed instalacją), network-first dla / i /index.html, fallback tylko po błędzie sieci, nie na odpowiedzi 401/403/503. Aktywacja po kompletnym zapisie; usuwane wyłącznie stare cache z prefiksem multimodel-shell-. Uwierzytelniony /api/panel/recovery z zewnętrznym skryptem naprawy (bez czyszczenia IndexedDB), link w panelu, updateViaCache:none. Endpointy sesji i danych oraz polityka Access/konfiguracja R2 bez zmian. CI 48894804763 job 150370402862 SUCCESS: 49 testów Node (48 pass, 1 skip, 0 fail), 6/6 testów wygenerowanego SW, build i regresje PASS. Lokalny test Chromium z dokładnym blobem 3c3e7faa zatrzymał się przed odtworzeniem błędu na ERR_BLOCKED_BY_ADMINISTRATOR; nie obchodzono polityki. Dodano test przeglądarkowy na rzeczywistym buildzie i lokalnej atrapie hosta w CI, commit 822dc01. Pierwsze CI 48895629448 FAIL wyłącznie krok przeglądarkowy z powodu eval używanego przez wait_for_function pod produkcyjnym CSP; reszta kroków do tego miejsca PASS. Commit 10f848d zmienia tylko test na polling DevTools bez osłabiania CSP. Odbiór tego head i scalenie #106 oczekują na wynik CI; rzeczywisty Edge i Android po wdrożeniu nadal wymagane.
- MM-06 dostarczanie [PR #107](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/107), head 11a682746c7382906bc1fd2f9c580ef0e1067eac: nowy tools/panel_quality_status.py odczytuje faktyczną obecność mm06 po weryfikacji ZIP, sprawdza marker PASS i skrót raportu; nie zastępuje niezależnego audytu. Szablon wydawcy rejestruje verified_mm06/base_only, wynik published/unchanged, rozróżnia pominięcie/błąd i zapisuje podsumowanie bez prywatnych rekordów. UI jawnie odróżnia brak pełnego raportu od lokalnie zachowanego. Testy publiczne 48895023085 i 48895023183 SUCCESS. Publiczny merge 562083df79adf973702d662d7bf07b1af8266b38, drzewo zgodne z przetestowanym head.
- Prywatny [PR #4](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/4) head 42fe6974f0befeecc6fc9cad2ae69511e50a86e0: repin trzech workflow do 11a6827, aktualizacja szablonu i testy dokładnego skryptu zapisu/podsumowania. CI 48895425451 job 150372559093 SUCCESS; przed scaleniem kolejka prywatna pusta w odczytanej historii. Scalono c0f1a0fc08a80825d948bfb69f13217382508652, drzewo zgodne z head, produkcyjny szablon zgodny bajtowo po podstawieniu pinu. Nie zmieniano harmonogramu, trybu publikacji, same-cutoff, ETag, Warsaw-day, 48 h, polityki base fallback, limitów API, budżetu, Watchdoga ani matematyki. Nie wywołano ręcznie płatnej kolekcji, dispatchu publikacji ani zapisu R2. Pełne wzbogacenie R2 i postęp receiptów nadal wymagają obserwacji nowego normalnego cyklu, nie zaliczać samej obecności diagnostyki do odbioru. Kalibracja i TOP zablokowane; #104 niescalony.

### 12.12.2026 — potwierdzony błąd PWA i odbiór naprawy Chromium

- Drugi test przeglądarkowy 48895862532, job 150374074477, odtworzył LEGACY_REDIRECT_ERR_FAILED=REPRODUCED; scenariusz przerwany przez równoległą nawigację do chrome-error://chromewebdata/. Poprawka testu 8af56c33a05a5603d1b803bf121f63cc0ccc5a93 otwiera nową kartę w tym samym profilu. Nie zmieniano kodu naprawy ani CSP.
- Końcowy CI 48896013024, job 150374588220, SUCCESS: Node 48 PASS/1 skip/0 fail, SW 6/6 PASS, build i regresje PASS. Log prawdziwego Chromium na rzeczywistym buildzie oraz lokalnej atrapie hosta: LEGACY_REDIRECT_ERR_FAILED=REPRODUCED, MIGRATION_AND_INDEXEDDB=PASS, REDIRECT_AND_HTTP_ERRORS=PASS, OFFLINE_SHELL=PASS. Potwierdza reprodukcję mechanizmu i migrację z zachowaniem syntetycznego IndexedDB oraz obcego cache, obsługę 401/403/503 i pracy offline. Nie jest to odczyt rzeczywistej sesji Cloudflare ani test fizycznego telefonu.
- Porównano rozłączne zakresy zmian #106 i aktualnego main po #107, GitHub mergeable=true; scalono #106 na dokładnym head 8af56c3 metodą merge, nowy main 67b8c061c6cfdc992162f7d8fbd09213a16f3974. Oczekuje automatycznego build/deploy Cloudflare i potwierdzenia przez właściciela zwykłego Edge/Android. Po deploy, jeśli profil nadal blokuje start, użyć uwierzytelnionego /api/panel/recovery, nacisnąć Napraw pliki aplikacji i zamknąć pozostałe karty MultiModel. Nie kasować IndexedDB. Nie potwierdzono publikacji wzbogaconego R2 ani nowego holdoutu; kolejne normalne cykle i nowe statusy wydawcy są warunkiem odbioru. Zero ręcznych dispatchów, zapisów R2, zmian budżetu i matematyki w tej iteracji.

## 14.12.2026 — odbiór częściowy ABC Watchdog po poprawce redirect

- Zrzut Observability właściciela: 13.12 08:43:49.478 CET `workflow_read_failed:403` (FAIL); 14.12 07:43:42.269 CET `outside_warsaw_window` (PASS); 14.12 08:43:50.980 CET `would_dispatch`, day=2026-12-14 (PASS trybu observe). Oba sloty 14.12 wykonały się zgodnie z oczekiwaniem. Brak dowodu POST/dispatch; tryb obserwacji nie uruchamia ABC. Nie ustalono przyczyny 403, nie odczytano pełnego logu 12.12 ani CPU i identyfikatora wersji produkcyjnej. W odczycie GitHub 14.12 prywatny publikator 49196833602 i 49247418661 pominął zapis z `no_current_warsaw_day_odds`. Ostatnia widoczna nieudana próba ABC 49174888769 z 13.12 odrzucona przez istniejącą rezerwację `claim_already_exists:forecast:2026-12-13`; nie usuwać rezerwacji i nie ponawiać płatnej kolekcji. Przed aktywacją dispatch potwierdzić CPU, wersję, przyczynę/obsługę 403, aktualny budżet oraz bramki i ochronę atomową; osobny ograniczony token zgodnie z ops/abc-watchdog/README.md. Nie zmieniano trybu, kodu, harmonogramów, budżetu, R2 ani matematyki. Wpis dokumentacyjny na podstawie zrzutu i poprzedniego odczytu logów GitHub.

### 14.12.2026 — potwierdzenie budżetu i dalszy odbiór PWA

- Zrzut właściciela z panelu Budgets: Actions 0,00/5,00 USD (0%), bez widocznej blokady budżetowej Actions. Pozostałe produkty mają osobne zerowe budżety i blokady. Nie jest to pomiar wykorzystania darmowych minut ani dowód braku innych ograniczeń GitHub. Nie zmieniano budżetu.
- Zrzut zwykłego Edge nadal pokazuje ERR_FAILED dla czystego adresu głównego multimodel-private. Odbiór PWA po #106 pozostaje otwarty; nie potwierdzono aktywnej wersji Cloudflare ani przyczyny utrzymywania się błędu w tym profilu. Zalecono istniejący uwierzytelniony endpoint /api/panel/recovery, naprawę wyłącznie cache/SW, zamknięcie pozostałych kart i ponowny start. Jeżeli endpoint nie odpowie lub naprawa nie pomoże, zweryfikować wdrożenie Cloudflare i szczegóły błędu, nie usuwać IndexedDB. Brak zmian kodu/ustawień w tej kontroli.
- Nadal wymagane szczegóły 403 Watchdoga, CPU i wersja produkcyjna; pozostawić observe do odbioru. Nie generowano tokenu ani nie uruchamiano kolekcji.

### 14.12.2026 — pozytywny odbiór dostępu i synchronizacji w zwykłym Edge

- Zrzut właściciela po instrukcji użycia endpointu recovery: zwykły Edge wyświetla panel MultiModel 0.3.0 i komunikat „Pobrano i zweryfikowano pakiet. Dane zapisane na urządzeniu.” Potwierdzono działanie dostępu i importu w tej sesji desktopowej. Nie potwierdzono bezpośrednio wykonania przycisku recovery, konkretnej wersji Workera, trwałości po ponownym uruchomieniu ani odbioru Androida.
- Widoczne daty Warszawa: prognozy 13.12 00:09, kursy 13.12 00:22, audyty 12.12 11:34–13.12 00:22; panel prawidłowo oznacza archiwum, starsze prognozy/kursy i co najmniej jeden audyt starszy niż 48 h. Zgodne z ostatnim potwierdzonym zapisem R2 13.12 (run 49055845399, verified_mm06/published); nie odczytano manifestu ani sekcji MM-06 w tej sesji, więc pełny raport i liczniki holdoutu wymagają zrzutu zakładki Audyt i kalibracja. Priorytety nadal: brak cyklu 14.12, niezawodność ABC/Watchdog, idempotencja publikacji R2, trwałość PWA na telefonie. Nie zmieniano kodu, ustawień ani danych R2.

### 14.12.2026 — odbiór pełnego MM-06 w zwykłym Edge i postęp MM-07

- Zrzut właściciela z zakładki Audyt i kalibracja potwierdza komunikaty „Pakiet zawiera zweryfikowany pełny raport MM-06” i „Zweryfikowany audyt pobrano z prywatnej migawki”. Odbiór dostarczenia pełnego MM-06 do panelu desktopowego PASS, spójny z verified_mm06/published w runach 48926874156 (12.12) i 49055845399 (13.12). Nie odczytano wszystkich tabel raportu na urządzeniu ani nie potwierdzono Androida i trwałości po ponownym starcie.
- MM-07: stan migawki 13.12.2026 03:27 Warszawa, 324 zarezerwowane mecze, 2 dowody odbioru, kwarantanna 0, zapis artefaktu po rozpoczęciu meczu 0, niezależnie zwalidowane mecze 0. Licznik obejmuje ostatnich 100 uruchomień kolektora i retencję artefaktów 90 dni; nie jest licznikiem całego życia. Nie utożsamiać rezerwacji z walidacją. Historia treningu, embargo 48 h i zamknięty plan eksperymentu wymagają potwierdzenia; kalibracja i TOP pozostają zablokowane.
- Nadal otwarte P0: same_cutoff_conflicting_payload (12 i 13.12), brak świeżego kompletu ABC/OddsPapi 14.12, niezawodność Watchdoga (403 z 13.12), odbiór mobilny PWA i trzy kolejne kompletne cykle. Nie zmieniano kodu, matematyki, budżetu, R2 ani ustawień; wpis dokumentacyjny na podstawie zrzutu właściciela i wcześniejszej kontroli GitHub.

## 14.12.2026 — P0 idempotencja MM-06, niezawodność ABC i synchronizacja Double Chance

- Odczyt logów prywatnych: 12.12 04:50 CET run 48926874156 `verified_mm06/published`, 12.12 11:26 run 48962482404 `verified_mm06` i `same_cutoff_conflicting_payload`; 13.12 03:28 run 49055845399 `verified_mm06/published`, 13.12 09:21 run 49085869843 analogiczny konflikt. W każdej parze identyczne źródła i cutoffy; niezależna weryfikacja 20114 rozliczeń/1029 meczów/814 tabel PASS. Dnia 14.12 runy 49196833602 i 49247418661 pominęły zapis `no_current_warsaw_day_odds`. Kod tools/panel_quality_prepare.py potwierdza zmienny `holdout_progress.as_of_utc=datetime.now(...)` przy każdym przygotowaniu; jest to wystarczająca przyczyna różnicy bajtów, ale nie dowód, że była jedyną różnicą w rzeczywistych parach (ZIP-y nie zostały zachowane/porównane w tej sesji).
- Publiczny PR #108 https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/108, head ea69e57f01a8bad1293f099d0847f77f775c0141: w `publish()` rozpoznaje wyłącznie powtórzenie zweryfikowanego MM-06, gdy manifest bez generated_at i files, źródła, pozostałe pliki oraz AUDIT bez jednego pola `holdout_progress.as_of_utc` są identyczne. Kontrola schematów, statusu PASS i skrótu raportu, bramek i chronologii dowodów. Wynik `MM06_REPEAT_OBSERVATION_ONLY=unchanged`, zero PUT i zachowanie poprzednich bajtów. `compare()` i reguły same-cutoff dla rzeczywistych różnic, Warsaw-day/48h, IfMatch i aktualność niezmienione. Test odtworzył różne czasy na dwóch zweryfikowanych syntetycznych pakietach; zmiana receiptów, raportu, źródła, audytu, innych plików lub brak MM-06 nadal blokuje zapis. Publiczne CI 49407044674 (job 152071898337, 16+54 testy PASS) i 49407044679 SUCCESS. Prywatny PR #5 https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/5, head d8e947eb38ebbeb56c8f18b9f49af5dc9ade9749, pięć zamian pinu w trzech workflow, zgodność szablonu, CI 49407487213 SUCCESS. Publiczny PR i prywatny PR pozostają open, brak scalenia/publikacji. Po scaleniu #109 porównanie zakresów wykazało rozłączność zmian; REST #108 mergeable=true/clean. Wymagany rzeczywisty read-only replay par 12 i 13.12 z dokładnymi historycznymi artefaktami, kontrola treści i raport GO/NO-GO. Nie zmieniać cutoffów, nie nadpisywać R2, nie traktować zmian receiptów jako samego odświeżenia zegara. Jeśli odtworzenie par niemożliwe, udokumentować ograniczenie i odroczyć pełny odbiór.
- ABC: run 49037950274 schedule 13.12 00:04 CET SUCCESS, run 49174888769 schedule 13.12 23:50 CET FAIL `claim_already_exists:forecast:2026-12-13`; tag forecast 13.12 istnieje, tag 14.12 w odczycie REST 404. Chronologia wskazuje dwa opóźnione uruchomienia w jednej dobie; atomowa rezerwacja prawidłowo zatrzymała powtórzenie przed płatną kolekcją. Nie uznawać tej blokady za awarię dostawcy; oddzielnie brak terminowego startu 14.12. Nie usuwać tagów, nie zmieniać workflow na sukces przy duplikacie bez analizy wszystkich downstream triggerów. Watchdog 14.12 `would_dispatch`, 13.12 403 pozostaje bez ustalonej przyczyny. Publiczny PR #109 head 5ea50db3e7c09ba804dc8c755c41a1d4591e97e5: diagnostyka wyłącznie liczbowych nagłówków x-ratelimit-remaining/reset i retry-after, klasyfikacja 403/429 bez zgadywania, bez logowania sekretów/treści odpowiedzi, bez ponowień, opcjonalny istniejący ograniczony token w observe używany tylko do GET; wszystkie dotychczasowe bramki i brak POST w observe zachowane. Dodano oddzielne offline CI. Runy 49407324495 (job 152072921986: 3/3 zestawy, w tym dotychczasowe 28 scenariuszy) i 49407324343 SUCCESS. Scalono #109 metodą merge na dokładnym head, commit 6c36d07f65a7ba8bf91ba7a7316968161f576f2c, drzewo zgodne z head. Nie wdrożono do Cloudflare, nie generowano tokenu, mode observe pozostaje. Weryfikacja produkcyjnego CPU i wersji oraz bezpieczny test odczytu uwierzytelnionego przed dispatch nadal wymagane. Dokumentacja nagłówków: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api .
- PR #104 https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/104: zsynchronizowano dotychczasowy head 92c007ca965fcbde5a0242892c4917c18c7c19ed z aktualnym codex/oddspapi-odds-layer 0063c802dc78d44fef00e4ebdfab416c70705e34. Jedyny konflikt w CI rozstrzygnięto przez zachowanie obu zestawów testów, plik github_models/oddspapi_market.py i narzędzia DC zachowane bajtowo z dotychczasowego head; drzewo bazowe zawiera optymalizację #105. Merge commit kandydata 1a3ef06a070f4ac0f613897ad425a665f6ad8180, mergeable=true; run 49407159177 job 152072314627 SUCCESS (29+12+8 testów). Nie scalono PR ani nie zmieniono żadnego produkcyjnego pinu. Potrzebny ponowny sparowany replay aktualnej próby archiwalnej z rozróżnieniem korekty benchmarku i zmiany populacji, osobna decyzja o matematyce.
- W tej iteracji zero ręcznych płatnych dispatchów, zmian harmonogramów, budżetu, kluczy, danych historycznych, R2 i produkcyjnej matematyki. PWA desktop PASS na zrzucie właściciela, mobilny odbiór i trwałość nadal otwarte. MM-07 ma 324 rezerwacje/2 dowody, niezależna walidacja 0; nie odblokowywać kalibracji/TOP. Dalsza praca Codex: rzeczywisty replay R2, dowody przyczyn opóźnionych schedule/bezpiecznego Watchdoga, powtórny replay #104; bez scalenia #108/#5/#104 ani zmiany pinu przed odbiorem. Zachować ścisłe bramki, zapisywać dowody i decyzje w niniejszym rejestrze.

## 15.12.2026 — potwierdzenie kompletnego cyklu i kontrola odbioru Codex

- ABC 49456097204 SUCCESS, job 152241368173: rezerwacja 15.12, cutoff 04:38:26 CET, 325 spotkań w 7 dniach, 18 dzisiaj, brak missing/invalid/partial dates. OddsPapi 49457731476 SUCCESS z rezerwacją 15.12. Split audit 49457731380 SUCCESS; receipt nowego źródła 49456097204-1: 187 rezerwacji w tym dowodzie, independent_validation_ready=false. Nie sumować z poprzednimi 324 bez deduplikacji. 
- Prywatny wydawca 49492780910, job 152363289210, SUCCESS na dotychczasowym pinie: źródła ABC i odds powyżej, audit 49249269429, abc_audit 49457731380. Weryfikator PASS: 20140 rozliczeń, 1030 różnych meczów, 818 tabel miar. Log 09:06:22 CET MM06_PAYLOAD=verified_mm06, MM06_PUBLICATION=published. Potwierdzony jeden kompletny cykl po przerwie 14.12, nie odbiór poprawki idempotencji #108/#5 ani trzech kolejnych cykli. Odczyt logów, bez rozpakowania ZIP lub manifestu R2. 
- Kontrola po komunikacie właściciela o możliwym zakończeniu Codex: przed tym wpisem main 078e04ddb99151f7e8327a02c44d93137e26dd06, otwarte #108 ea69e57, prywatny #5 d8e947e, #104 1a3ef06, bez nowych komentarzy i zmian tych headów. Nie znaleziono opublikowanego raportu odbioru Codex. Wymagany wynik lokalny lub opublikowany raport przed scaleniem. #109 pozostaje scalony tylko w repo; Cloudflare observe i aktywna wersja niepotwierdzone. Nie zmieniano kodu, pinów, matematyki, R2 ani budżetu; kalibracja/TOP zablokowane.

## 15.12.2026 — MultiModel — niezależna weryfikacja R2, ABC, Double Chance i MM-07

Kontrola rozpoczęta po wpisie z 14.12 na `078e04d`. Po wznowieniu uwzględniono wpis z 15.12 na `209aae5` i nowe artefakty. Zmienił się tylko rejestr na main. Prywatny main `c0f1a0f`. Niezależność oznacza odtworzenie i dodatkowe testy poza CI. Formalne zatwierdzenie PR i walidacja przyszłych prognoz to osobne etapy.

| Zakres | GO | NO-GO |
|---|---|---|
| [#108](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/108) i prywatny [#5](https://github.com/karolbarankiewicz1984-ui/multimodel-private-sync/pull/5) | Powtórzenie z innym czasem obserwacji bez PUT w rekonstrukcjach | Brak oryginalnych ZIP i brak alarmu przy zmianie wyłącznie pochodzenia. Bez scalenia i zmiany pinu |
| ABC i [#109](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/109) | Utrzymać rezerwacje i blokadę duplikatów. Testy Watchdoga offline PASS | Automatyczny dispatch, zmiany limitów i uznanie trzech kolejnych cykli |
| [#104](https://github.com/karolbarankiewicz1984-ui/kb-score-model/pull/104) | Korekta benchmarku badawczo. Najnowszy przekrój DC obejmuje 387 pozycji ze 169 meczów | Scalenie i wdrożenie matematyki bez osobnego odbioru. Prognozy modeli pozostały takie same |
| MM-07 | Odtworzono 324 mecze w 2 dowodach. Aktualnie 386 w 3 | Niezależnie zwalidowano 0. Bez kalibracji, produkcyjnego Quality Score i TOP |

### #108 i prywatny #5 — zachowane źródła, granice dowodu i konflikty R2

**Co faktycznie zostało.** Dla czterech wykonań prywatnego `publish-panel.yml` na `c0f1a0f` (próba 1, checkout `11a6827`) pobrano logi i listy artefaktów. Każda lista zwraca `total_count=0`. Workflow usuwa pliki tymczasowe, nie archiwizuje końcowych ZIP-ów ani ich skrótów. Udało się odzyskać wejścia, nie da się ustalić każdego bajtu dawnych wyjść. Nie pobierano obiektu produkcyjnego. Rozmiary z logów to kolejno ZIP i rozpakowany `AUDIT.json` w bajtach.

| Dzień Warszawy | Publikacja / konflikt | ZIP z logów | AUDIT z logów w obu | Cutoff forecast / rolling / split w UTC |
|---|---|---|---:|---|
| 12.12 | 48926874156 / 48962482404 | 3 750 062 / 3 750 065 | 30 840 852 | 12.12 00:31:30.249611 / 11.12 13:29:38 / 12.12 00:38:43 |
| 13.12 | 49055845399 / 49085869843 | 3 728 184 / 3 728 186 | 30 863 251 | 12.12 23:09:44.956113 / 12.12 10:36:15 / 12.12 23:22:03 |

| Dzień | ABC, run / artefakt | Odds, run / artefakt | Rolling, run / artefakt | Split, run / artefakt |
|---|---|---|---|---|
| 12.12 | 48905881141 / 16586873706 | 48907280977 / 16586258682 | 48791944838 / 16525163730 | 48907280974 / 16587083788 |
| 13.12 | 49037950274 / 16644890609 | 49039714388 / 16644990138 | 48963612673 / 16613190175 | 49039714376 / 16645110320 |

**Metoda.** Runy z linii `Validated source run IDs`, sprawdzone repozytorium, workflow, main, sukces, próba 1, nazwy, powiązanie ze źródłem, SHA-256 GitHub i CRC. Po odmowie pobrania ZIP przez przekierowanie CLI użyto konektora GitHub i zweryfikowano skróty. Osobno dla każdej próby odtworzono `build`, `panel_quality_prepare` i `attach` z historycznego pinu na lokalnych kopiach. Baza `bc77240b`, silnik `aff56108`. Z 31 dostępnych daily do chwili audytu split istniało 29/30, po odrzuceniu nieudanego runu 43772637549 w MM-06 zostało 28/29. Załączono odpowiednio 1 dowód i 223 mecze oraz 2 dowody i 324 mecze. Między próbami w obrębie dnia nie doszedł dowód odbioru.

Każda rekonstrukcja objęła 46 zamrożonych archiwów sprzed holdoutu. Nie podmieniano cutoffów. Wyłącznie dla symulacji zegara generacji i obserwacji przyjęto odpowiednio czas linii z ID źródeł minus 1 s i linii z podsumowaniem weryfikacji minus 10 s. Oryginalnych mikrosekund tych pól w logach nie ma. Python lokalnie 3.12.14, w logach 3.12.16. Rozmiar po kompresji zależy również od konkretnych wartości tych pól. Zgodność rozmiarów i liczników nie zastępuje SHA-256 oryginału.

**Wynik rekonstrukcji.** Zgodność listy i kolejności 46 archiwów z logami 4/4. Każda weryfikacja PASS dla 20 114 rozliczeń, 1029 meczów, 814 tabel i 4 zestawów przedziałów. Długości rozpakowanego AUDIT zgodne 4/4. Odtworzone ZIP-y w kolejności tabeli mają 3 750 064, 3 750 063, 3 728 182 i 3 728 182 bajty, czyli +2, −2, −2 i −4 względem logów.

Porównano nazwy, kolejność i bajty wszystkich 10 elementów, strukturę ZIP oraz rekurencyjnie wartości, typy i klucze JSON. W każdej parze osiem plików identycznych bajtowo (FIXTURES, FORECASTS, ODDS, RESULTS, SOURCE_HEALTH, MODEL_VERSIONS i obie sekcje CALIBRATION). Wszystkie źródła, cutoffy, dowody, liczniki, raport i weryfikacja identyczne wewnątrz dnia. Pełna lista różnic treści rekonstrukcji obejmuje trzy ścieżki. Czasy w tabeli są przybliżeniami użytymi w teście w UTC.

| Plik i pole | 12.12 pierwsza → druga | 13.12 pierwsza → druga |
|---|---|---|
| AUDIT `mm06.holdout_progress.as_of_utc` | 03:50:27.587683 → 10:26:30.860815 | 02:28:01.232071 → 08:20:49.556832 |
| MANIFEST `generated_at_utc` | 03:45:34.817371 → 10:19:38.255900 | 02:21:07.193828 → 08:13:36.449083 |
| MANIFEST `files["AUDIT.json"].sha256` (prefiksy) | `29f0faee2379` → `b0ebe793023a` | `f4ae436d3557` → `5ae94a47eab8` |

- Na poziomie ZIP różniły się znaczniki czasu 10 elementów i CRC obu zmienionych plików. Zmiana długości po kompresji 12.12 tylko MANIFEST −1 B, 13.12 AUDIT +2 B i MANIFEST −2 B oraz wynikające z nich przesunięcia. Porównanie pomiędzy dobami wykazało zmianę 8 z 10 plików, równe tylko CALIBRATION_EXPERIMENTS i MODEL_VERSIONS. Nie łączyć obu dni w jedno powtórzenie.
- SHA-256 po usunięciu tylko `as_of_utc` z postępu holdoutu i kanonicznym kodowaniu AUDIT jest identyczny w obrębie dnia. Dla 12.12 `8c6b0d5a6d223704c23053efcec8d6806080c6d7b6de7bb1a1e6cef95dd97a2d`, dla 13.12 `29fd1ba3f9367bbe58c064f09146f4bb104f23e02fdf00dc1531f8f03afbf6e4`. SHA-256 raportów odpowiednio `195a9ed90c1985352a974c21e28e8eaed07af8ab70c42cb5f0a73f02713190ed` i `2bc5ca65cf4ca473e2488e27654045db7ff77eca078986cfd62faad5008fff79`.
- **Test pełnego `publish()`** z atrapą magazynu w pamięci, bez SDK i sieci. W obu parach stary pin odtwarza `same_cutoff_conflicting_payload`, a #108 zwraca `MM06_REPEAT_OBSERVATION_ONLY=unchanged`. Osobno przesunięcie tylko czasu obserwacji o 5 s przy stałym czasie generacji również daje ten sam komunikat. Identyczny pakiet daje zwykłe `unchanged`. We wszystkich przypadkach poprzednie bajty zachowane.
- Dla obu dni zmiana źródła razem z zegarem, SHA dowodu lub treści raportu z poprawnie przeliczonym skrótem powoduje konflikt. Dodatkowo na 12.12 zablokowano zmieniony audyt, inny plik, czas sprzed dowodu, zmieniony licznik, zgodę na TOP i brak MM-06. Przy każdej mutacji aktualizowano długość i skrót zmienionego pliku. Zmiana wyłącznie ID źródła przy identycznych plikach zwróciła zwykłe `unchanged` w obu wersjach. Czas obserwacji z przyszłości (01.01.2027) w #108 został uznany za powtórzenie. To błędy klasyfikacji. Łącznie 25 prób na pełnych rekonstrukcjach, 25 lokalnych GET i 0 PUT.

**Dodatkowe kontrole.** Na obu bazowych ZIP-ach 2 dni × 2 wersje × 8 wariantów = 32 odczyty lokalne, 0 PUT. Zmiana samego `sources.abc.run_id`, skrótu ZIP źródła, skrótu elementu źródła lub poprawnego `oldest_audit_as_of_utc` o minutę nie wywołała alarmu. Identyczną chwilę zapisaną w innej formie UTC i przepakowanie bez zmian danych również potraktowano jako powtórzenie. Zmiana danych `MODEL_VERSIONS` lub metadanych `RESULTS` dała konflikt. Dodatkowe 11 przypadków na małym pakiecie MM-06 ujawniło, że #108 sygnalizuje obserwację także przy zmianie samego formatowania AUDIT lub dodaniu pola do jego deskryptora, nawet przy identycznym czasie. Żaden przypadek nie wykonał PUT.

**Weryfikacja pinu.** #108 `ea69e57f` względem `11a6827` zmienia w katalogach `tools` i `github_models` wyłącznie `panel_publish.py`. Prywatny #5 `d8e947eb` obejmuje pięć podmian tego SHA w trzech workflow. Szablon po podstawieniu identyczny. Testy prywatne 8/8, zestaw silnika używany przez prywatny CI 41/41, publiczny 51/51 i test Node na tym pinie PASS (zestawy częściowo wspólne). Pierwsza próba 41 testów dała 3 błędy odczytu plików przy niepełnym checkout. Dodano do lokalnego checkout katalog `.github` i powtórzono testy bez zmian kodu.

**Decyzja.** GO dla braku zapisu w odtworzonym scenariuszu. **NO-GO dla pełnego odbioru, scalenia #108/#5 i zmiany produkcyjnego pinu.** W `compare()` identyczne `files` przy równych cutoffach kończą kontrolę przed porównaniem pochodzenia. Ten brak alarmu występował już przed #108. Przy równych cutoffach porównać najpierw źródła i pozostałe niezmienne pola manifestu, ograniczyć zmiany deskryptora AUDIT do długości i SHA, wymagać faktycznej zmiany czasu w dozwolonej chronologii do momentu kontroli, zachować kontrolę treści i 0 PUT. Powtórzyć próby pozytywne i negatywne. Przy następnym zwykłym cyklu przed usunięciem ZIP rejestrować prywatnie dowody porównania, w tym skróty obu oryginałów, plików, znormalizowanej treści i listę różnic. Nie odtwarzać w tym celu płatnego cyklu ani nie publikować surowych danych.

### ABC — kiedy powstaje opóźnienie i co blokuje duplikat

Na wersji `078e04d` workflow `410176760` jest aktywny. Cron `17 7 * * *` oznacza 08:17 CET. W odczycie do 14.12 godz. 23:47 CET, numery 41–51 to 11 kolejnych `schedule` na main, każdy w próbie 1. We wszystkich `created_at = run_started_at`. Job zaczynał się po 2–4 s (mediana 2 s). Od ostatniego możliwego terminu cron do pojawienia się wpisu w Actions mijało 8:38:25–23:29:43 (mediana 15:07:49). To dolna granica, bo REST nie wskazuje dnia pierwotnego slotu. Dla obu startów 13.12 odstęp wyniósł co najmniej 15:47:09 i 15:33:02. Także niezależne crony smoke i selection lab (07:40 i 08:00 UTC) tworzyły runy dopiero o 23:21:53 i 23:42:03 UTC 12.12 oraz 23:07:38 i 23:29:28 UTC 13.12. Wielogodzinne przesunięcie nastąpiło przed widoczną kolejką runnera. Dane nie rozstrzygają przyczyny po stronie GitHub ani ewentualnego pominięcia slotu. [GitHub opisuje ryzyko opóźnień i pomijania schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

[Status GitHub](https://www.githubstatus.com/api/v2/incidents.json) według aktualizacji 14.12 o 21:37 UTC obejmuje m.in. incydenty Actions [04.12](https://www.githubstatus.com/incidents/v78mpshn6902) i [07.12](https://www.githubstatus.com/incidents/53t083fsgv4t). [13.12](https://www.githubstatus.com/incidents/3frb6d8ttxj6) komunikat dotyczył REST API Webhooks w godz. 17:25–19:23 UTC. Brak podstaw, by przypisać mu poranny 403 Watchdoga albo rozkład opóźnień ABC. W dalszej obserwacji zestawiać cron w UTC, `created_at`, `run_started_at`, start joba, czas rezerwacji i cutoff w Warszawie. Zachować identyfikatory runów do ewentualnego wyjaśnienia u GitHub bez ponawiania kolekcji.

| Data i czas utworzenia ABC (Warszawa) | Run ABC | Mecze tego dnia dostępne przy selekcji | Run OddsPapi |
|---|---:|---:|---|
| 04.12 07:46:43 | 47283976595 | 49 | 47285926633 |
| 04.12 16:55:25 | 47370173316 | duplikat | pominięty |
| 05.12 17:20:49 | 47541477177 | 49 | 47542918067 |
| 06.12 17:21:16 | 47672511210 | 33 | 47674229616 |
| 07.12 21:44:37 | 47914894556 | 0 | 47918346115 blokada |
| 08.12 20:30:24 | 48142829796 | 9 | 48145866019 |
| 09.12 23:24:49 | 48419932401 | 0 | 48422122011 blokada |
| 11.12 01:05:21 | 48678397084 | 51 | 48681036539 |
| 12.12 01:27:30 | 48905881141 | 158 | 48907280977 |
| 13.12 00:04:09 | 49037950274 | 122 | 49039714388 |
| 13.12 23:50:02 | 49174888769 | duplikat | pominięty |

- Odtworzono `tools.mm_odds_source.queue_window` dla 9 rzeczywistych kolejek z odpowiadających commitów `research/github-models-frozen` na początek i koniec kroku selekcji. W obu chwilach te same liczby, zgodność 9/9. Wymogi obejmują dzisiejszy cutoff ≤6 h i start meczu ponad 5 minut od sprawdzenia. W logach 07 i 09.12 `no_upcoming_fixtures_today; no_paid_api_calls` przed rezerwacją odds. Tagi forecast 9/9 i odds 7/7 zgodne z SHA zwycięzców. Brak ABC i obu tagów 10 i 14.12, brak aktywnych wykonań w ostatnich 100 uruchomieniach każdego repozytorium przy kontroli. Audyt 49249269429 i niezależny PDF 49250321923 z 14.12 nie uzupełniają braku kursów.
- **GO dla utrzymania blokady.** ABC z cron lub dispatch wymaga main i `MM_COLLECTION_ENABLED`, opcjonalny `expected_warsaw_day` blokuje spóźniony dispatch. Dzień cron wyznacza zegar przy rezerwacji. `tools/mm_paid_claim.py` odrzuca ponowne próby płatne, tworzy osobny tag na zakres i dzień jednym POST, sprawdza ref i SHA. Po błędzie sprawdza istnienie tagu przez GET, nie daje zgody przy niepewności. Kontrola daty przed wywołaniem i przy zamrożeniu chroni przed zmianą doby, bez zwrotu już zużytych zapytań. Jedna rezerwacja pozwala na jedną próbę kolekcji, w której może wystąpić wiele zapytań do dostawcy. Oddzielny PitchAPI prematch i smoke nie są wyzwalane przez ABC.
- 13.12 job 150837195478 zarezerwował forecast o 00:04:49, cutoff 00:09:44 CET, commit `36c390e2`. Odds o 00:22:38, oba tagi na `96305ca1`. Job 151273997476 o 23:50:47 dostał HTTP 422 i `claim_already_exists:forecast:2026-12-13`, krok kolekcji skipped, 0 artefaktów. Analogiczny 422 w jobie 145170616670 z 04.12. **NO-GO dla zamiany duplikatu na sukces**. Uruchomiłoby to odbiorców bez wymaganych danych, a selektory ostatniego sukcesu mogłyby ukryć właściwy run.
- Po duplikacie 13.12 potwierdzono `skipped` dla 8 runów i 10 jobów. Bezpośrednio A5 49174981781 (wymaga forecast, ręcznie ostatni sukces, podobnie CI current-cycle), split 49174981833 (bramka `MM_SPLIT_ENABLED`, oryginalny run/próba, SHA i pochodzenie, audyt ABC/SHADOW i opcjonalny receipt MM-07) oraz Odds 49174981868 (dokładne archiwum, zgodność bajtów, `SOURCE_CYCLE`, kontrola okna przed rezerwacją i kolekcją, bez podmiany źródła z eventu). Wejście ręczne Odds wybiera aktualną kolejkę, nadal wymaga potwierdzenia źródła i rezerwacji. W trybie łączonym audyt pozostaje w ABC.
- Dalej pominięto market rules 49174999119 po Odds, dwa PDF 49174986161/49174999052 oraz readiness 49174986030/49174999011 po split i Odds. W udanym cyklu 13.12 pierwszy przebieg PDF 49039826255 zakończył się sukcesem z `waiting_for_split_audit`, dopiero po 49039714376 drugi 49040387477 dostarczył dwa PDF (16643704592). Potwierdzać artefakty i aktualność. Osobny rolling audit czyta do 35 archiwów, wyzwala niezależny PDF i readiness. W badanym zakresie wszystkie 34 uruchomienia readiness pominięto.
- W trybie zdarzeniowym `MM_EVENT_PUBLICATION_ENABLED` wymaga kompletu źródeł i rezerwacji `mm-publish-dispatch-YYYY-MM-DD` przed prywatnym dispatch z datą. Środowisko ma jedną regułę main. Prywatne `MM_PUBLICATION_ENABLED` i `MM_EVENT_PRIMARY` kontrolują publikację zdarzeniową i harmonogram (10:47 i 19:47 UTC, w trybie primary tylko drugi). Ponowne sprawdzenie dnia, prób, audytów ≤48 h i walidacja przed R2. Prywatny ręczny preflight czyta dane bez publikacji. Publiczny ręczny test poświadczenia przy wyłączonym trybie zdarzeniowym wysyła żądanie z `publish=false` i nie został tu wykonany. GET pięciu zmiennych obu repo zwrócił 403, bieżące wartości niepotwierdzone.
- Offline Python 3.12.14 PASS 51/51 (panel auto/private, ABC stage1, split handoff/integration) i 26/26 (current cycle/freshness). Symulacja z atrapą GitHub, 64 konkurencyjne próby dwóch SHA, dokładnie 1 zgoda. Sprawdzono północ CET i utratę odpowiedzi po zapisie, 0 ponownych zgód dla tego dnia.
- **NO-GO dla automatycznego dispatch przed kontrolą budżetu.** Produkcyjny pin Odds `f9aa9434`, `oddspapi_collect.py`, 3 partie, limit min(200, plan−50). Log 150842940619 z 13.12 potwierdza licznik 29 przed i 4 rozliczane wywołania w tym runie. W serii ośmiu symulacji bez sieci wykryto błąd oszacowania. Przy poprawnym cache 196+4 przechodzi, 197+4 blokowane (przy planie 500 wymagana ręczna kontrola), bez cache 195+5 przechodzi, 196+5 blokowane. Plik zawierający dokładnie 100 wpisów może zostać zapisany, ale ponowne użycie wymaga >100. Samo istnienie pliku obniża `BILLABLE_RUN_MAX` do 4, mimo odświeżenia i 5 wywołań dla 9 grup. Przy 196 i aktualizowanym liczniku blokada po 4, przy symulowanym opóźnieniu licznika dopuszczone 5 (201), przy 195 i aktualnym liczniku 5 (200). Brak dowodu przekroczenia w produkcji. Przed aktywacją ujednolicić kryterium cache, rezerwować jego odświeżenie i uwzględniać lokalne zużycie od początku próby obok odczytu konta. Nie zwiększać limitu.

**Aktualizacja z 15.12.** Uruchomienie nr 52 `49456097204` to `schedule` na `078e04d`, próba 1. Utworzenie i start 04:34:34 CET (co najmniej 20 h 17 min 34 s od ostatniego możliwego slotu), start joba +3 s, zakończenie rezerwacji 04:35:18. Oba tagi dla 15.12 zgodne z tym SHA. Kolejka z 325 meczami w ZIP Odds identyczna z ABC i powiązana przez `SOURCE_CYCLE`. Plik `quota_and_scope.json` podaje plan 250, licznik 33 przed próbą i 4 rozliczane wywołania. To zapis historyczny. Dwa wywołania readiness pominięte. Prywatna publikacja `49492780910` z harmonogramu na `c0f1a0f`. Utrzymano 1/3 kompletnych cykli po przerwie. Przy prawidłowym GET o 08:43 CET kod #109 powinien rozpoznać dzisiejszy run. Brak danych z rzeczywistego Workera.

#### ABC Watchdog po #109 — testy offline PASS, NO-GO dla dispatch

- Drzewa `5ea50db` i merge `6c36d07` identyczne. Na `078e04d` kod i CI bez dalszych zmian. SHA-256 `worker.mjs` = `a0b4663e3b565eb206396cd288c43bdd05795166406095c26d7b717f8a1ac81b`. Node 24.19.0, `node --test ops/abc-watchdog/worker.test.mjs` 3/3 PASS. Wrangler 4.170.0 z `--dry-run --var ABC_WATCHDOG_MODE:observe` 5,81 KiB, gzip 2,30 KiB, bez wdrożenia. Niezależnie 4/4 zestawy PASS na źródle i 4/4 na pakiecie. Wywołano lokalnie handler `scheduled` z atrapami zegara i sieci. Sprawdzono zmianę czasu 2026/27, granicę +20 min i odmowę przy +20 min 1 ms również po GET. Dla workflow, listy i tagu w obu trybach 36 przypadków 403/429/307/503, zero ponowień i POST, brak treści odpowiedzi i testowego tokenu w logach.
- Symulacja 04–14.12 na podstawie 51 wpisów ABC z main. Odtworzono pierwsze 30 wyników dostępnych według `created_at` do każdego slotu, sprawdzono `updated_at` i zgodność YAML main dla 11 dat. Założono poprawne GET i brak rezerwacji przed pierwszym ABC danej doby. O 07:43 CET zawsze zero żądań. O 08:43 CET `existing_today_run` 04 i 11–13.12, `would_dispatch` 05–10 i 14.12 (7/11, w tym 5 późniejszych startów 05–09.12). To symulacja bez wpływu na dalszą historię. 13.12 faktyczny 403 zatrzymał już pierwszy GET. Jego przyczyna, wersja w Cloudflare i CPU pozostają niepotwierdzone.
- **Ryzyka.** Cron ABC 07:17 UTC przypada zimą 26 min przed kontrolą, latem 34 min po niej. Latem Watchdog mógłby regularnie wyprzedzać terminowy ABC. Odczyt GitHub dla main zwrócił `protected=false` i pustą listę reguł gałęzi. Test z zakomentowanym wywołaniem rezerwacji nadal zwracał `would_dispatch` (cztery sprawdzenia tekstu). Test z aktywnym wpisem 31 zwracał `would_dispatch` na pierwszej stronie i `existing_active_run` na pełnej liście. HTTP 404 dla tagu jest traktowane jako brak. Płatną próbę chroni atomowe utworzenie tagu w ABC. Przed dispatch rozstrzygnąć rolę letniego slotu, ochronę wersji main między odczytem a uruchomieniem, pełne wykrywanie aktywnych runów i uprawnienia do odczytu tagów. Worker sam nie odczytuje wartości bramki kolekcji ani budżetu.

**Procedura wdrożenia i odbioru (niewykonana)**

1. Sprawdzić konto, zapisać dotychczasowe ID wersji i konfigurację, tryb, włączone logi, [limit CPU i slotów](https://developers.cloudflare.com/workers/platform/limits/) (Free 10 ms/cron, 5 slotów na konto), pozostały budżet Actions i bieżące bramki obu repozytoriów. Zweryfikować kod ABC, datę przed pobraniem, rezerwacje forecast/odds i odmowę ponowienia oraz rzeczywisty twardy limit wywołań OddsPapi. Przy niezgodności zatrzymać wdrożenie. Pozostawić dispatch wyłączony także podczas odbioru.
2. Z czystego sprawdzonego `ops/abc-watchdog` po dry-run wdrożyć wyłącznie `multimodel-abc-watchdog` poleceniem `npx wrangler@4.170.0 deploy --config wrangler.toml --var ABC_WATCHDOG_MODE:observe`. Plik ma domyślnie `off`. Sprawdzić ID wdrożonej wersji, tryb, logi, brak tras HTTP, workers.dev, podglądów, R2 i kluczy dostawców. Każdą zmianę konfiguracyjną lub zmianę sekretu traktować jako nową wersję do sprawdzenia. Potwierdzić dokładnie dwa dotychczasowe crony `43 6 * * *` i `43 7 * * *` UTC.
3. Na naturalnych slotach zachować ID wersji, czas planowany i faktyczny, wynik, CPU względem limitu i potwierdzenie braku POST oraz błędów. Poza 08:43 Warszawa oczekiwane `outside_warsaw_window`, w oknie zgodność z historią i tagiem. Dla 403/429 odczytać `ABC_WATCHDOG_READ_FAILURE`, etap, HTTP i liczbowe nagłówki. Pozostały limit 0 przy 403/429 wskazuje limit podstawowy, 429 lub liczbowy Retry-After sugerują ograniczenie. Inny 403 pozostaje `forbidden_unknown`. Nie ponawiać.
4. Przed decyzją o dispatch, po osobnym zatwierdzeniu dostępu, potwierdzić w observe odczyty z osobnym sekretem `ABC_DISPATCH_TOKEN` ograniczonym do kb-score-model ([Contents read](https://docs.github.com/en/rest/git/refs#get-a-reference), [Actions read](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-workflow)). Zweryfikować także GET znanego istniejącego tagu (200) tym samym uprawnieniem. Sam log sukcesu nie potwierdza użycia tokenu. Dopiero po odbiorze i oddzielnej zgodzie rozważyć [Actions write](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event), bez Contents write ani sekretu wydawcy. Bez sztucznej próby. Przy przyszłym naturalnym `dispatch_accepted` wymagać zgodnego ABC na main z oczekiwanym dniem. Trzy kolejne pełne doby dokumentować od runów i pojedynczych rezerwacji po kursy, oba audyty, warunkową publikację i import PWA.
5. Przy `dispatch_unconfirmed` sprawdzić historię i tagi bez ponowienia. Przy regresji ustawić `off`, potwierdzić brak dalszych żądań i przywrócić poprzednią sprawdzoną wersję z trybem `off`. Przy pełnym wycofaniu wyłączyć tylko oba wyzwalacze Watchdoga i unieważnić jego osobny token. Zachować cron GitHub, rezerwacje i R2.

### #104 — powtórzenie Double Chance na zapisanych kursach

#### Audyt kroczący z 14.12 i kontrola zmiany próby

- Zweryfikowano head `1a3ef06` i bazę `0063c80` (drzewo identyczne z pinem audytu `72d9f32`). Lokalnie PASS 29+12+8 testów. `tools/dc_archive_review.py` ma na stałe 601 zestawów, źródło i czas z 04.12. Zastosowano osobny test offline z obiema wersjami `normalize_snapshot`, bez edycji narzędzia i źródeł. Przekierowanie ZIP z CLI zwróciło 403. Pobrano istniejące ZIP-y przez konektor GitHub i sprawdzono SHA-256 oraz CRC. W skrypcie kontrolnym poprawiono kolejność importu SSL przed odcięciem sieci (TypeError) i odrzucono wiersze z czasem po historycznym cutoffie zgodnie z regułą audytu.
- W pierwszym odczycie 14.12 wykorzystano **31/31** dostępnych `oddspapi-daily` do artefaktu `16644990138` włącznie, 30 plików `market_overlay.json` (brak w `14183989728`, pusty w `14260140043`). Zweryfikowano 303 skróty plików wejściowych i wyników z `AUDIT_INPUTS.json` audytu [49249269429](https://github.com/karolbarankiewicz1984-ui/kb-score-model/actions/runs/49249269429), ZIP `16732854450`, cutoff **14.12 09:02:31 UTC**. Odtworzono grupy z zapisanych cen i metadanych `collection.json`. Dla 1 801 pełnych trójek FT oraz osobno 1 614 p1 i 1 614 p2 stary benchmark sumuje się do 1, nowy do 2 (tolerancja 2e−8). Nowe P mieszczą się w [0,1] i odpowiadają `2 × (1/kurs) / Σ(1/kurs)`. Zero niespójnych rzeczywistych grup. Połówki poza oceną FT.
- 32 473 porównania, w tym 3 061 DC (837 pełnych trójek). Wszystkie porównania DC powiązane z ceną, ID meczu, czasem, bukmacherem, rynkiem i stroną źródłową, w tym 2X→X2. Pozostałe 29 412 bez korekty. Przed rozliczeniem usunięto z **próby badawczej** wszystkie trafienia MM-07 po ID i skrócie tożsamości fizycznej. Oba klucze zgodnie wskazały 103 mecze, 5 744 wiersze, w tym 685 DC. Pozostało 2 376 DC i 646 pełnych trójek. Żaden z 225 meczów rozliczonych w zapisanym raporcie nie pokrywa się z pierwszymi 324 ID. Rezerwacje nienaruszone.
- Pierwszy dopuszczalny kurs Superbet ≥1,20 dla meczu, rynku, linii i strony, prognoza i kurs przed kickoff. 390 unikalnych DC, 367 rozliczonych / 162 mecze, 23 bez rozliczenia (14 z błędem tożsamości, 9 bez potwierdzonego wyniku). Niezależnie potwierdzono 367/367 etykiet DC z goli gospodarzy i gości po dopasowaniu rozgrywek, kraju, drużyn, lokalnej daty i czasu publikacji wyniku. Te same ceny, prognozy `elo-and-dixon-min-consensus`, czasy, wybory i etykiety po obu stronach. Brier `(p−y)²` i Log Loss `−ln(p)` dla trafienia lub `−ln(1−p)` dla pudła policzono także w Decimal z precyzją 40 cyfr. Równe wagi pozycji.

| DC, 367 pozycji / 162 mecze | Brier przed | Brier po | Log Loss przed | Log Loss po |
|---|---:|---:|---:|---:|
| Sam model | 0,230812 | 0,230812 | 0,655235 | 0,655235 |
| Sam benchmark kursowy | 0,325717 | 0,226899 | 0,856118 | 0,646961 |
| Mieszanka 50/50 | 0,252550 | 0,227985 | 0,699558 | 0,649259 |

- Różnice mieszanki po minus przed z wartości niezaokrąglonych wynoszą −0,024565 i −0,050299. Sparowany bootstrap 10 000 losowań całych meczów ze zwracaniem (seed 20261214) dał opisowe przedziały 95% odpowiednio [−0,031821, −0,017219] i [−0,066803, −0,033603]. ROI symulowane DC pozostało −6,9482%. Filtr zgodności ±10 pp zmienia zbiór z 2 pozycji / 2 meczów na 330 / 160. **Zero wspólnych pozycji** uniemożliwia porównanie sparowane filtra.
- **Czy 50/50 po korekcie daje przewagę?** Przy tym samym losowaniu meczów skorygowana mieszanka względem samego modelu ma ΔBrier −0,002828 [−0,005780, +0,000196] i ΔLog Loss −0,005976 [−0,012449, +0,000621]. Względem samego skorygowanego benchmarku ma odpowiednio +0,001086 [−0,001963, +0,004010] i +0,002298 [−0,004531, +0,008852]. Wszystkie cztery przedziały obejmują zero. Wynik nie potwierdza przewagi mieszanki nad żadnym składnikiem.
- Po wyłączeniu MM-07 we wszystkich rynkach pozostało 23 665 zapisów kwalifikowanych, 4 771 unikalnych, 146 nierozliczonych i **4 625 rozliczonych / 225 meczów**. Bazowe podsumowanie, tabele rynków, pasma prawdopodobieństw oraz rozliczone ID identyczne z raportem GitHub. Odrębne przeliczenie silnikiem kandydata i podmiana wyłącznie benchmarku w rekordach bazowych dały identyczne 4771/4771 rekordów. Wszystkie 4258 rozliczonych pozycji poza DC pozostały identyczne. Na tych samych etykietach model 0,206991 / 0,601559 bez zmian, benchmark 0,214222 / 0,616058 → 0,206381 / 0,599461, mieszanka 0,207739 / 0,602304 → 0,205790 / 0,598313. SHA-256 wspólnych 367 rozliczonych wierszy DC bez `p_market` to `6668a156e2ef26cacbcbc8148d4c8796bf6b423ecb3e6586127268a5f3621963` (rekordy `unique` sortowane po `json.dumps(key)`, JSON UTF-8 z sortowaniem pól i bez odstępów).
- Osobno sprawdzono wpływ zmiany populacji na źródłach tego samego rodzaju co 04.12. Na ówczesnym `split-audit-output` `16645110320` (12.12 23:22:03 UTC) niezależne dopasowanie dało 378 DC / 166. Brier i Log Loss przed → po dla modelu 0,230110 / 0,653674 bez zmian, benchmarku 0,325125 / 0,854646 → 0,225913 / 0,644814, mieszanki 0,251946 / 0,698246 → 0,227141 / 0,647414. Wszystkie 255 pozycji / 111 meczów z próby `15816509777` (04.12 07:01:42 UTC) pozostało identycznych, model 0,217391 / 0,625670. Doszły 123 pozycje / 55 meczów z wynikiem modelu 0,256480 / 0,711733. Późniejszy audyt OddsPapi obejmuje 367 z 378, bez zmian na części wspólnej. Brakujące 11 z 4 meczów to Ekstraklasa poza listą lig w `public_results.LEAGUES` mimo poprawnego importu 88/88 źródeł. Z 255 dawnych pozycji audyt OddsPapi zachował 253 i dodał 114. Nie łączono wyników między źródłami ani cutoffami.
- **GO badawcze** dla korekty benchmarku przy założeniu proporcjonalnej marży. Cała poprawa obu miar mieszanki na wspólnej próbie wynika ze zmiany benchmarku. Różnice jakości samego modelu między datami wynikają ze składu próby. **NO-GO** dla scalenia i zmiany produkcyjnej matematyki bez odrębnego odbioru. Analiza retrospektywna nie uzasadnia strojenia, kalibracji, TOP ani wniosków o przewadze rynkowej.

#### Ostatni dostępny zestaw z 15.12 — 32 archiwa, 387 rozliczeń DC

Po nowym, planowym cyklu sprawdzono ponownie 32/32 ZIP-y i 31 plików porównań. Do poprzedniej próby doszedł wyłącznie `16841715716` (SHA-256 `ef984829cdffb355ffbdca2a187cb272ffd5fc2773b846cea51a776ce685e916`). W 32 archiwach znormalizowano 1860 pełnych trójek FT i po 1673 w każdej połowie. Z 33 637 porównań 3205 to DC, w tym 876 pełnych trójek. Zastosowano wykluczenia według 386 ID i 386 kluczy fizycznych, potwierdzone niezależnie z trzech dowodów. Wyłączono 6908 pozycji ze 113 meczów (829 DC), w tym wszystkie 1164 pozycje z 15.12 (144 DC). Po obu stronach eksperymentu 30 wcześniejszych oczyszczonych plików pozostało identycznych bajtowo, w nowym 0 pozycji. Do badania pozostało 26 729 porównań, w tym 2376 DC i 646 pełnych trójek.

W osobnym przeliczeniu z najnowszym źródłem wyników split `16841137477` (15.12 03:46:42 UTC) ograniczono etykiety do meczów sprzed 12.12, zgodnie z datami niezastrzeżonej próby. Silnik i niezależna weryfikacja goli zgadzają się dla wszystkich 387 pozycji DC z 169 meczów. Trzy z 390 pozostały bez potwierdzonego wyniku. Na 4771 unikalnych kluczach przed/po identyczne wszystkie pola poza benchmarkiem DC. SHA-256 części stałej 387 wierszy rozliczonych DC `6ae254a2e44c58ce917f912271c669886f5e54db11f8dc5ab7db9794605da565`. Łącznie 4757 rozliczonych pozycji na 232 meczach i 14 nierozliczonych. Wszystkie 4370 rozliczeń poza DC bez zmian.

| Miara i próba | Brier przed | Brier po | Log Loss przed | Log Loss po |
|---|---:|---:|---:|---:|
| DC, model | 0,229748 | 0,229748 | 0,652928 | 0,652928 |
| DC, benchmark | 0,325001 | 0,225297 | 0,854254 | 0,643437 |
| DC, 50/50 | 0,251696 | 0,226645 | 0,697710 | 0,646356 |
| Wszystkie, model | 0,207500 | 0,207500 | 0,602856 | 0,602856 |
| Wszystkie, benchmark | 0,214953 | 0,206842 | 0,617668 | 0,600518 |
| Wszystkie, 50/50 | 0,208309 | 0,206271 | 0,603654 | 0,599476 |

- Dla DC różnice 50/50 po minus przed wynoszą −0,025051 [−0,032105, −0,017930] i −0,051354 [−0,067396, −0,035038] przy tej samej metodzie bootstrapu. ROI symulowane −7,1499% w obu wersjach. Filtr zgodności 2/2 → 347/167, wspólnych pozycji 0. Różnice skorygowanej mieszanki wobec modelu −0,003102 [−0,006038, −0,000169] i −0,006572 [−0,012985, −0,000153], wobec skorygowanego benchmarku +0,001348 [−0,001645, +0,004268] i +0,002918 [−0,003819, +0,009417]. Wynik wobec modelu zależy od próby. To porównanie eksploracyjne bez korekty wielokrotnych testów.
- Wszystkie 367 wierszy DC z audytu kroczącego z 14.12 pozostało identycznych w najnowszej próbie przed korektą. Dodatkowe 20 obejmuje 11 z Ekstraklasy oraz po 3 z La Liga, League One i Championship. Względem 04.12 zachowano 255/255 pozycji z identycznymi danymi. Dla 132 dodanych pozycji z 58 meczów model ma 0,253618 / 0,705585. Zmiana liczebności wynika z dostępności etykiet. **GO dla korekty w badaniu, NO-GO dla promocji do produkcji.**

### MM-07 — weryfikacja dwóch dowodów i aktualizacja po trzecim

#### Stan z 13.12 — 324 rezerwacje

**GO dla ewidencji, NO-GO dla walidacji, kalibracji, Quality Score i TOP.** Rejestracja `9bc8cb4` z 04.12 15:59:28 UTC poprzedza granicę 05.12 00:00 Warszawy. W odczycie z 14.12 wśród 11 wykonań `mm-split-audit.yml` na main było 9 od tej granicy. Pełne listy ich artefaktów zawierają dokładnie 2 dowody. Sprawdzono również kroki kolektora i uploadu (oba `continue-on-error`) w jobach 150413362506 i 150842940222. Źródła i kolektory w próbie 1, sukces. Wszystkie czasy tabeli dotyczą **12.12 UTC**, druga obserwacja przypada w Warszawie 13.12.

| ABC → kolektor | Commit freeze / ZIP dowodu | Freeze → odbiór → utworzenie ZIP przez GitHub | Kolejka − brak prognozy − znane wcześniej | Najkrótszy odstęp ZIP–planowany start |
|---|---|---|---|---|
| 48905881141 → 48907280974 | `fe481e2` / 16586947375 | 00:31:30.249611 → 00:39:27.248458 → 00:39:29 | 417 − 191 − 3 = 223 | 4 h 20 min 31 s |
| 49037950274 → 49039714376 | `36c390e` / 16643499392 | 23:09:44.956113 → 23:22:39.977946 → 23:22:41 | 393 − 171 − 3 = 219 | 7 min 19 s |

- SHA-256 ZIP w kolejności tabeli `f71fae08c74ab07007441b680285a0b226c55f948cbe6647f9c5512c751dd712`, `42276c9f52fa2c6e42347f3594800299911d0a6f3103c710c9c6b5a1e051690c`. CRC, rozmiary, digest GitHub, kompletność i źródłowe run/attempt, rodzic i cztery dodane pliki każdego freeze, sumy z handoff 16586418435 / 16644074557, bajty prognoz 16586873706 / 16644890609 i treść obu dowodów PASS. Niezależne przeliczenie z Git oraz kontrolne odtworzenie treści JSON z oryginalnym czasem odbioru dały te same dane i bajty JSON. Bez dopisywania dowodów.
- **223 + 219 − 118 = 324** różnych ID i 324 klucze fizyczne, 27 lig. Wszystkie powtórki zachowują tożsamość, kickoff i prognozy poza czasem freeze. Obowiązuje pierwszy odbiór całego meczu, 101 nowych w drugim. Kwarantanna 0, spóźnione ZIP 0 względem harmonogramu. Faktyczny start wymaga osobnego źródła. Według dat planowanych w Warszawie 199 meczów przypada na 12–14.12 i 125 na 15–19.12. To podział kalendarzowy, bez weryfikacji wyników. SHA-256 listy ID (`digest(sorted(ids))`) `76e22d358cae02cd59b8ee8d8e54108eed5275e08f4eabc5e4d3c3ff228d832c`. Brak przecięcia z 2165 ID i 2126 kluczami fizycznymi z 57 kolejek `bc77240`. Dla 89 historycznych ID brak pełnego klucza we wszystkich ich wystąpieniach, więc pozostaje ryzyko zmiany ID. Surowa kontrola kraju wykazała 69 różnic, wszystkie wyjaśniają aliasy z `competition_identity.py` (GER/DEU, NED/NLD, GRE/GRC, POR/PRT, SUI/CHE). Liga i ID obu drużyn zgodne.
- Dodatkowa kontrola sześciu zamrożeń 05–11.12 przed pierwszym dowodem wykazała wcześniejsze prognozy dla **209/324**. 115 bez takiego śladu. To ryzyko wcześniejszego wykorzystania, samo wystąpienie nie przesądza o ujawnieniu wyników. Cztery ID zmieniły planowaną godzinę. W trzech przypadkach wcześniejsze miejsca w drabince zastąpiono ustalonymi drużynami. Wczesne wpisy z nieustalonym uczestnikiem nie miały prognoz 1X2. W czwartym przypadku nastąpiła zmiana z 15:00 → 17:30 UTC 14.12. Zweryfikować niezależnie przed użyciem i sprawdzić wcześniejsze ekspozycje, bez cofania freeze lub zastępowania prognoz.
- Sprawdzono wszystkie 16 044 wiersze z powtórkami (powiązanie, chronologia, unikatowość, skończone p w [0,1], sumy 1X2 i dopełnienia). Po deduplikacji 648 prognoz Elo/Dixon–Coles, 9384 rynkowych, 1944 SHADOW. Rynki bramkowe, BTTS i handicap dla 324, rożne, kartki i faule dla 256 (68 razy `insufficient_verified_history` na każdy z tych rynków). XGBoost 0, jawny `model_not_trained_or_adapter_not_ready`. Dla 324 meczów `context_sufficient=false`, brak dowodu kompletności cech przed freeze i dostępności etykiet treningowych, score null. SHADOW nie poświadcza ceny.
- Odtworzenie filtra `aff5610` z samych zarezerwowanych p zgadza się z 4426 i 4320 kandydatami w ZIP ABC. Z pierwszych odbiorów zostały 6463 pozycje (A/B/C po 2976/2094/1393). Liczby różnych meczów A/B/C przed rozliczeniem wynoszą dla 1X2 10/7/2, Double Chance 293/182/48, bramek 324/324/324, rożnych 256/256/253, kartek 256/158/103, fauli 256/235/156. Progów 20 dla diagnostyki i 100 dla przeglądu nie wolno oceniać na podstawie sumy wierszy.
- **Embargo 48 h nieudowodnione.** W obu zestawach wejściowych ostatnia data meczu treningowego to 09.12. Wszystkie `published_at_utc` zarejestrowano podczas bieżącego pobrania (12.12 UTC 00:28:10–00:31:29 i 23:05:01–23:09:43). Test na tych znacznikach daje 0/43 392 wyników i 0/26 218 statystyk z odstępem ≥48 h na cykl. To czas obserwacji, wcześniejsza dostępność może mieć odrębny dowód.
- W pięciu zweryfikowanych archiwach 05–09.12 (15942058088, 15998466108, 16103948011, 16208003972, 16342916354) porównanie SHA-256 rekordów z pominięciem wyłącznie `published_at_utc` potwierdza 43 354 i 26 180 wcześniejszych odpowiedników. W obu zbiorach brakuje tych samych 38 meczów (liga, strony, data), w pięciu ligach (Championship, National League, Serie B, La Liga 2, La Liga). Liczebności ligowe odpowiadają `training_matches` w 324/324 pierwszych prognozach Elo. 71 rezerwacji dotyczy czterech z tych lig (National League 0), w 52 z nich występuje co najmniej jedna z tych samych drużyn w tej samej lidze. W archiwum rolling z 10.12 (16384108698) nie ma surowych tabel do takiej weryfikacji. Komplet odnaleziony 11.12 w 16470794595 daje co najwyżej 47 h 03 min 27 s do drugiego freeze. Nie zwalniać pozostałych 253 bez dowodu rzeczywiście użytych wierszy i pełnej kontroli pochodzenia.
- **Kontrola danych faktycznie dostępnych dla modelu.** Na kodzie `aff56108` funkcja `eligible_history` dopuszcza 43 392 wyniki przy każdym oryginalnym zamrożeniu, a z granicą przesuniętą wstecz o 48 h w analizie diagnostycznej dopuszcza 0. Wśród 38 niepotwierdzonych meczów 16 ma `completed_at_utc` z 11.12, później niż obie granice embargo (10.12 00:31:30 i 23:09:44 UTC). Źródło stosuje konserwatywne znaczniki zakończenia. Rzeczywista godzina zakończenia wymaga osobnego potwierdzenia. Odtworzono dobór próbek ligowych oraz ich liczebności dla gospodarzy i gości w `event_markets`. Zgodność z zamrożonymi licznikami dla bramek 324/324, dla rożnych, kartek i fauli po 256/256. W każdym z tych rynków **58 meczów** (34 + 24 pierwsze odbiory) korzysta z prób ligowych zawierających tak późne wpisy. To część 71 opisanych wyżej. Sam brak tej rozbieżności nie wystarcza do zakwalifikowania reszty.
- Testy `test_multimodel_quality_holdout.py` 8/8 PASS. Na kopiach rzeczywistych danych potwierdzono niezmienność liczby przy odwróceniu i powtórzeniu wejścia, blokadę niezgodnego SHA, próby, kolektora, odwróconej chronologii i konfliktu źródła, kwarantannę aliasu/rozbieżnego p w tym samym czasie, odrzucenie publikacji równej kickoff i test 48 h dokładnie / o 1 µs za krótko / przecięcie treningu. Samo `progress()` zakłada zweryfikowane wejście, zmieniona treść bez ponownego sprawdzenia skrótu zostałaby policzona. Obowiązkowo sprawdzać ZIP, SHA i Git przed rozliczeniem.

#### MM-07 — aktualizacja z 15.12 po odtworzeniu stanu 324/2

- Względem pierwszego odczytu doszedł jeden kolektor, run 49457731380, job 152246858085, źródło 49456097204, obie próby 1. Sprawdzono artefakty 16841041112, 16841655607 i 16841061470 (SHA-256 dowodu `1578d85feeb7a8116c3c5fe1fc4564490557ab070502ff3f67a68f669c0fda31`), rodzica `36c390e`, cztery pliki Git z `88deac5`, ich zgodność z prognozą i sumami kontrolnymi oraz 7158 wierszy. Odtworzony JSON dowodu zgodny bajtowo. Dnia 15.12 UTC zamrożenie 03:38:26.915518, odbiór 03:47:17.860837, utworzenie ZIP 03:47:18, najkrótszy odstęp do zaplanowanego startu 15 h 57 min 42 s. Dowód wygasa 15.03.2027 o 03:46:48 UTC.
- Z 325 meczów 137 bez zamrożonej prognozy i 1 znany wcześniej. **324 + 187 − 125 = 386 meczów w 3 dowodach**, 62 nowe. Dla 103 z 125 powtórzeń zmieniło się co najmniej jedno prawdopodobieństwo w każdej z trzech sekcji. Zachowano pierwszy odebrany komplet całego meczu. Odwrócenie kolejności wejść daje te same liczniki. Kwarantanna, spóźnienia względem harmonogramu i niezależna walidacja po 0. Po deduplikacji 14 412 wierszy, bramki, BTTS i handicap dla 386 meczów, rożne, kartki i faule dla 311. SHA-256 listy ID `0e770110baf7aa24258807f4ce2d8ca4608879c3cc24978f3e94924011ca136d`. Wynik lokalny bez odczytu R2. **NO-GO dla walidacji** pozostaje w mocy. Do wykluczeń badawczych stosować pełną pulę 386 i jej aliasy.

#### Plan jednokrotnego rozliczenia bez wycieku

1. Zachować prywatnie niezmienne ZIP, metadane API, SHA, piny, wejścia historyczne, blokady oraz manifest pierwszych odbiorów przed wygaśnięciem. Pierwsze dwa dowody wygasają 12.03.2027 o 00:38:50 i 23:22:10 UTC, pierwszy z porównanych starszych handoff wygasa już 04.01.2027 o 16:35:20 UTC, a prognozy i handoff z badanych cykli 11.01.2027. Licznik ma okno 100 runów / 90 dni. Nie odtwarzać braków wstecz.
2. Przed dostępem do wyników odseparować całe mecze z aliasami we wszystkich modelach, cenach i rynkach od treningu, strojenia, wyboru hipotez oraz raportów dostępnych osobom projektującym eksperyment. Sprawdzić ekspozycję w audytach cyklicznych. Zamrozić listy i SHA wejść, wersje cech, filtrów, modelu, kalibratora i baseline, granice czasowe, kryteria braków, wykluczeń, miary i decyzje. Przypisać całe dni chronologicznie do rozłącznych zbiorów treningu, doboru oraz końcowej oceny, z embargo między zbiorami. Wymagać udowodnionego braku przecięcia i ostatniego użytego wyniku opublikowanego ≥48 h przed właściwym freeze. Przy nieudokumentowanej niezależności obecna pula pozostaje diagnostyczna. Do potwierdzenia nowych hipotez zarejestrować nową, przyszłą próbę w normalnych cyklach.
3. Niezależny rozliczający po zamknięciu próby łączy dokładnie jedno źródło finału z właściwym spotkaniem i statystyką według jawnej jednostki, linii i okresu. Sprawdza faktyczny start po dowodzie, koniec, publikację i cutoff. Niepewne tożsamości, przekładki, braki, korekty i konflikty do osobnej ewidencji, bez zamiany na porażki lub wybierania późniejszego p.
4. Jedno odślepienie po podpisaniu manifestu prognoz i osobnego manifestu źródeł wyników. Brier i Log Loss na tych samych kluczach z zamrożonym baseline, liczebność i braki per rynek, przedziały z losowania całych meczów i stabilność po czasie/ligach. Po wglądzie kolejne strojenie wymaga nowej próby. Zapisywać wersje rozliczeń oddzielnie od prognoz, z kluczem obejmującym mecz, pierwsze zamrożenie, wariant, rynek, okres, linię i stronę. Powtórzenie nie powiększa próby, rozbieżność trafia do kwarantanny. Bez zmian wag lub automatycznej promocji. W tej kontroli nie dołączano wyników holdoutu ani nie obliczano jakości na żadnym z 386 meczów.

### Zakres wykonania i decyzja końcowa

W repozytoriach zmieniono wyłącznie ten rejestr. Sprawdzono 46 plików workflow na main. Żadna z 22 reguł push nie obejmuje tej zmiany dokumentacji na main. W narzędziach lokalnych poprawiono także brakujące ścieżki do kopii wejść 15.12 i powtórzono kontrolę po sprawdzeniu skrótów. Po przerwie w sesji zachowano dwa ukończone odtworzenia i wykonano dwie brakujące próby. Dane cyklu z 15.12 pochodzą z harmonogramu projektu. W ramach tej kontroli nie uruchomiono żadnego workflow, nie wykonano płatnych zapytań, nie zmieniono rezerwacji, budżetu, kluczy, trybu Watchdoga, produkcyjnej matematyki, kalibracji ani TOP. Bez kontaktu z produkcyjnym R2, bez scalania #108, #104 lub prywatnego #5 i bez zmiany pinów.

## 15.12.2026 — P0 realizacja punktów 1–4 po niezależnej weryfikacji Codex

- **1. OddsPapi hard quota.** Na dokładnym produkcyjnym silniku f9aa94343efff7911fddcf5957b31884e150fc31 przygotowano branch fix/oddspapi-hard-quota-20261215, commit b8b26bbddeb1e9e8f8c3a31dce205fe723c48d46. Wspólne kryterium poprawnego cache dla odczytu i zapisu (>=100 pozycji soccer z marketId), niepoprawny cache oznacza pełną rezerwację odświeżenia. Przed każdym billable call sprawdzenie konta, tożsamości/limitu subskrypcji i lokalnego górnego licznika max(dotychczasowe lokalne oszacowanie, odczyt konta), inkrementacja przed wysłaniem, twardy limit runu oraz min(plan−50,200). Brak ponowień, niezmienione ceny, normalizacja DC, modele i rezerwacje. Symulacje pełnego collect: cache 100 przy 196 dopuszcza 4, 197 blokuje przed płatnym wywołaniem; cache 99/brak przy 195 dopuszcza 5, 196 blokuje. Stale counter, wzrost i cofnięcie licznika, timeout, zmiana subskrypcji i granice 99/100/101 PASS; CI 49520952689 job 152460026033 32/32 PASS. To zabezpieczenie lokalnej próby, nie atomowa kontrola innych konsumentów tego samego konta; nie można poświadczyć niezgłoszonych równoległych zapytań lub opóźnionego licznika sprzed rozpoczęcia próby. Nie zwiększano planu/limitu. Odczyt workflow kolekcji: tylko oddspapi-daily.yml w sprawdzonych workflow ma ODDSPAPI_API_KEY/collector. PR #111 head 952fc850ad42bffb56fd0e8d159ad0212c566c46 zmienia wyłącznie pin na b8b26bbd; CI 49521855365 i 49521855378 SUCCESS. Test 49521855376 jeszcze trwał przy scaleniu; jego workflow checkoutuje niezależny kod codex/multimodel-v2 i stałe archiwa 19.11, nie wykonuje zmienionego kolektora/pinu. Ten sam test w #110 49521428382 PASS. Przed merge brak aktywnej płatnej kolekcji w widocznej historii. #111 scalono 4ab62dab75d65c7bcd6504c2f9c5001199efc6e2, odczyt main potwierdza dokładny pin. GO dla wydania kodu, odbiór naturalnego cyklu nadal otwarty. Workflow nie ma push triggera, nie wykonano dispatch.
- **2. R2.** Publiczny #108 dopracowany w 0b571131fbb538e2146e863e5000ff2a034246af i dc82ecdc03df6d75063529f0dbb41a461baa02e3. compare najpierw porównuje niezmienne pola manifestu i pełne pochodzenie przy równych cutoffach, nawet przy identycznych plikach. Wyjątek tylko dla kanonicznego AUDIT z rzeczywiście późniejszym as_of_utc, nie dalej niż czas kontroli, dowody <=as_of, ścisły deskryptor sha256/bytes, weryfikacja raportu i wszystkie inne pola identyczne. Dodatkowo odrzucenie przyszłego czasu MM-07 we wszystkich kandydatach, także przy braku poprzedniego pakietu; porównywane pakiety logują w prywatnym jobie SHA256 ZIP, plików i niezmiennego manifestu, kategorie różnic, przy pozytywnym powtórzeniu SHA256 znormalizowanego AUDIT. Zero surowych rekordów w logu, brak zmiany polityki świeżości/ETag. Regresje obejmują mutacje pochodzenia bez zmiany plików, przyszłość, odwróconą chronologię, formatowanie, deskryptor, realną zmianę treści. CI finalnego head 49521757043 i 49521756918 SUCCESS. Prywatny PR #5 head 9807ece2ef60689d3dbe5286086e520de5eacd11: dokładnie pięć pinów w trzech workflow, szablon zgodny, CI 49521808307 job 152463003935 SUCCESS. Dodano read-only CI 49521757010, dwie rekonstrukcje z dokładnych czterech źródeł na dzień 12 i 13.12, niezależna weryfikacja MM-06 i powtórzenie przy historycznych czasach obserwacji w atrapach magazynu; brak provider/R2, nie archiwizować ZIP. Przy tym wpisie oba joby w toku, #108/#5 pozostają open, NO-GO dla scalenia do odczytu pełnego wyniku. Codex potwierdził wcześniej rekonstrukcje na starym kandydacie, oryginały historyczne nie istnieją.
- **3. Watchdog.** Publiczny PR #110 head 39abd881e1960397a382053fd4c8646d63546f28: stały slot 07:43 UTC, czyli 08:43 CET/09:43 CEST, 26 min po obecnym cron 07:17 UTC; 06:43 UTC pozostaje no-op, bez zmiany istniejących triggerów. Odczyt SHA main i sprawdzenie dokładnych blobów workflow e7e7a744e3e51991c49fff70d0be02ba312a0c20, rezerwacji i helpera zamiast heurystyki tekstowej. Pełne stronicowanie do 500 runów (niespójność, limit lub duplikat fail-closed), blokada dowolnego aktywnego/dzisiejszego runu/rezerwacji, opcjonalny uwierzytelniony observe, bez POST. Dispatch dodatkowo wymaga ABC_DISPATCH_ARMED=true, tokenu, potwierdzonego odczytu znanego istniejącego tagu, main protected=true i ponownej kontroli SHA; expected_main_sha w ABC odrzuca zmianę rewizji przed przygotowaniem, wcześniejsze zabezpieczenia bez zmian. Zmiana któregokolwiek reviewed blob wymaga nowego przeglądu Workera. CI 49521428485 job 152461671144 5/5 zestawów, 49521428412, 49521428330 i 49521428382 SUCCESS. Scalono #110 na dokładnym head, merge da2fc00c8584d8eab94d6e1f906fb116ddc75a18; odczyt main potwierdza zgodny blob workflow i worker 623a21710e902b87a56090c8c9c5cf4e9ba33082. Użytkownik wcześniej preferował minimalną ochronę prywatnej aplikacji; NIE zmieniono branch protection (GET protected=false), nie aktywowano dispatch, nie zmieniono Cloudflare. Przyjęto fail-closed gate jako decyzję bezpieczeństwa przed automatycznym wydawaniem środków; bez osobnej zgody na ochronę i arming pozostaje observe. Brak bezpośredniego dostępu do wdrożeń/logów/CPU Cloudflare. Użytkownik może wdrożyć przetestowany worker.mjs wyłącznie observe, bez tokenu, bez aktywacji; odczyt aktywnej wersji, naturalnego slotu i CPU wymagany. 
- **4. Wydanie i odbiór.** Kolektor w main i zabezpieczenie ABC/Watchdog w repo wdrożone na poziomie kodu; R2 public/private kandydujące do odbioru CI, Cloudflare observe do wdrożenia przez operatora. Brak nowych paid dispatch, zmian limitów, matematyki, kalibracji/TOP, historycznych danych, rezerwacji, bezpośredniego zapisu produkcyjnego R2. Odbiór produkcyjny (trzy kompletne naturalne cykle, świeże kursy, pakiet, odczyt PWA i CPU/logi Workera) nadal otwarty. #104 pozostaje niescalony. Nie liczyć CI jako potwierdzenia produkcyjnego.

- Aktualizacja końcowa kontroli: także 49521855376 (SHADOW real-archive) zakończony SUCCESS, komplet CI #111 PASS. Historyczny replay 49521757010: oba joby 152462820817 i 152462821703 nadal in_progress w ostatnim odczycie; nie zaliczono ich ani nie scalono #108/#5. Do odbioru Cloudflare wdrożyć wyłącznie observe z kodu merge #110, bez zmian tokenów lub ochrony main; nie aktywować dispatch.

### 15.12.2026 — odbiór historyczny R2 i aktywacja pinu

- CI 49521757010 na dc82ecdc03df6d75063529f0dbb41a461baa02e3: oba joby SUCCESS. 152462820817 (12.12): MM06_HISTORICAL_REPEAT_PASS, 223 rezerwacje, put_count=0, znormalizowany AUDIT SHA256 8c6b0d5a6d223704c23053efcec8d6806080c6d7b6de7bb1a1e6cef95dd97a2d, report 195a9ed90c1985352a974c21e28e8eaed07af8ab70c42cb5f0a73f02713190ed. 152462821703 (13.12): 324 rezerwacje, put_count=0, AUDIT SHA256 29fd1ba3f9367bbe58c064f09146f4bb104f23e02fdf00dc1531f8f03afbf6e4, report 2bc5ca65cf4ca473e2488e27654045db7ff77eca078986cfd62faad5008fff79. Oba skróty znormalizowanych audytów i raportów identyczne z niezależnym odtworzeniem Codex. Oryginalne ZIP nadal niedostępne; nie twierdzić, że udowodniono każdy bajt oryginałów. Wszystkie trzy CI publiczne oraz prywatny 49521808307 SUCCESS; sprawdzono rozłączne zakresy main i #108, REST mergeable=true/clean. Zgodnie z poleceniem zamknięcia punktów 1–4 scalono publiczny #108 na dokładnym head, merge 06371be76d2db97abfc26a48f9c9b520eadf3e35. Zweryfikowano blob panel_publish.py na main. Prywatna kolejka bez aktywnych runów przed merge; #5 scalono na 9807ece2ef60689d3dbe5286086e520de5eacd11, merge ea0715e93231e009af2749af41389b51e6eb8020. Drzewo prywatne identyczne z testowanym head; szablon i pin dc82ecdc zgodne. GO dla kontrolowanego wydania na kolejny naturalny cykl, nie dla pełnego odbioru produkcyjnego. Nie wykonano dispatch ani PUT R2. Następne: potwierdzić logi nowego kolektora i wydawcy, wdrożyć #110 w Cloudflare wyłącznie observe (operator), potwierdzić CPU/wersję i warunki dispatch, trzy kolejne kompletne cykle. Kalibracja, TOP i #104 bez zmian.
