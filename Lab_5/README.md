# Laboratorium 5 – analiza statystyczna funkcji skrótu

Program porównuje SHA-256, SHA3-256 i ASCON-Hash na wspólnym zbiorze 10 000 losowych wiadomości po 32 bajty. Każda wiadomość ma kopię z jednym losowo odwróconym bitem. Wszystkie funkcje zwracają skróty 256-bitowe.

## Uruchomienie

```bash
python -m pip install -r requirements.txt
python main.py
```

Program korzysta z `hashlib` dla SHA-256 i SHA3-256, `ascon==0.0.9` dla Ascon-Hash v1.2, NumPy do obliczeń i Matplotlib do zapisu wykresów. Wariant Ascon-Hash v1.2 ma osobną specyfikację od Ascon-Hash256 z NIST SP 800-232. [Dokumentacja pakietu](https://pypi.org/project/ascon/0.0.9/) · [NIST SP 800-232](https://csrc.nist.gov/pubs/sp/800/232/final)

Program drukuje cztery tabele i zapisuje dziewięć plików PNG w [`results/`](results/). Każde uruchomienie losuje nową próbę i aktualizuje wykresy. Pomiar obejmuje obliczanie skrótów 10 000 oryginalnych wiadomości i zebranie wyników w liście.

## Metodyka

- **Odległość Hamminga.** Liczba jedynek w XOR dla dwóch porównań. Wariant 1 dotyczy wiadomości i jej skrótu. Wariant 2 mierzy efekt lawinowy na skrótach wiadomości różniących się jednym bitem. Wartość oczekiwana to 128 bitów.
- **Predykcja bitów.** Udział jedynek na każdej z 256 pozycji wyznacza się na podstawie 10 000 skrótów oryginalnych wiadomości. Próbę do obliczenia Z stanowi 256 udziałów, a wartość oczekiwana to 50%.
- **Test serii Walda–Wolfowitza.** Każdy skrót jest oceniany osobno. Liczba serii to liczba przejść między różnymi bitami powiększona o jeden. Parametry `n₀` i `n₁` zliczają pojedyncze bity. Przykład `100001101` z instrukcji ma pięć serii (`1 | 0000 | 11 | 0 | 1`). Dla skrótów z zerowym odchyleniem standardowym program raportuje wynik nieokreślony. Udziały decyzji odnoszą się do wszystkich skrótów.

Testy stosują próg `|Z| > 1,96` do odrzucenia H₀ przy α = 0,05. W teście Hamminga i predykcji do wzoru (3.1) użyto odchylenia standardowego z próby (`ddof=1`). Wzory i dwa warianty testu Hamminga pochodzą z `Lab 5.pdf`, a układ tabel i wykresów z rozdziału 5 artykułu. [Tchórzewski i Jakóbik, 2019](https://doi.org/10.26636/jtit.2019.128018)

## Wyniki zapisanego przebiegu

| Funkcja | Hamming 1 [bity] | Hamming 2 [bity] | Średni udział jedynek | Odrzucenia H₀ w teście serii | Czas 10 000 skrótów [s] | Średnio [µs/skrót] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SHA-256 | 127,9287 | 128,0464 | 49,9945% | 547 (5,47%) | 0,005339 | 0,5339 |
| SHA3-256 | 128,0053 | 128,0333 | 50,0223% | 486 (4,86%) | 0,006729 | 0,6729 |
| ASCON-Hash | 128,0777 | 127,9609 | 50,0256% | 509 (5,09%) | 5,110700 | 511,0700 |

- **Hamming.** W obu wariantach średnie były bliskie 128 bitom, a wszystkie wartości `|Z|` były poniżej 1,96. Zmiana jednego bitu zmieniała średnio od 49,9847% do 50,0181% bitów skrótu, co jest zgodne z oczekiwanym efektem lawinowym.
- **Predykcja bitów.** Udziały na pojedynczych pozycjach mieściły się między 48,70% a 51,53%. Statystyki Z dla trzech średnich wyniosły odpowiednio −0,1814, 0,6935 i 0,8417. W tej próbie test nie wykazał systematycznego przesunięcia średniego udziału jedynek.
- **Serie.** Wszystkie statystyki udało się obliczyć. Odrzucenia dla wszystkich funkcji były bliskie nominalnym 5% dla pojedynczych prób, z najwyższym udziałem 5,47% dla SHA-256. Poziom istotności dotyczy pojedynczego skrótu.
- **Efektywność.** Najkrótszy czas osiągnęło SHA-256, następnie SHA3-256. Pomiar w Pythonie 3.12.10 na Windows obejmuje `hashlib` z OpenSSL i wykonywaną w Pythonie implementację Ascon-Hash. Wynik zależy od środowiska i bibliotek.

Badane funkcje uzyskały zbliżone wyniki statystyczne dla tej próby. Przebieg mierzył rozkład bitów i efekt lawinowy. Według specyfikacji teoretyczny poziom odporności na kolizje dla wszystkich trzech funkcji wynosi 128 bitów. Dla SHA-256 i SHA3-256 odporność na wyznaczenie przeciwobrazu wynosi 256 bitów, a dla Ascon-Hash v1.2 deklarowane jest 128 bitów. Oceny te pochodzą z analizy kryptograficznej. [NIST – funkcje skrótu](https://csrc.nist.gov/projects/hash-functions) · [Specyfikacja Ascon v1.2](https://doi.org/10.1007/s00145-021-09398-9)
