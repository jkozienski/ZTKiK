# Lab 4 — Modelowanie bezpieczeństwa sieci przedsiębiorstwa

## Cel i modelowany system

Projekt bada, jak koszt zabezpieczenia, koszt ataku, wartość zasobu, potencjalny zysk atakującego i prawdopodobieństwo powodzenia ataku wpływają na strategie i oczekiwane wypłaty obu graczy. Chronionym zasobem jest jeden serwer z poufnymi danymi w niewielkiej sieci przedsiębiorstwa. **Obrońca (Leader)** to administrator tej sieci. **Atakujący (Follower)** to cyberprzestępca, który wybiera strategię po zaobserwowaniu bieżącego zabezpieczenia.

Gra jest dwuosobowa, niekooperacyjna i ma sumę niezerową. Obaj gracze maksymalizują własną oczekiwaną wypłatę. Każdy wybiera dokładnie jedną z pięciu strategii czystych. Symulacja obejmuje wyłącznie obliczenia matematyczne.

Funkcje wypłat, algorytm i zakres analizy opierają się na rozdziałach 3–8 instrukcji laboratoryjnej. [Lab 4.pdf](Lab%204.pdf)

Artykuł Jakóbik, Palmieriego i Kołodziej omawia role lidera i podążającego w grach bezpieczeństwa Stackelberga. Artykuł Gazy i Jakóbik przedstawia w tym kontekście gry epistemiczne z przekonaniami warunkowymi. Oba dodatki stanowią kontekst teoretyczny. [Dodatek 1](gra%20stackelberga_dodatek_1.pdf) · [Dodatek 2](gra%20stackelberga_dodatek_2.pdf)

## Strategie i przedziały kosztów

Koszty i prawdopodobieństwa są **hipotetycznymi założeniami symulacji**. Ich podstawą jest jakościowa ocena zależności między zagrożeniami a zabezpieczeniami. Koszty, wartości i wypłaty mają wspólną jednostkę umowną, punkt.

| ID | Strategia ataku | Koszt [pkt] | Uzasadnienie |
|---|---|---:|---|
| A1 | Brute force | 5–15 | Automatyzacja prób uwierzytelniania obniża przyjęty koszt. |
| A2 | ARP spoofing / MITM | 10–25 | Koszt uwzględnia potrzebę dostępu do odpowiedniego segmentu sieci lokalnej. |
| A3 | Denial of Service (DoS) | 15–30 | Koszt zależy od zasobów potrzebnych do generowania obciążenia. |
| A4 | Wykorzystanie podatności oprogramowania (Exploit) | 25–45 | Koszt uwzględnia nakład związany z rozpoznaniem i wykorzystaniem podatności. |
| A5 | Ransomware | 35–60 | Przedział uwzględnia większy nakład przygotowania, uzyskania dostępu i działań po uzyskaniu dostępu. |

| ID | Strategia obrony | Koszt [pkt] | Uzasadnienie |
|---|---|---:|---|
| D1 | Firewall i filtrowanie ruchu | 10–20 | Konfiguracja i utrzymanie reguł filtrowania. |
| D2 | Segmentacja sieci VLAN + ACL | 20–35 | Projekt segmentacji, konfiguracja urządzeń i utrzymanie list kontroli dostępu. |
| D3 | Hardening i aktualizacje systemu | 15–30 | Aktualizacje, bezpieczna konfiguracja, ograniczenie uprawnień i wyłączanie zbędnych usług. |
| D4 | Suricata w trybie IPS | 30–50 | Wdrożenie, utrzymanie reguł i nadzór nad ruchem. Tryb IPS umożliwia aktywne blokowanie określonych zagrożeń. |
| D5 | Uwierzytelnianie wieloskładnikowe (MFA) | 15–25 | Wdrożenie i utrzymanie dodatkowych mechanizmów uwierzytelniania. |

Wartość serwera dla obrońcy (`Val`) mieści się w przedziale **100–200 pkt**, a potencjalny zysk atakującego z sukcesu (`Gain`) w przedziale **80–150 pkt**. Te przedziały zapewniają dodatnią wartość zasobu i zysku oraz wyrażają ich umowną skalę względem kosztów. Obie wartości są wspólne dla wszystkich strategii w danym eksperymencie.

## Prawdopodobieństwa sukcesu ataku

