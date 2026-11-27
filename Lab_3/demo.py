"""Uruchom przykładowy podział i rekonstrukcję sekretów bez wpisywania danych."""

from shamir import (
    add_number_participant,
    add_text_participant,
    recover_number,
    recover_text,
    split_number,
    split_text,
)


def demonstrate_number(threshold: int, participants: int) -> None:
    """Pokaż udziały liczby i rekonstrukcję z nowym uczestnikiem."""
    secret, prime = 5, 17
    print("\n=== Przykład 1. Sekret liczbowy ===")
    print(f"Sekret wejściowy S = {secret}, moduł p = {prime}.")

    shares = split_number(secret, threshold, participants, prime)
    print("Dealer przekazuje każdemu uczestnikowi parę [x, y] oraz parametry t i p.")
    for x, y in shares:
        print(f"  Uczestnik {x} otrzymuje [{x}, {y}]")

    new_x = participants + 1
    new_share = add_number_participant(
        shares[:threshold], threshold, prime, new_x, range(1, new_x)
    )
    print(f"Z pierwszych {threshold} udziałów wyznaczono f({new_x}) = {new_share[1]}.")
    print(f"Nowy uczestnik otrzymuje [{new_share[0]}, {new_share[1]}].")

    selected = [*shares[1:threshold], new_share]
    coordinates = ", ".join(str(x) for x, _ in selected)
    recovered = recover_number(selected, threshold, prime)
    print(f"Combiner używa udziałów x = {coordinates} i oblicza f(0).")
    print(f"Odtworzona liczba = {recovered}.")
    print(f"Zgodność z oryginałem: {'TAK' if recovered == secret else 'NIE'}.")


def demonstrate_text(threshold: int, participants: int) -> None:
    """Pokaż podział tekstu UTF-8 na bloki i odtworzenie napisu."""
    secret, prime = "Zażółć 😊\x00", 65537
    print("\n=== Przykład 2. Sekret tekstowy ===")
    print(f"Sekret wejściowy = {secret!r}, moduł p = {prime}.")

    shares = split_text(secret, threshold, participants, prime)
    first = shares[0]
    print(f"Zapis UTF-8 ma {first['original_length']} bajtów.")
    print(f"Liczba bloków = {len(first['blocks'])}, rozmiar bloku = {first['block_size']} B.")
    print("Każdy uczestnik otrzymuje swoje x, listę wartości y i parametry tekstu.")
    for share in shares:
        print(f"  x = {share['x']}  |  {share['blocks']}")

    new_x = participants + 1
    new_share = add_text_participant(shares[:threshold], new_x, range(1, new_x))
    print(f"Z pierwszych {threshold} udziałów wyznaczono wartości bloków w x = {new_x}.")
    print(f"  x = {new_share['x']}  |  {new_share['blocks']}")

    selected = [*shares[1:threshold], new_share]
    coordinates = ", ".join(str(share["x"]) for share in selected)
    recovered = recover_text(selected)
    print(f"Combiner używa udziałów x = {coordinates}, odtwarza bloki i dekoduje UTF-8.")
    print(f"Odtworzony tekst = {recovered!r}.")
    print(f"Zgodność z oryginałem: {'TAK' if recovered == secret else 'NIE'}.")


def demonstrate() -> None:
    """Uruchom pokaz schematu (3, 5) dla liczby i tekstu."""
    threshold, participants = 3, 5
    print(f"\nSchemat Shamira. Próg t = {threshold}, liczba uczestników n = {participants}.")
    print(f"Do odtworzenia sekretu wystarczy dowolny komplet {threshold} poprawnych udziałów.")
    demonstrate_number(threshold, participants)
    demonstrate_text(threshold, participants)


if __name__ == "__main__":
    demonstrate()
