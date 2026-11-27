# Laboratorium 3 — implementacja schematu Shamira

## Cel ćwiczenia

Celem była samodzielna implementacja progowego schematu dzielenia sekretu Shamira w Pythonie. Program miał obsługiwać liczby i tekst UTF-8 oraz wyznaczać udział nowego uczestnika na podstawie już rozdanych udziałów.

## Zasada działania i role

W schemacie $(t,n)$ dealer rozdaje $n$ udziałów, a combiner potrzebuje co najmniej $t$ udziałów do odtworzenia sekretu. Dealer ustala liczbę pierwszą $p$ i sprawdza warunki $2 \le t \le n < p$ oraz $0 \le S < p$. Buduje wielomian w ciele $\mathbb{F}_p$.

$$
f(x)=S+a_1x+\cdots+a_{t-1}x^{t-1}\pmod p.
$$

Dealer losuje $a_1,\ldots,a_{t-2}$ z całego ciała za pomocą `secrets.randbelow(p)`. Najwyższy współczynnik losuje jako `1 + secrets.randbelow(p - 1)`, więc stopień wynosi dokładnie $t-1$. Schemat Hornera wyznacza $f(x)$ dla $x=1,\ldots,n$. Każdy uczestnik otrzymuje punkt $(x,f(x))$.

Combiner waliduje wszystkie przekazane udziały i używa pierwszych $t$. Gdyby dwa różne wielomiany stopnia co najwyżej $t-1$ przechodziły przez te same $t$ punktów, ich różnica miałaby $t$ różnych pierwiastków. Wielomian niezerowy stopnia co najwyżej $t-1$ może mieć najwyżej $t-1$ pierwiastków. Dlatego $t$ udziałów wyznacza wielomian jednoznacznie.

Dla $p<1\,000\,000$ pierwszość jest sprawdzana przez próbne dzielenie do $\lfloor\sqrt p\rfloor$. Dla większych $p$ program wykonuje 32 niezależne rundy własnej implementacji testu Millera–Rabina. Liczba pierwsza przechodzi każdą rundę. Dla nieparzystej liczby złożonej prawdopodobieństwo przejścia wszystkich losowych rund jest co najwyżej $4^{-32}=2^{-64}$.

## Interpolacja Lagrange’a i przykład w F₁₇

Dla wybranego punktu $u$ funkcja `_lagrange_weights` oblicza wagi $L_i(u)$, a `_weighted_sum` sumuje wartości udziałów pomnożone przez te wagi. Ujemne liczby i iloczyny są rozpatrywane modulo $p$. Do dzielenia służy odwrotność mianownika obliczana przez `pow(mianownik, -1, p)`.

$$
L_i(u)=\prod_{j\ne i}(u-x_j)(x_i-x_j)^{-1}\pmod p,\qquad
f(u)=\sum_{i=1}^{t}y_i L_i(u)\pmod p.
$$

Wielomian $L_i$ przyjmuje wartość $1$ w $x_i$ oraz $0$ w pozostałych $x_j$. Suma interpolacyjna zgadza się więc z udziałami w ich współrzędnych. Przy $u=0$ wszystkie składniki $a_k u^k$ dla $k\ge1$ znikają i zostaje wyraz wolny $S$.

Dla przykładowego schematu $(3,5)$ w $\mathbb{F}_{17}$ niech $f(x)=5+2x+3x^2$.

| $x$ | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| $f(x)\bmod 17$ | 10 | 4 | 4 | 10 | 5 |

Dla pierwszych trzech udziałów wagi w punkcie $0$ to $(3,-3,1)$ modulo $17$. Stąd $S=(10\cdot3-4\cdot3+4)\bmod17=5$. Te same punkty dają w $x=6$ wagi $(6,2,10)$ i wartość $(10\cdot6+4\cdot2+4\cdot10)\bmod17=6$. Udział nowego uczestnika to $(6,6)$.

## Sekret tekstowy

`split_text` koduje napis do UTF-8 i wyznacza największy rozmiar bloku $k$ spełniający $256^k \le p$. Maksymalna wartość bloku wynosi wtedy $256^k-1<p$. Dla $p=257$ blok ma jeden bajt, a dla $p=65537$ ma dwa. Moduł poniżej $257$ nie pozwala zmieścić wszystkich możliwych wartości pojedynczego bajtu.

Każdy blok jest interpretowany jako liczba bez znaku w kolejności big-endian. Dealer losuje współczynniki osobno dla każdego bloku, zachowując to samo $x$ uczestnika we wszystkich wielomianach. Udział to obiekt JSON z polami `x`, `threshold`, `prime`, `original_length`, `block_size` oraz uporządkowaną listą `blocks`.