| Poziom | Skuteczność zabezpieczenia | Przedział P |
|---|---|---:|
| L1 | Bardzo skuteczne | 0,05–0,20 |
| L2 | Skuteczne | 0,20–0,40 |
| L3 | Umiarkowanie skuteczne | 0,40–0,60 |
| L4 | Mało skuteczne | 0,60–0,80 |
| L5 | Bardzo mało skuteczne | 0,80–0,95 |

Im niższe `P[i, j]`, tym skuteczniejsze zabezpieczenie `j` wobec ataku `i` w modelowanym scenariuszu.

| Atak / obrona | D1 Firewall | D2 VLAN + ACL | D3 Hardening | D4 IPS | D5 MFA |
|---|---:|---:|---:|---:|---:|
| A1 Brute force | 0,20–0,40 | 0,20–0,40 | 0,20–0,40 | 0,20–0,40 | 0,05–0,20 |
| A2 ARP spoofing / MITM | 0,60–0,80 | 0,05–0,20 | 0,60–0,80 | 0,40–0,60 | 0,80–0,95 |
| A3 DoS | 0,20–0,40 | 0,40–0,60 | 0,60–0,80 | 0,20–0,40 | 0,80–0,95 |
| A4 Exploit | 0,40–0,60 | 0,40–0,60 | 0,05–0,20 | 0,20–0,40 | 0,60–0,80 |
| A5 Ransomware | 0,40–0,60 | 0,20–0,40 | 0,20–0,40 | 0,40–0,60 | 0,40–0,60 |

- **A1** — Firewall ogranicza dostęp i liczbę połączeń, ACL ogranicza dostęp z wybranych segmentów, hardening obejmuje politykę haseł i blokowanie kont, a IPS może blokować powtarzalne próby logowania. MFA wymaga dodatkowego składnika i otrzymuje najniższy przedział `P`.
- **A2** — VLAN z ACL oddziela atakującego od serwera przez rozdzielenie domen rozgłoszeniowych i ograniczenie ruchu pomiędzy segmentami. Typowy firewall L3/L4 i hardening zapewniają ograniczoną ochronę przed manipulacją ARP, a działanie IPS zależy od widoczności ruchu i konfiguracji. MFA chroni uwierzytelnianie, więc otrzymuje tu najwyższy przedział `P`.
- **A3** — Firewall ogranicza ruch i połączenia, IPS rozpoznaje wybrane wzorce niepożądanego ruchu, a VLAN z ACL ogranicza dostęp do serwera. Hardening ma ograniczony wpływ na przeciążenie, a MFA dotyczy uwierzytelniania. Model zakłada, że podczas DoS zewnętrzne łącze zachowuje część przepustowości.
- **A4** — Hardening i aktualizacje zmniejszają powierzchnię ataku i usuwają część podatności. IPS może blokować rozpoznawalne próby ich wykorzystania, a firewall i ACL ograniczają dostęp do usług. Wpływ MFA jest głównie pośredni i zależy od tego, czy dostęp do podatnej usługi wymaga uwierzytelnienia.
- **A5** — Segmentacja ogranicza rozchodzenie się zagrożenia, a hardening redukuje uprawnienia i liczbę podatności. Firewall ogranicza część komunikacji, IPS podejmuje decyzje na podstawie widocznego ruchu, a MFA redukuje ryzyko przejęcia dostępu przez użycie skradzionych danych logowania. Ostatnie trzy mechanizmy otrzymują w tym scenariuszu umiarkowany poziom skuteczności.

## Losowanie i funkcje wypłat

Program inicjalizuje `numpy.random.default_rng(2137)` jednokrotnie. Dla każdego z 10 eksperymentów losuje jednostajnie `Val`, `Gain`, wektor pięciu kosztów ataków `CostAttack`, wektor pięciu kosztów zabezpieczeń `CostDef` i macierz `P` o wymiarach 5 × 5. Każde pole `P` jest losowane z przedziału przypisanego do jego pary atak–zabezpieczenie. Koszty są nieujemne, `Val` i `Gain` dodatnie, a `P` mieści się w `[0, 1]`. Raz wylosowany zestaw służy do obliczeń przez cały eksperyment. Obliczenia i eksport CSV zachowują precyzję liczb zmiennoprzecinkowych, a wykresy i tabele w README zaokrąglają etykiety liczbowe.

