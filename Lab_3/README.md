# Laboratorium 3 — schemat dzielenia sekretu Shamira

Program dzieli liczbę całkowitą lub tekst UTF-8 na udziały w schemacie `(t, n)`. Dowolne `t` poprawnych udziałów pozwala odtworzyć sekret. Z tych samych udziałów można też obliczyć udział dla nowego uczestnika.

## Uruchomienie

Wymagany jest Python 3.10 lub nowszy. Program i testy korzystają z biblioteki standardowej. Matplotlib 3.6 lub nowszy jest potrzebny wyłącznie do ponownego wygenerowania wykresów.

Uruchom poniższe polecenia w katalogu zawierającym pliki projektu.

```powershell
python main.py
python demo.py
python -m unittest -v
python benchmark.py
```

Polecenie `python demo.py` od razu pokazuje podział i rekonstrukcję na przykładowej liczbie i tekście. W menu ten sam pokaz uruchamia opcja **6**, a opcja **7** zamyka program.

## Przykład użycia menu

1. Wybierz **3. Podział sekretu tekstowego**. Podaj kolejno `t = 3`, `n = 5`, `p = 65537` oraz tekst `Zażółć gęślą jaźń`.
2. Rozdaj uczestnikom po jednym pełnym obiekcie JSON z odpowiednim `x`. Przy sekretach liczbowych opcja **1** wypisuje pary JSON `[x, y]`. Do każdej pary dołącz parametry `t` i `p`.
3. Wybierz **4. Odtworzenie sekretu tekstowego**. Podaj liczbę udziałów i wklej co najmniej trzy obiekty JSON, każdy w osobnym wierszu. Program pokaże próg i użyte udziały. Wpisz `t` na pytanie o wyświetlenie wyniku. Dla liczb wybierz **2** i podaj również próg oraz moduł.
4. Aby dodać uczestnika, wybierz **5**, wskaż rodzaj udziału i podaj trzy udziały. Jako nowe `x` wpisz `6`. Podaj wszystkie zajęte współrzędne w formie tablicy JSON, np. `[1, 2, 3, 4, 5]`. Jeśli wklejono udziały wszystkich obecnych uczestników, pole zajętych współrzędnych można uzupełnić tablicą `[]`.
5. Powtórz rekonstrukcję z udziałem `x = 6` oraz dwoma pierwotnymi udziałami. Wynik będzie identyczny.

Dla tekstu obowiązuje `p ≥ 257`, żeby w elemencie ciała zmieścił się dowolny bajt. Pole `original_length` podaje długość UTF-8 w bajtach. Menu przyjmuje tekst w jednym wierszu. Funkcje Pythona przyjmują też napisy z końcami wiersza i bajtami zerowymi. Wynik tekstowy w menu jest pokazywany z cudzysłowami i sekwencjami takimi jak `\x00` dla niewidocznych znaków.

## Użycie z Pythona

```python
from shamir import add_text_participant, recover_text, split_text

text = "\x00Zażółć gęślą jaźń 🔑\x00"
shares = split_text(text, threshold=3, participants=5, prime=65537)
new_share = add_text_participant(shares[:3], new_x=6, occupied_xs=range(1, 6))
assert recover_text([shares[1], shares[4], new_share]) == text
```

Przekazuj udziały z tego samego podziału. Walidacja sprawdza ich format, zakresy i zgodność metadanych. Sfałszowana wartość mieszcząca się w zakresie może zmienić wynik, ponieważ podstawowy schemat Shamira nie uwierzytelnia udziałów.

## Pliki

| Plik | Zawartość |
|---|---|
| [shamir.py](shamir.py) | Arytmetyka modularna, generowanie udziałów, rekonstrukcja i dodawanie uczestnika |
| [main.py](main.py) | Polskie menu konsolowe oraz demonstracja |
| [demo.py](demo.py) | Automatyczny pokaz dzielenia i odzyskiwania sekretu |
| [test_shamir.py](test_shamir.py) | Automatyczne testy jednostkowe |
| [benchmark.py](benchmark.py) | Pomiary czasu i opcjonalny zapis wykresów PNG |
| [sprawozdanie.md](sprawozdanie.md) | Teoria, przykład obliczeniowy, rzeczywiste wyniki i tabela zgodności |

Wyniki benchmarku pojawiają się w konsoli. Wykresy zapisują się w katalogu `wykresy/`.
