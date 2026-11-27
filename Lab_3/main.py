"""Polski interfejs konsolowy ćwiczenia o schemacie Shamira."""

import json

from demo import demonstrate
from shamir import (
    add_number_participant,
    add_text_participant,
    recover_number,
    recover_text,
    split_number,
    split_text,
)


def read_int(prompt: str) -> int:
    """Wczytaj liczbę całkowitą z konsoli."""
    try:
        return int(input(prompt))
    except ValueError as error:
        raise ValueError("Wpisz liczbę całkowitą.") from error


def read_json(prompt: str):
    """Wczytaj jedną wartość JSON i zgłoś błąd po polsku."""
    try:
        return json.loads(input(prompt))
    except json.JSONDecodeError as error:
        raise ValueError("Nieprawidłowy JSON. Wklej udział w formacie z podziału.") from error


def print_shares(shares) -> None:
    """Wypisz każdy udział jako jedną linię gotową do skopiowania."""
    for share in shares:
        print(json.dumps(share, ensure_ascii=False))


def read_dealer_parameters() -> tuple[int, int, int]:
    """Wczytaj próg t, liczbę uczestników n i moduł p."""
    return read_int("Próg t: "), read_int("Liczba uczestników n: "), read_int("Liczba pierwsza p: ")


def read_shares(text_mode: bool) -> list:
    """Wczytaj zadeklarowaną liczbę udziałów wiersz po wierszu."""
    count = read_int("Liczba przekazywanych udziałów: ")
    if count < 0:
        raise ValueError("Liczba przekazywanych udziałów musi być nieujemna.")
    share_format = "obiekt JSON" if text_mode else "para JSON [x, y]"
    print(f"Wklej każdy udział w osobnym wierszu ({share_format}).")
    return [read_json(f"Udział {index}: ") for index in range(1, count + 1)]


def split_number_menu() -> None:
    """Podziel liczbę i wyświetl udziały do rozdania."""
    threshold, participants, prime = read_dealer_parameters()
    secret = read_int("Sekret S: ")
    shares = split_number(secret, threshold, participants, prime)
    print(f"Schemat ({threshold}, {participants}), p = {prime}.")
    print("Każdy uczestnik otrzymuje swoją parę [x, y] oraz parametry t i p.")
    print_shares(shares)


def split_text_menu() -> None:
    """Podziel tekst i pokaż parametry oraz gotowe udziały."""
    threshold, participants, prime = read_dealer_parameters()
    secret = input("Sekret tekstowy: ")
    shares = split_text(secret, threshold, participants, prime)
    first = shares[0]
    print(f"Schemat ({threshold}, {participants}), p = {prime}.")
    print(f"Liczba bloków = {len(first['blocks'])}, rozmiar bloku = {first['block_size']} B.")
    print("Każdy uczestnik otrzymuje jeden pełny obiekt JSON wraz z metadanymi.")
    print_shares(shares)


def show_recovery(shares: list, threshold: int, secret: int | str) -> None:
    """Pokaż próg i użyte udziały, a wynik na żądanie użytkownika."""
    print(f"Próg rekonstrukcji t = {threshold}.")
    print("Użyte udziały:")
    print_shares(shares[:threshold])
    if input("Wyświetlić odtworzony sekret? [t/N] ").strip().lower() == "t":
        print(f"Odtworzony sekret: {secret!r}")


def recover_number_menu() -> None:
    """Odtwórz sekret liczbowy z udziałów wklejonych jako JSON."""
    threshold = read_int("Próg t: ")
    prime = read_int("Liczba pierwsza p: ")
    shares = read_shares(text_mode=False)
    secret = recover_number(shares, threshold, prime)
    show_recovery(shares, threshold, secret)


def recover_text_menu() -> None:
    """Odtwórz sekret tekstowy z udziałów wklejonych jako JSON."""
    shares = read_shares(text_mode=True)
    secret = recover_text(shares)
    show_recovery(shares, shares[0]["threshold"], secret)


def add_participant_menu() -> None:
    """Utwórz nowy udział dla wskazanego rodzaju sekretu."""
    kind = input("Rodzaj udziału [1 – liczbowy, 2 – tekstowy]: ").strip()
    if kind not in {"1", "2"}:
        raise ValueError("Wybierz 1 dla udziału liczbowego albo 2 dla tekstowego.")
    if kind == "1":
        threshold = read_int("Próg t: ")
        prime = read_int("Liczba pierwsza p: ")
    shares = read_shares(text_mode=kind == "2")
    new_x = read_int("Współrzędna x nowego uczestnika: ")
    occupied = read_json("Zajęte x (tablica JSON, np. [1, 2, 3, 4, 5], lub []): ")
    if not isinstance(occupied, list):
        raise ValueError("Zajęte współrzędne x wpisz jako tablicę JSON.")
    if kind == "1":
        share = add_number_participant(shares, threshold, prime, new_x, occupied)
    else:
        share = add_text_participant(shares, new_x, occupied)
    print("Udział nowego uczestnika:")
    print_shares([share])


MENU = """
1. Podział sekretu liczbowego
2. Odtworzenie sekretu liczbowego
3. Podział sekretu tekstowego
4. Odtworzenie sekretu tekstowego
5. Dodanie nowego uczestnika
6. Demonstracja
7. Wyjście
"""


def main() -> None:
    """Obsługuj menu, aż użytkownik wybierze wyjście lub zakończy wejście."""
    actions = {
        "1": split_number_menu,
        "2": recover_number_menu,
        "3": split_text_menu,
        "4": recover_text_menu,
        "5": add_participant_menu,
        "6": demonstrate,
    }
    while True:
        try:
            print(MENU)
            choice = input("Wybierz opcję: ").strip()
            if choice == "7":
                return
            if choice not in actions:
                print("Wybierz numer od 1 do 7.")
                continue
            actions[choice]()
        except ValueError as error:
            print(f"Błąd: {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            return


if __name__ == "__main__":
    main()