```text
H1(i, j) = P[i, j] × (−Val − CostDef[j]) + (1 − P[i, j]) × (Val − CostDef[j])
         = Val × (1 − 2 × P[i, j]) − CostDef[j]

H2(i, j) = P[i, j] × (Gain − CostAttack[i]) + (1 − P[i, j]) × (−CostAttack[i])
         = P[i, j] × Gain − CostAttack[i]
```

`H1` to oczekiwana wypłata obrońcy. Sukces ataku oznacza utratę `Val`, a porażka oznacza zachowanie `Val`. Koszt obrony występuje w obu przypadkach. `H2` to oczekiwana wypłata atakującego. Sukces przynosi `Gain`, a koszt ataku jest ponoszony w obu przypadkach. W `P`, `H1` i `H2` wiersze odpowiadają `A1`–`A5`, a kolumny `D1`–`D5`.

## Przebieg symulacji

1. Oblicz `H1` i `H2`. Wybierz na początek najtańszą obronę, z pierwszeństwem najniższego indeksu przy remisie.
2. Dla bieżącej obrony `j_t` wybierz atak `i_t`, który maksymalizuje `H2(i, j_t)`. Przy remisie wybierz atak o największej wartości `H1(i, j_t)`, a następnie o najniższym indeksie.
3. Dla `i_t` wybierz następną obronę `j_(t+1)`, która maksymalizuje `H1(i_t, j)`. Przy remisie wybierz najniższy indeks. Porównania wypłat używają tolerancji bezwzględnej `10⁻⁹` pkt względem maksimum.
4. Zapisz identyfikator eksperymentu, numer rundy, `j_t`, `i_t`, `j_(t+1)` oraz `P`, `H1` i `H2` dla jednej pary `(i_t, j_t)`.
5. Jeśli `j_(t+1) = j_t`, zwróć `STABLE`. W przeciwnym razie sprawdź, czy kolejna obrona była już odwiedzona. Przy stałych parametrach i deterministycznych remisach ta obrona wyznacza tę samą parę strategii. Zwróć `CYCLE` wraz z długością i parami cyklu w kolejności przejścia, po jednym zapisie każdej pary. Jeśli po 100 rundach żaden z tych warunków nie wystąpił, zwróć `MAX_ROUNDS`. W pozostałych przypadkach rozpocznij następną rundę.

Ostatnia para w tabeli jest parą z ostatniej zapisanej rundy. Przy `CYCLE` jest elementem cyklu. Algorytm naprzemiennych najlepszych odpowiedzi nie gwarantuje silnej równowagi Stackelberga (SSE), również gdy ustabilizują się strategie.

## Uruchomienie i pliki

W katalogu `Lab_4` uruchom polecenia w Pythonie 3.11 lub nowszym. Weryfikację wykonano w Pythonie 3.12.10.

```powershell
python -m pip install -r requirements.txt
python main.py
```

| Plik | Rola |
|---|---|
| `main.py` | Uruchamia eksperymenty i zapisuje wyniki. |
| `config.py` | Definiuje strategie, przedziały, seed, tolerancję i limity. |
| `model.py` | Losuje parametry i oblicza macierze wypłat z użyciem NumPy. |
| `simulation.py` | Wyznacza najlepsze odpowiedzi, zapisuje rundy i sprawdza zakończenie. |
| `experiments.py` | Uruchamia eksperymenty podstawowe i warianty E0–E5. |
| `visualization.py` | Zapisuje tabele przez Pandas i generuje PNG przez Matplotlib. |
| `requirements.txt` | Określa wersje bibliotek. |
| `.gitignore` | Pomija lokalne środowisko `.venv` i pamięć podręczną Pythona. |

W `results/tables` pliki CSV używają UTF-8 z BOM, przecinka jako separatora kolumn i kropki dziesiętnej. Wspólne pliki danych zawierają 10 eksperymentów i 6 wariantów identyfikowanych kolumną `eksperyment`.