`recover_text` sprawdza metadane, liczbę bloków i zakres wartości dla każdego przekazanego udziału. Wagi Lagrange’a są wspólne dla wszystkich bloków, ponieważ zależą wyłącznie od współrzędnych $x$, punktu interpolacji i modułu. Po odtworzeniu liczb funkcja konwertuje każdy blok na dokładnie tyle bajtów, ile zawierał przed podziałem. Długość ostatniego bloku wynika z `original_length`. Stała długość konwersji zachowuje zera wiodące i końcowe, a dekodowanie dopiero po połączeniu bajtów obsługuje znaki przecięte granicą bloku. Pusty napis ma zero bloków i nadal podlega kontroli liczby udziałów.

## Dodawanie uczestnika

`add_number_participant` i `add_text_participant` sprawdzają liczbę oraz format udziałów. Weryfikują, czy $1\le x_{\mathrm{new}}<p$ i czy współrzędna jest wolna. Jeśli przekazano tylko część udziałów, argument `occupied_xs` pozwala uwzględnić również współrzędne pozostałych uczestników.

Z $t$ punktów można bezpośrednio obliczyć $f(x_{\mathrm{new}})$, podstawiając $u=x_{\mathrm{new}}$ do wzoru Lagrange’a. Do obliczenia wystarczają współrzędne udziałów oraz moduł. Funkcja korzysta z sumy ważonej w nowym punkcie i może od razu zwrócić parę $(x_{\mathrm{new}}, f(x_{\mathrm{new}}))$. W trybie tekstowym interpoluje w nowym punkcie każdy blok i przenosi metadane do nowego udziału. Udział dla $x=6$ można następnie połączyć z udziałami dla $x=2$ i $x=5$, aby odzyskać ten sam sekret.

## Testy i wyniki

`python -m unittest -v` zakończyło się wynikiem **23/23 testy zaliczone**. Przeprowadzono również osobny test uruchomieniowy wszystkich siedmiu opcji menu. W obu trybach odtworzono sekret za pomocą dwóch pierwotnych udziałów i nowego udziału. Sprawdzono odmowę wyświetlenia wyniku, komunikat dla niespełnionego progu oraz obsługę błędnego JSON-u.

| Próba | Zaobserwowany wynik |
|---|---|
| Dokładnie 3 udziały w schemacie $(3,5)$ | Odzyskano oryginalną liczbę |
| Wszystkie kombinacje 3 z 5 | 10 kombinacji dało ten sam wynik |
| 4 lub 5 udziałów | Odtworzono sekret z pierwszych 3 po walidacji całego zestawu |
| 2 udziały przy progu 3 | Zgłoszono błąd „Za mało udziałów” |
| $S=0$, $S=p-1$ i wartości pośrednie | Odtworzono każdą wartość |
| Pierwsza $p=2^{127}-1$ i jej kwadrat | Odtworzono duży sekret przy pierwszym module, kwadrat rozpoznano jako złożony |
| Nowy uczestnik dla liczby i tekstu wieloblokowego | Oba sekrety odzyskano z udziałów o $x=2,5,6$ |
| Błędne parametry, współrzędne, wartości bloków i metadane | Odrzucono dane, także błędny udział podany ponad próg |

Poniżej wyniki porównania odtworzonego napisu z oryginałem przy $(t,n)=(3,5)$ i $p=65537$. Do rekonstrukcji użyto udziałów o $x=5,3,1$.

| Tekst | Bajty UTF-8 | Bloki | Identyczny po odzyskaniu |
|---|---:|---:|---|
| Pusty napis | 0 | 0 | TAK |
| `Tajny sekret` | 12 | 6 | TAK |
| `Zażółć gęślą jaźń` | 26 | 13 | TAK |
| `Hasło: ąęćłńóśźż!@#$%` | 31 | 16 | TAK |
| Emoji, znaki japońskie i koniec wiersza | 19 | 10 | TAK |
| Bajty zerowe na początku, w środku i na końcu oraz litera `ż` | 7 | 4 | TAK |
| Dwa bajty zerowe | 2 | 1 | TAK |
| Długi tekst z emoji | 2240 | 1120 | TAK |

## Pomiary wydajności

