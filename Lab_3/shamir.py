"""Dzielenie, odtwarzanie i rozszerzanie udziałów w schemacie Shamira."""

from collections.abc import Iterable, Sequence
from math import isqrt
import secrets

Share = tuple[int, int]
TEXT_METADATA = ("threshold", "prime", "original_length", "block_size")


def is_prime(number: int) -> bool:
    """Sprawdź pierwszość, dla dużych liczb używając 32 rund Millera–Rabina."""
    if type(number) is not int or number < 2:
        return False
    if number % 2 == 0:
        return number == 2
    if number < 1_000_000:
        return all(number % d != 0 for d in range(3, isqrt(number) + 1, 2))

    # Zapis n − 1 jako 2^s · d, gdzie d jest nieparzyste.
    d = number - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(32):
        base = secrets.randbelow(number - 3) + 2
        power = pow(base, d, number)
        if power in (1, number - 1):
            continue
        for _ in range(s - 1):
            power = (power * power) % number
            if power == number - 1:
                break
        else:
            return False
    return True


def evaluate_polynomial(coefficients: Sequence[int], x: int, prime: int) -> int:
    """Oblicz f(x) metodą Hornera, od najwyższego stopnia do wyrazu wolnego."""
    value = 0
    for coefficient in reversed(coefficients):
        value = (value * x + coefficient) % prime
    return value


def _new_polynomial(secret: int, threshold: int, prime: int) -> list[int]:
    """Wylosuj współczynniki od wyrazu wolnego do stopnia t − 1."""
    middle = [secrets.randbelow(prime) for _ in range(threshold - 2)]
    leading = 1 + secrets.randbelow(prime - 1)
    return [secret, *middle, leading]


def _validate_scheme(threshold: int, prime: int) -> None:
    """Zweryfikuj próg i ciało używane przez dealerów i combinerów."""
    if not is_prime(prime):
        raise ValueError("Moduł p musi być liczbą pierwszą.")
    if type(threshold) is not int or not 2 <= threshold < prime:
        raise ValueError("Próg t musi być liczbą całkowitą spełniającą 2 ≤ t < p.")


def _validate_dealer(threshold: int, participants: int, prime: int) -> None:
    """Zweryfikuj parametry potrzebne do rozdania n udziałów."""
    _validate_scheme(threshold, prime)
    if type(participants) is not int or not threshold <= participants < prime:
        raise ValueError("Liczba uczestników n musi spełniać t ≤ n < p.")


def _validate_x(x: int, prime: int) -> None:
    """Sprawdź zakres niezerowej współrzędnej uczestnika."""
    if type(x) is not int or not 1 <= x < prime:
        raise ValueError("Współrzędna x musi być liczbą całkowitą z zakresu 1 ≤ x < p.")


def _validate_y(y: int, prime: int) -> None:
    """Sprawdź, czy wartość udziału należy do ciała Fp."""
    if type(y) is not int or not 0 <= y < prime:
        raise ValueError("Wartość y musi być liczbą całkowitą z zakresu 0 ≤ y < p.")


def _check_share_count(count: int, threshold: int) -> None:
    if count < threshold:
        raise ValueError(f"Za mało udziałów. Potrzeba co najmniej {threshold}, podano {count}.")


def _register_x(x: int, prime: int, seen: set[int]) -> None:
    _validate_x(x, prime)
    if x in seen:
        raise ValueError(f"Powtarzająca się współrzędna x = {x}.")
    seen.add(x)


def _select_number_shares(
    shares: Sequence[Share], threshold: int, prime: int
) -> tuple[Sequence[Share], set[int]]:
    """Sprawdź wszystkie udziały i wybierz pierwszych t do interpolacji."""
    _validate_scheme(threshold, prime)
    _check_share_count(len(shares), threshold)
    seen = set()
    for share in shares:
        if not isinstance(share, (tuple, list)) or len(share) != 2:
            raise ValueError("Udział liczbowy musi być parą (x, y).")
        x, y = share
        _register_x(x, prime, seen)
        _validate_y(y, prime)
    return shares[:threshold], seen