| Tabela | Zawartość |
|---|---|
| [Parametry](results/tables/parametry.csv) | `Val`, `Gain` i oba wektory kosztów. |
| [P](results/tables/P.csv), [H1](results/tables/H1.csv), [H2](results/tables/H2.csv) | Pięć kolejnych wierszy każdej macierzy dla danego identyfikatora. |
| [Historia rund](results/tables/historia_rund.csv) | Obie strategie, następna obrona, prawdopodobieństwo i wypłaty. |
| [Eksperymenty podstawowe](results/tables/eksperymenty_podstawowe.csv) | Początkowa obrona, ostatnia para i jej wypłaty, liczba rund, zakończenie i cykl. |
| [Częstotliwości](results/tables/czestotliwosci.csv) | Liczba i udział wyborów każdej strategii w 24 rundach podstawowych. |
| [Statystyki podstawowe](results/tables/statystyki_podstawowe.csv) | Przyczyny zakończenia i średnie z ostatnich rund oraz wszystkich rund. |
| [Analiza wrażliwości](results/tables/analiza_wrazliwosci.csv) | Wyniki E0–E5 wraz z różnicami wypłat i liczby rund względem E0. |

Katalog `results/plots` zawiera po dwa wykresy dla każdego eksperymentu i wariantu. Pliki `macierze_*.png` pokazują `P`, `H1` i `H2` na wspólnych skalach między eksperymentami, a `historia_*.png` pokazują strategie i wypłaty w kolejnych rundach. [Macierze eksperymentu 1](results/plots/macierze_01.png) · [Historia eksperymentu 1](results/plots/historia_01.png)

Cztery wykresy zbiorcze przedstawiają częstości graczy, liczbę rund, przyczyny zakończenia i wypłaty z ostatnich zapisanych rund analizy wrażliwości. [Częstotliwości](results/plots/czestotliwosci.png) · [Liczba rund](results/plots/liczba_rund.png) · [Przyczyny](results/plots/przyczyny_zakonczenia.png) · [Analiza wrażliwości](results/plots/analiza_wrazliwosci.png)

## Wyniki eksperymentów podstawowych

Wszystkie 10 eksperymentów zakończyło się `CYCLE` o długości 2. Łącznie zapisano 24 rundy, średnio 2,40 na eksperyment. Średnie wypłaty w ostatnich rundach wyniosły **−45,67 pkt** dla obrońcy i **48,58 pkt** dla atakującego. Średnie ze wszystkich rund wyniosły odpowiednio **−58,31 pkt** i **59,61 pkt**. Ostatnia para w każdym wierszu jest częścią cyklu, którego ostatni element prowadzi z powrotem do pierwszego. [Statystyki](results/tables/statystyki_podstawowe.csv)

| Eksperyment | Obrona początkowa | Rundy | Cykl (atak, obrona) | H1 w ostatniej rundzie [pkt] | H2 w ostatniej rundzie [pkt] |
|---:|:---:|---:|---|---:|---:|
| 1 | D1 | 2 | (A2, D1) → (A3, D2) | −56,12 | 61,93 |
| 2 | D1 | 3 | (A3, D2) → (A2, D4) | −52,57 | 62,59 |
| 3 | D1 | 2 | (A2, D1) → (A3, D2) | −48,87 | 33,69 |
| 4 | D5 | 3 | (A2, D1) → (A3, D2) | −25,15 | 53,61 |
| 5 | D1 | 2 | (A2, D1) → (A3, D2) | −1,51 | 42,74 |
| 6 | D1 | 3 | (A1, D2) → (A2, D5) | −126,79 | 106,06 |
| 7 | D1 | 2 | (A2, D1) → (A3, D2) | −37,69 | 26,46 |
| 8 | D1 | 2 | (A2, D1) → (A3, D2) | −44,87 | 26,14 |
| 9 | D1 | 3 | (A3, D2) → (A2, D4) | −38,33 | 50,48 |
| 10 | D1 | 2 | (A2, D1) → (A3, D2) | −24,83 | 22,14 |

Częstotliwości odnoszą się do **wszystkich 24 zapisanych rund eksperymentów podstawowych** i liczą bieżącą obronę `j_t` oraz wybrany atak `i_t`. Atakujący wybierał A1 raz, A2 13 razy, A3 10 razy, a A4 i A5 po 0 razy. Obrońca wybierał D1 i D2 po 10 razy, D3 0 razy, a D4 i D5 po 2 razy. [Częstotliwości](results/tables/czestotliwosci.csv)

## Analiza wrażliwości

Każdy wariant korzysta z niezależnej kopii parametrów eksperymentu 1, bez dodatkowego losowania. E0 odtwarza eksperyment 1. E1–E5 modyfikują po jednym parametrze lub jednej grupie parametrów, po czym program od nowa oblicza obie macierze wypłat i przeprowadza symulację. W E5 mnożenie `P` przez `0,70` oznacza spadek względny o 30%. Przykładowe `P = 0,50` spada wtedy do `0,35`.

