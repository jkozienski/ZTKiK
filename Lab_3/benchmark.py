"""Zmierz czas generowania i rekonstrukcji udziałów liczbowych."""

from collections.abc import Callable
from pathlib import Path
from statistics import median
from time import perf_counter

from shamir import recover_number, split_number

PRIME = 65537
SECRET = 12345
SAMPLES = 51
GENERATION_THRESHOLD = 3
RECONSTRUCTION_PARTICIPANTS = 1000


def median_ms(operation: Callable[[], object]) -> float:
    """Zwróć medianę czasów powtórzeń w milisekundach."""
    operation()
    samples = []
    for _ in range(SAMPLES):
        start = perf_counter()
        operation()
        samples.append((perf_counter() - start) * 1000)
    return median(samples)


def measure_generation() -> list[tuple[int, float]]:
    """Zmierz generowanie udziałów dla rosnącego n i stałego t."""
    results = []
    for participants in (10, 100, 500, 1000):
        elapsed = median_ms(lambda: split_number(SECRET, GENERATION_THRESHOLD, participants, PRIME))
        results.append((participants, elapsed))
    return results


def measure_reconstruction() -> list[tuple[int, float]]:
    """Zmierz rekonstrukcję z dokładnie t udziałów przy stałym n."""
    results = []
    for threshold in (2, 5, 10, 20, 50):
        shares = split_number(SECRET, threshold, RECONSTRUCTION_PARTICIPANTS, PRIME)
        selected = shares[:threshold]
        if recover_number(selected, threshold, PRIME) != SECRET:
            raise RuntimeError("Nie udało się odtworzyć sekretu przed pomiarem.")
        elapsed = median_ms(lambda: recover_number(selected, threshold, PRIME))
        results.append((threshold, elapsed))
    return results


def print_table(parameter: str, results: list[tuple[int, float]]) -> None:
    """Wypisz zebrane mediany w formacie tabeli Markdown."""
    print(f"| {parameter} | Mediana [ms] |")
    print("|---:|---:|")
    for value, elapsed in results:
        print(f"| {value} | {elapsed:.6f} |")


def save_plots(generation: list[tuple[int, float]], reconstruction: list[tuple[int, float]]) -> None:
    """Zapisz wykresy PNG, jeśli Matplotlib jest dostępny."""
    try:
        import matplotlib
    except ModuleNotFoundError as error:
        if error.name != "matplotlib":
            raise
        print("\nMatplotlib jest opcjonalny. Pomiary wyświetlono w tabelach.")
        return
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    directory = Path(__file__).resolve().parent / "wykresy"
    directory.mkdir(exist_ok=True)
    plots = (
        (generation, f"Generowanie udziałów (t = {GENERATION_THRESHOLD})", "Liczba udziałów n", "generowanie.png"),
        (reconstruction, f"Rekonstrukcja (n = {RECONSTRUCTION_PARTICIPANTS})", "Próg t", "rekonstrukcja.png"),
    )
    for results, title, label, filename in plots:
        parameters, times = zip(*results)
        figure, axes = plt.subplots(figsize=(7, 4), layout="constrained")
        axes.plot(parameters, times, marker="o", color="#135c82", linewidth=2)
        axes.set(title=title, xlabel=label, ylabel="Mediana czasu [ms]", xticks=parameters)
        axes.set_ylim(bottom=0)
        axes.grid(axis="y", alpha=0.3)
        figure.savefig(directory / filename, dpi=160)
        plt.close(figure)
    print(f"Zapisano wykresy w katalogu {directory.name}.")


def main() -> None:
    """Wykonaj oba pomiary, wypisz wyniki i zapisz wykresy."""
    print(f"Mediany z {SAMPLES} powtórzeń dla p = {PRIME}, S = {SECRET}.")
    generation = measure_generation()
    reconstruction = measure_reconstruction()
    print(f"\nGenerowanie przy t = {GENERATION_THRESHOLD}\n")
    print_table("n", generation)
    print(f"\nRekonstrukcja przy n = {RECONSTRUCTION_PARTICIPANTS}\n")
    print_table("t", reconstruction)
    save_plots(generation, reconstruction)


if __name__ == "__main__":
    main()
