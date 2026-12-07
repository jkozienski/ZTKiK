from math import sqrt
from pathlib import Path
from time import perf_counter

import numpy as np

from bit_prediction_test import BitPredictionTest
from data_generator import DataGenerator
from hamming_test import HammingDistanceTest
from hash_functions import AsconHash, SHA3Hash, SHA256Hash
from runs_test import RunsTest
from visualization import Visualization


MESSAGE_COUNT = 10_000
MESSAGE_BYTES = 32
EXPECTED_DISTANCE = MESSAGE_BYTES * 8 / 2
EXPECTED_ONE = 0.5
CRITICAL_Z = 1.96


def to_bit_matrix(values: list[bytes]) -> np.ndarray:
    byte_rows = np.frombuffer(b"".join(values), dtype=np.uint8).reshape(len(values), -1)
    return np.unpackbits(byte_rows, axis=1, bitorder="big")


def describe(values: np.ndarray) -> tuple[float, float, float, float]:
    if values.size == 0:
        return np.nan, np.nan, np.nan, np.nan
    deviation = values.std(ddof=1) if values.size > 1 else np.nan
    return values.min(), values.max(), values.mean(), deviation


def mean_test(mean: float, deviation: float, expected: float, count: int) -> tuple[float, str]:
    if not np.isfinite(deviation) or deviation == 0:
        return np.nan, "Nieokreślony"
    z = (mean - expected) / deviation * sqrt(count)
    return z, "Brak podstaw" if abs(z) <= CRITICAL_Z else "Odrzucono H₀"


def number(value: float, decimals: int = 4) -> str:
    if not np.isfinite(value):
        return "—"
    return f"{value:.{decimals}f}".replace(".", ",")


def print_table(title: str, headers: tuple[str, ...], rows: list[tuple[str, ...]]) -> None:
    widths = [max(map(len, column)) for column in zip(headers, *rows)]
    print(f"\n{title}")
    for index, row in enumerate((headers, *rows)):
        cells = [row[0].ljust(widths[0])]
        cells.extend(cell.rjust(width) for cell, width in zip(row[1:], widths[1:]))
        print(" | ".join(cells))
        if index == 0:
            print("-+-".join("-" * width for width in widths))


def main() -> None:
    print(f"Analiza {MESSAGE_COUNT:_} wiadomości o długości {MESSAGE_BYTES * 8} bitów"
          .replace("_", " "), flush=True)
    print("Poziom istotności α = 0,05, wartość krytyczna |Z| = 1,96", flush=True)
    messages, modified_messages = DataGenerator(MESSAGE_BYTES).generate(MESSAGE_COUNT)
    message_bits = to_bit_matrix(messages)
    output_dir = Path(__file__).resolve().parent / "results"
    plots = Visualization(output_dir)

    hamming_rows = []
    prediction_rows = []
    runs_rows = []
    timing_rows = []

    for algorithm in (SHA256Hash(), SHA3Hash(), AsconHash()):
        name = algorithm.name
        digest = algorithm.digest
        start = perf_counter()
        digests = [digest(message) for message in messages]
        elapsed = perf_counter() - start
        timing_rows.append((name, number(elapsed, 6), number(elapsed / len(digests) * 1e6)))

        digest_bits = to_bit_matrix(digests)
        modified_bits = to_bit_matrix([digest(message) for message in modified_messages])
        message_distances = HammingDistanceTest.run(message_bits, digest_bits)
        avalanche_distances = HammingDistanceTest.run(digest_bits, modified_bits)

        for variant, distances in (("1", message_distances), ("2", avalanche_distances)):
            minimum, maximum, mean, deviation = describe(distances)
            z, verdict = mean_test(mean, deviation, EXPECTED_DISTANCE, distances.size)
            hamming_rows.append((
                name, variant, number(minimum, 0), number(maximum, 0),
                number(mean), number(mean / digest_bits.shape[1] * 100),
                number(deviation), number(z), verdict,
            ))

        probabilities = BitPredictionTest.run(digest_bits)
        minimum, maximum, mean, deviation = describe(probabilities)
        z, verdict = mean_test(mean, deviation, EXPECTED_ONE, probabilities.size)
        prediction_rows.append((
            name, number(minimum * 100), number(maximum * 100), number(mean * 100),
            number(deviation * 100), number(z), verdict,
        ))

        absolute_z = np.abs(RunsTest.run(digest_bits))
        defined = absolute_z[np.isfinite(absolute_z)]
        minimum, maximum, mean, deviation = describe(defined)
        accepted = np.count_nonzero(defined <= CRITICAL_Z)
        rejected = defined.size - accepted
        undefined = absolute_z.size - defined.size
        runs_rows.append((
            name, number(minimum), number(maximum), number(mean), number(deviation),
            str(accepted), number(accepted / absolute_z.size * 100, 2),
            str(rejected), number(rejected / absolute_z.size * 100, 2), str(undefined),
        ))

        plots.plot_hamming(name, message_distances, avalanche_distances, EXPECTED_DISTANCE)
        plots.plot_bit_prediction(name, probabilities, EXPECTED_ONE)
        plots.plot_runs(name, absolute_z, CRITICAL_Z)

    print_table(
        "Odległość Hamminga (1 – wiadomość i jej skrót, 2 – efekt lawinowy)",
        ("Funkcja", "Wariant", "Min [bity]", "Maks [bity]", "Śr. [bity]", "Śr. [%]",
         "SD [bity]", "Z", "Ocena H₀"),
        hamming_rows,
    )
    print_table(
        "Predykcja bitów",
        ("Funkcja", "Min [%]", "Maks [%]", "Śr. [%]", "SD [p.p.]", "Z", "Ocena H₀"),
        prediction_rows,
    )
    print_table(
        "Test serii Walda–Wolfowitza (statystyki |Z|)",
        ("Funkcja", "Min", "Maks", "Średnia", "SD", "Nie odrz. H₀", "[%]",
         "Odrzucono H₀", "[%]", "Nieokreślone"),
        runs_rows,
    )
    print_table(
        "Czas obliczenia skrótów oryginalnych wiadomości",
        ("Funkcja", "Łącznie [s]", "Średnio [µs/skrót]"),
        timing_rows,
    )
    print("\nZapisano wykresy PNG w katalogu results/.")


if __name__ == "__main__":
    main()