| Wariant | Modyfikacja | Ostatnia para | Rundy | Zakończenie | H1 [pkt] | H2 [pkt] |
|---|---|:---:|---:|:---:|---:|---:|
| E0 | Parametry eksperymentu 1 | (A3, D2) | 2 | `CYCLE` | −56,12 | 61,93 |
| E1 | `Val × 1,50` | (A2, D4) | 3 | `CYCLE` | −62,38 | 58,49 |
| E2 | `CostDef × 1,50` | (A3, D2) | 2 | `CYCLE` | −72,79 | 61,93 |
| E3 | `CostAttack × 1,50` | (A3, D2) | 2 | `CYCLE` | −56,12 | 50,52 |
| E4 | `Gain × 1,50` | (A3, D2) | 2 | `CYCLE` | −56,12 | 104,30 |
| E5 | `P × 0,70` | (A3, D2) | 2 | `CYCLE` | −8,05 | 36,50 |

E0 i E2–E5 zakończyły się cyklem `(A2, D1) → (A3, D2)`. W E1 para `(A2, D1)` wystąpiła w pierwszej rundzie, po której algorytm wszedł w cykl `(A3, D2) → (A2, D4)`. Długość cyklu wyniosła 2 we wszystkich wariantach.

W E2 wyższy koszt D2 obniżył `H1` w ostatniej rundzie o 16,67 pkt, a `H2` zachowała wartość referencyjną. W E4 wyższy `Gain` zwiększył `H2` o 42,37 pkt, a `H1` zachowała wartość referencyjną. W E1 ostatnia runda dotyczy innej pary, więc różnice wypłat obejmują zmianę wartości zasobu i zmianę strategii. [Porównanie wariantów](results/tables/analiza_wrazliwosci.csv)

## Odpowiedzi na pytania z instrukcji