Pomiary wykonano skryptem `benchmark.py` na Windows 11, Pythonie 3.12.10 i procesorze AMD Ryzen 7 7700. Dla obu serii przyjęto $p=65537$ i $S=12345$. Każdy wynik to mediana 51 wywołań mierzonych za pomocą `time.perf_counter()` po jednym wywołaniu rozgrzewkowym. Czas rekonstrukcji obejmuje walidację i interpolację. Wygenerowanie udziałów i wybór $t$ z nich odbyły się przed pomiarem.

**Generowanie przy $t=3$**

| $n$ | Mediana [ms] |
|---:|---:|
| 10 | 0.009600 |
| 100 | 0.036600 |
| 500 | 0.136000 |
| 1000 | 0.276900 |

![Mediana czasu generowania udziałów przy rosnącym n](wykresy/generowanie.png)

**Rekonstrukcja przy $n=1000$**

| $t$ | Mediana [ms] |
|---:|---:|
| 2 | 0.008600 |
| 5 | 0.013400 |
| 10 | 0.020300 |
| 20 | 0.068400 |
| 50 | 0.341000 |

![Mediana czasu rekonstrukcji przy rosnącym t](wykresy/rekonstrukcja.png)

Przy stałym $t$ podwojenie $n$ z 500 do 1000 zwiększyło medianę z 0.1360 do 0.2769 ms. To odpowiada kosztowi liniowemu względem $n$, ponieważ każdy nowy punkt wymaga jednego obliczenia schematem Hornera. Rekonstrukcja od $t=10$ do $t=50$ zwolniła około 17 razy. Dla stałego $p$ główny składnik kosztu wynosi $O(t^2)$, gdyż każda z $t$ wag wykorzystuje $t-1$ różnic. Przy małych progach stały koszt sprawdzenia modułu stanowi większą część mierzonego czasu.

## Odpowiedzi na pytania

1. **Dlaczego $x_i$ muszą być parami różne?** Dwóch udziałów o tym samym $x$ nie można traktować jako dwóch niezależnych punktów wielomianu. Dodatkowo w mianowniku wagi Lagrange’a pojawiłoby się zero, które nie ma odwrotności.
2. **Dlaczego sekret jest wyrazem wolnym?** Punkt $x=0$ pozwala odczytać go przez jedno obliczenie interpolacyjne. Współrzędną tę rezerwuje się dla sekretu, a uczestnikom rozdaje udziały wyłącznie dla niezerowych $x$.
3. **Dlaczego używamy ciała skończonego?** Dodawanie, mnożenie i odwracanie elementów niezerowych pozostają w tym samym, skończonym zbiorze. Współczynniki można losować jednostajnie, a interpolacja daje dokładny wynik bez zaokrągleń.
4. **Co się stanie, jeśli moduł będzie złożony?** Niektóre niezerowe różnice $x_i-x_j$ mogą nie mieć odwrotności. Dla przykładu $3$ nie ma odwrotności modulo $15$, bo $3k$ modulo $15$ jest zawsze wielokrotnością $3$. Interpolacja może wtedy stać się niemożliwa.
5. **Dlaczego $t-1$ udziałów nie wyznacza sekretu?** Do wielomianu można dodać $c\,Q(x)$, gdzie $Q(x)=\prod_{i=1}^{t-1}(x-x_i)$. Udziały pozostają takie same, a wyraz wolny zmienia się o $c\,Q(0)$. Ponieważ każde $x_i\ne0$, również $Q(0)\ne0$. Warunek dokładnego stopnia $t-1$ wyklucza tę jedną wartość $c$, która zeruje najwyższy współczynnik. Zostaje $p-1$ możliwych wartości sekretu jako elementu ciała. Na przykład w $\mathbb{F}_{17}$ wielomiany $5+2x+3x^2$ oraz $7-x+4x^2$ mają te same dwa udziały dla $x=1,2$, a ich wyrazy wolne wynoszą odpowiednio $5$ i $7$.
6. **Jak próg wpływa na poufność i dostępność?** Przy większym $t$ potrzeba więcej uczestników, by uzyskać jednoznaczny wynik. Jednocześnie grupa może stracić najwyżej $n-t$ udziałów, więc podniesienie progu zmniejsza tolerancję na nieobecność lub utratę danych.
7. **Gdzie stosuje się schemat Shamira?** Przykładem jest kopia zapasowa klucza szyfrującego. Udziały można rozdzielić między niezależnych opiekunów klucza, a do jego odzyskania po awarii zebrać wymagany próg. Podobnie można rozdzielać dostęp do sekretu awaryjnego w organizacji.

## Wnioski