def _lagrange_weights(xs: Sequence[int], target_x: int, prime: int) -> list[int]:
    """Oblicz wartości wielomianów bazowych Lagrange’a w punkcie target_x."""
    weights = []
    for i, x_i in enumerate(xs):
        numerator = 1
        denominator = 1
        for j, x_j in enumerate(xs):
            if j != i:
                numerator = (numerator * (target_x - x_j)) % prime
                denominator = (denominator * (x_i - x_j)) % prime
        # Powtórzone x zostały odrzucone, więc mianownik ma odwrotność w Fp.
        inverse = pow(denominator, -1, prime)
        weights.append((numerator * inverse) % prime)
    return weights


def _weighted_sum(ys: Iterable[int], weights: Sequence[int], prime: int) -> int:
    """Oblicz interpolowaną wartość z wag i odpowiadających im wartości y."""
    return sum(y * weight for y, weight in zip(ys, weights)) % prime


def _interpolate_number(shares: Sequence[Share], target_x: int, prime: int) -> int:
    """Interpoluj pojedynczy blok liczbowy w punkcie target_x."""
    xs, ys = zip(*shares)
    return _weighted_sum(ys, _lagrange_weights(xs, target_x, prime), prime)


def split_number(secret: int, threshold: int, participants: int, prime: int) -> list[Share]:
    """Wygeneruj n udziałów sekretu liczbowego dla x od 1 do n."""
    _validate_dealer(threshold, participants, prime)
    if type(secret) is not int or not 0 <= secret < prime:
        raise ValueError("Sekret S musi być liczbą całkowitą z zakresu 0 ≤ S < p.")
    coefficients = _new_polynomial(secret, threshold, prime)
    return [(x, evaluate_polynomial(coefficients, x, prime)) for x in range(1, participants + 1)]


def recover_number(shares: Sequence[Share], threshold: int, prime: int) -> int:
    """Odzyskaj sekret liczbowy jako f(0), używając pierwszych t udziałów."""
    selected, _ = _select_number_shares(shares, threshold, prime)
    return _interpolate_number(selected, 0, prime)


def _validate_new_x(new_x: int, prime: int, used: set[int], occupied_xs: Iterable[int]) -> None:
    """Sprawdź, czy x jest wolne wśród udziałów i podanych rezerwacji."""
    _validate_x(new_x, prime)
    for x in occupied_xs:
        _validate_x(x, prime)
        used.add(x)
    if new_x in used:
        raise ValueError(f"Współrzędna x = {new_x} jest już zajęta.")


def add_number_participant(
    shares: Sequence[Share],
    threshold: int,
    prime: int,
    new_x: int,
    occupied_xs: Iterable[int] = (),
) -> Share:
    """Utwórz udział liczbowy przez obliczenie f(new_x) z istniejących udziałów."""
    selected, seen = _select_number_shares(shares, threshold, prime)
    _validate_new_x(new_x, prime, seen, occupied_xs)
    return new_x, _interpolate_number(selected, new_x, prime)


def _text_block_size(prime: int) -> int:
    """Wyznacz największe k, dla którego każda sekwencja k bajtów mieści się w Fp."""
    size = (prime.bit_length() - 1) // 8
    if size == 0:
        raise ValueError("Sekret tekstowy wymaga liczby pierwszej p ≥ 257.")
    return size


def _block_count(length: int, block_size: int) -> int:
    return (length + block_size - 1) // block_size