1. **Czy najtańsze zabezpieczenie jest zawsze najbardziej opłacalne dla obrońcy?** Najtańsza obrona była najlepszą odpowiedzią w 6 z 24 rund. W pierwszym eksperymencie przeciwko A2 najtańsze D1 (koszt 17,84 pkt) dawało `H1 = −98,57` pkt, a D2 (koszt 33,34 pkt) dawało `H1 = 81,88` pkt dzięki niższemu `P`. [Parametry](results/tables/parametry.csv) · [H1](results/tables/H1.csv) · [Historia](results/tables/historia_rund.csv)
2. **Czy najdroższe zabezpieczenie zapewnia największą oczekiwaną wypłatę obrońcy?** Najdroższe D4 było najlepszą odpowiedzią w 4 z 24 rund. W pierwszym eksperymencie wobec A2 dawało `H1 = −53,34` pkt, podczas gdy D2 dawało 81,88 pkt. Korzyść z obniżenia `P` trzeba rozważać dla konkretnego ataku wraz z kosztem ochrony. [Parametry](results/tables/parametry.csv) · [H1](results/tables/H1.csv) · [Historia](results/tables/historia_rund.csv)
3. **Jak wartość chronionego zasobu wpływa na wybór strategii obrony?** Wyższe `Val` zwiększa znaczenie różnicy prawdopodobieństw przy porównaniu zabezpieczeń wobec tego samego ataku. W E0 najlepszą odpowiedzią na A3 było D1. W E1 przy `Val × 1,50` lepsze stało się D4, dla którego `P(A3, D4) ≈ 0,328` wobec `P(A3, D1) ≈ 0,371`. W efekcie cykl zmienił skład, a przebieg wydłużył się o rundę. [P](results/tables/P.csv) · [H1](results/tables/H1.csv) · [Porównanie](results/tables/analiza_wrazliwosci.csv)
4. **Jak koszty ataków wpływają na decyzje atakującego?** Wzrost kosztu obniża `H2` o tę samą liczbę punktów przy stałej parze. E3 zachował wybór A2 przy D1 i A3 przy D2, a wypłata atakującego w ostatniej rundzie spadła o 11,41 pkt, do 50,52 pkt. W macierzy E3 najlepsza odpowiedź na D3 zmieniła się z A2 na A3, które miało niższy koszt w E0. Obie trajektorie przebiegały przez D1 i D2. [Parametry](results/tables/parametry.csv) · [H2](results/tables/H2.csv) · [Porównanie](results/tables/analiza_wrazliwosci.csv)
5. **Czy gracze osiągają stabilne strategie, czy występują cykle?** Odnotowano 10 cykli po dwie pary, 0 stabilizacji i 0 zakończeń przez limit. W siedmiu eksperymentach cykl tworzyły `(A2, D1)` i `(A3, D2)`. [Eksperymenty podstawowe](results/tables/eksperymenty_podstawowe.csv)
6. **Jak zmiana skuteczności zabezpieczeń wpływa na strategie obu graczy?** E5 zachował trajektorię i cykl E0. Dla ostatniej pary `(A3, D2)` prawdopodobieństwo sukcesu spadło z około 0,583 do 0,408, `H1` wzrosła o 48,08 pkt, a `H2` spadła o 25,42 pkt. W macierzy E5 najlepsza odpowiedź atakującego na nieodwiedzone D3 zmieniła się z A2 na A3, ponieważ spadła waga składnika `P × Gain` względem kosztu. [P](results/tables/P.csv) · [H2](results/tables/H2.csv) · [Porównanie](results/tables/analiza_wrazliwosci.csv)
7. **Jak przyjęte przedziały losowania wpływają na wyniki?** Ograniczają możliwe różnice w wypłatach. Na przykład A2 otrzymuje przy D1 wysokie `P` (0,60–0,80) przy koszcie 10–25 pkt. To sprzyjało A2, które było najlepszą odpowiedzią we wszystkich 10 rundach z D1. Przy D2 przedział dla A2 wynosi 0,05–0,20, a dla A3 0,40–0,60. A3 wygrywało przy D2 w 9 z 10 rund. W szóstym eksperymencie niższy koszt A1 i konkretne wylosowane wartości przechyliły wybór na A1. Wysokie koszty A4 i A5 obniżały ich `H2`, a żadna z tych strategii nie została wybrana w badanych rundach. Wyniki opisują dziesięć losowań z przyjętych przedziałów. [Parametry](results/tables/parametry.csv) · [P](results/tables/P.csv) · [H2](results/tables/H2.csv) · [Historia](results/tables/historia_rund.csv)
8. **Jakie są ograniczenia modelu względem rzeczywistych systemów?** Koszty i prawdopodobieństwa są hipotetyczne, a brak danych empirycznych ogranicza ich kalibrację. Model upraszcza zachowanie graczy i przyjmuje racjonalność rozumianą jako maksymalizacja własnej oczekiwanej wypłaty. Obejmuje jeden zasób, jedno zabezpieczenie naraz, jednoetapowe ataki i strategie czyste. Obaj gracze muszą wykonać ruch, także przy ujemnej oczekiwanej wypłacie. Stałość parametrów w eksperymencie pomija zmiany kosztów i skuteczności w czasie. Algorytm nie gwarantuje SSE. Dziesięć podstawowych eksperymentów oraz analiza wrażliwości wokół jednego scenariusza ograniczają możliwość uogólniania obserwacji.

## Wnioski

W badanej próbie bieżący typ zagrożenia miał znaczenie dla opłacalności zabezpieczenia. W eksperymencie 1 niskie `P` D2 przeciwko A2 uzasadniało jego wyższy koszt, lecz po przejściu na D2 atakujący wybierał A3. Wyższa wartość zasobu zmieniła odpowiedź obrońcy na A3 i skład cyklu. Z kolei obniżenie `P` w E5 dało największą poprawę `H1` w ostatniej rundzie spośród zbadanych wariantów, przy zachowaniu tego samego cyklu co w E0.

## Weryfikacja

Sprawdzono dziesięć różnych zestawów parametrów, zgodność z przedziałami losowania, rozmiary macierzy i zgodność obu skróconych wzorów z pełnymi wzorami wartości oczekiwanej w każdej z 400 par obliczonych dla 16 przebiegów. Zweryfikowano wybory graczy i zgodność historii oraz statystyk z macierzami. Dane syntetyczne sprawdziły remisy z tolerancją, stabilizację, cykl z rundą przejściową i limit rund. Osobno sprawdzono niezależność kopii E0–E5 oraz stałość danych wejściowych. Dwa kompletne uruchomienia dały identyczne bajtowo 9 plików CSV i 36 plików PNG.
