from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure


class Visualization:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def plot_hamming(
        self,
        name: str,
        message_distances: np.ndarray,
        avalanche_distances: np.ndarray,
        expected: float,
    ) -> None:
        figure, axes = plt.subplots(
            2, 1, figsize=(10, 6), sharex=True, sharey=True, layout="constrained"
        )
        figure.suptitle(f"Odległość Hamminga – {name}")
        for axis, distances, title in zip(
            axes,
            (message_distances, avalanche_distances),
            ("Wiadomość i jej skrót", "Skróty wiadomości różniących się jednym bitem"),
        ):
            self._draw_series(axis, distances, expected, "Wartość oczekiwana")
            axis.set(title=title, ylabel="Odległość [bity]")
        axes[-1].set_xlabel("Numer pary")
        self._save(figure, name, "hamming")

    def plot_bit_prediction(
        self, name: str, probabilities: np.ndarray, expected: float
    ) -> None:
        figure, axis = plt.subplots(figsize=(10, 4), layout="constrained")
        self._draw_series(
            axis, probabilities * 100, expected * 100, "Wartość oczekiwana", line=True
        )
        axis.set(
            title=f"Predykcja bitów – {name}",
            xlabel="Pozycja bitu",
            ylabel="Udział jedynek [%]",
        )
        self._save(figure, name, "predykcja")

    def plot_runs(self, name: str, absolute_z: np.ndarray, critical_z: float) -> None:
        figure, axis = plt.subplots(figsize=(10, 4), layout="constrained")
        self._draw_series(axis, absolute_z, critical_z, "Wartość krytyczna")
        axis.set(
            title=f"Test serii Walda–Wolfowitza – {name}",
            xlabel="Numer skrótu",
            ylabel="|Z| [bez jednostki]",
        )
        self._save(figure, name, "serie")

    @staticmethod
    def _draw_series(
        axis: Axes,
        values: np.ndarray,
        reference: float,
        reference_label: str,
        line: bool = False,
    ) -> None:
        positions = np.arange(1, values.size + 1)
        if line:
            axis.plot(positions, values, color="#21618c", linewidth=0.9)
        else:
            axis.scatter(positions, values, color="#21618c", s=4, alpha=0.35, linewidths=0)
        label = f"{reference_label} ({reference:g})".replace(".", ",")
        axis.axhline(reference, color="#a12a23", linestyle="--", label=label)
        axis.set_xlim(0, values.size + 1)
        axis.grid(axis="y", alpha=0.25)
        axis.legend(loc="upper right")

    def _save(self, figure: Figure, name: str, test: str) -> None:
        filename = f"{name.lower()}_{test}.png"
        figure.savefig(self.output_dir / filename, dpi=150)
        plt.close(figure)