Odtwarzanie sekretu i tworzenie nowego udziału są tym samym obliczeniem interpolacyjnym w dwóch różnych punktach. Kodowanie blokowe zachowuje pełną zawartość UTF-8, a długość w metadanych pozwala odtworzyć oryginalny zapis bajtowy. Wymuszony w instrukcji niezerowy najwyższy współczynnik zachowuje próg jednoznacznej rekonstrukcji. Klasyczna doskonała tajność wymaga losowania najwyższego współczynnika z całego ciała, aby przy $t-1$ udziałach każda wartość z $\mathbb{F}_p$ pozostawała możliwa.

Walidacja odrzuca dane o złym formacie. Wartość $y$ podmieniona na inny element $\mathbb{F}_p$ może jednak zmienić zrekonstruowany sekret, ponieważ schemat nie uwierzytelnia udziałów. Metadane udziału tekstowego ujawniają także długość danych w bajtach.

## Końcowa kontrola zgodności

| Wymaganie | Zrealizowane (TAK/NIE) | Plik/funkcja | Sposób weryfikacji |
|---|---|---|---|
| I. Warunki $2\le t\le n<p$, $0\le S<p$ i pierwszość $p$ | TAK | `shamir.py`, `split_number`, `is_prime` | `test_invalid_dealer_parameters`, `test_primality`, `test_large_prime_and_secret` |
| I. Stopień dokładnie $t-1$, losowanie przez `secrets` | TAK | `shamir.py`, `_new_polynomial` | `test_highest_coefficient_is_nonzero` |
| I. Udziały o różnych, niezerowych $x$ i ocena wielomianu modulo $p$ | TAK | `shamir.py`, `split_number`, `evaluate_polynomial` | `test_known_polynomial_and_lagrange`, `test_invalid_number_shares` |
| I. Samodzielna interpolacja i odwrotność modularna | TAK | `shamir.py`, `_lagrange_weights`, `recover_number` | Obliczenie w $\mathbb{F}_{17}$ i 10 kombinacji testowych |
| I. Walidacja progu, formatu udziału, zakresów i duplikatów | TAK | `shamir.py`, `_select_number_shares` | `test_below_threshold`, `test_invalid_number_shares` |
| II. UTF-8, pojemność bloku zależna od $p$, osobny wielomian na blok | TAK | `shamir.py`, `split_text`, `_text_block_size` | `test_dynamic_block_size`, `test_each_block_gets_independent_coefficients` |
| II. Format JSON, kolejność bloków, zachowanie długości i zer, pusty tekst | TAK | `shamir.py`, `split_text`, `recover_text` | `test_text_share_json_roundtrip`, `test_utf8_roundtrip`, `test_empty_text_requires_threshold` |
| II. Kontrola wszystkich metadanych, liczby i wartości bloków | TAK | `shamir.py`, `_select_text_shares` | `test_metadata_of_every_share_is_checked`, `test_invalid_text_shares` |
| III. Nowy udział z istniejących punktów dla liczby i tekstu | TAK | `shamir.py`, `add_number_participant`, `add_text_participant` | Oba testy dodawania blokują ponowne losowanie wielomianu i odtwarzają sekret z $x=2,5,6$ |
| III. Kontrola nowego $x$, zajętych współrzędnych i liczby udziałów | TAK | `shamir.py`, `_validate_new_x`, selekcja udziałów | `test_new_participant_rejects_invalid_or_occupied_x`, `test_new_text_participant_validation` |
| IV. Testy 1–5 i dodatkowe przypadki | TAK | `test_shamir.py` | 23 testy uruchomione poleceniem `python -m unittest -v` |
| IV. Testy 6–7, rzeczywiste mediany, tabele i wykresy | TAK | `benchmark.py`, `wykresy/`, sekcja pomiarów | 51 powtórzeń na konfigurację, zapisano oba wykresy PNG |
| Polski interfejs z demonstracją i świadomym wyświetlaniem wyniku | TAK | `main.py` | Wykonano wszystkie 7 opcji, oba obiegi z dodawaniem udziału i wybór ujawnienia wyniku |
| Instrukcja uruchomienia, teoria, odpowiedzi i analiza | TAK | `README.md`, `sprawozdanie.md` | Sprawdzono polecenia, komplet siedmiu odpowiedzi i zgodność tabel z pomiarami |

Materiały z zajęć obejmują [instrukcję laboratoryjną](lab%203%20dzielenie%20sekretu.pdf), [prezentację](lab%20Shamir_prezentacja.pdf) i [notatki](Notatki_do_lab3.txt).