def split_text(text: str, threshold: int, participants: int, prime: int) -> list[dict]:
    """Podziel bajty UTF-8 na bloki i zapisz ich udziały w słownikach zgodnych z JSON."""
    _validate_dealer(threshold, participants, prime)
    block_size = _text_block_size(prime)
    if not isinstance(text, str):
        raise ValueError("Sekret tekstowy musi być napisem.")
    data = text.encode("utf-8")
    shares = [
        {
            "x": x,
            "threshold": threshold,
            "prime": prime,
            "original_length": len(data),
            "block_size": block_size,
            "blocks": [],
        }
        for x in range(1, participants + 1)
    ]
    for start in range(0, len(data), block_size):
        block = int.from_bytes(data[start : start + block_size], "big")
        coefficients = _new_polynomial(block, threshold, prime)
        for share in shares:
            share["blocks"].append(evaluate_polynomial(coefficients, share["x"], prime))
    return shares


def _read_metadata(share: dict) -> tuple[int, int, int, int]:
    """Odczytaj wymagane pola całkowite udziału tekstowego."""
    if not isinstance(share, dict):
        raise ValueError("Udział tekstowy musi być obiektem JSON.")
    values = tuple(share.get(key) for key in TEXT_METADATA)
    if any(type(value) is not int for value in values):
        raise ValueError("Udział tekstowy ma brakujące lub nieprawidłowe metadane.")
    return values


def _select_text_shares(
    shares: Sequence[dict],
) -> tuple[Sequence[dict], set[int], int, int, int]:
    """Zweryfikuj wszystkie udziały tekstowe i wybierz pierwszych t."""
    if not shares:
        raise ValueError("Za mało udziałów. Podaj co najmniej t udziałów tekstowych.")
    metadata = _read_metadata(shares[0])
    threshold, prime, length, block_size = metadata
    _validate_scheme(threshold, prime)
    if length < 0 or block_size != _text_block_size(prime):
        raise ValueError("Nieprawidłowa długość danych lub rozmiar bloku w metadanych.")
    _check_share_count(len(shares), threshold)

    expected_count = _block_count(length, block_size)
    seen = set()
    for share in shares:
        if _read_metadata(share) != metadata:
            raise ValueError("Niezgodne metadane udziałów tekstowych.")
        _register_x(share.get("x"), prime, seen)
        blocks = share.get("blocks")
        if not isinstance(blocks, list) or len(blocks) != expected_count:
            raise ValueError("Nieprawidłowa liczba lub format bloków udziału tekstowego.")
        for y in blocks:
            _validate_y(y, prime)
    return shares[:threshold], seen, prime, length, block_size


def _interpolate_blocks(shares: Sequence[dict], target_x: int, prime: int) -> list[int]:
    """Interpoluj każdy blok, używając wspólnych wag dla współrzędnych x."""
    xs = [share["x"] for share in shares]
    weights = _lagrange_weights(xs, target_x, prime)
    columns = zip(*(share["blocks"] for share in shares))
    return [_weighted_sum(column, weights, prime) for column in columns]


def recover_text(shares: Sequence[dict]) -> str:
    """Odtwórz długości bloków w bajtach i zdekoduj połączone dane jako UTF-8."""
    selected, _, prime, length, block_size = _select_text_shares(shares)
    blocks = _interpolate_blocks(selected, 0, prime)
    data = bytearray()
    for index, block in enumerate(blocks):
        size = min(block_size, length - index * block_size)
        try:
            data.extend(block.to_bytes(size, "big"))
        except OverflowError as error:
            raise ValueError("Odtworzony blok nie mieści się w zadanej liczbie bajtów.") from error
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Odtworzone dane nie są poprawnym tekstem UTF-8.") from error


def add_text_participant(
    shares: Sequence[dict], new_x: int, occupied_xs: Iterable[int] = ()
) -> dict:
    """Utwórz udział tekstowy przez obliczenie f(new_x) dla każdego bloku."""
    selected, seen, prime, _, _ = _select_text_shares(shares)
    _validate_new_x(new_x, prime, seen, occupied_xs)
    return {
        "x": new_x,
        **{key: selected[0][key] for key in TEXT_METADATA},
        "blocks": _interpolate_blocks(selected, new_x, prime),
    }
