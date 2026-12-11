from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator

from config import ATTACK_IDS, ATTACK_STRATEGIES, DEFENSE_IDS, DEFENSE_STRATEGIES
from experiments import Experiment
from simulation import Termination

DEFENDER_COLOR = "#215b8f"
ATTACKER_COLOR = "#bb542a"


def strategy_counts(experiments: list[Experiment]) -> tuple[Counter[str], Counter[str]]:
    rounds = [round_ for experiment in experiments for round_ in experiment.result.history]
    attacks = Counter(ATTACK_IDS[round_.attack] for round_ in rounds)
    defenses = Counter(DEFENSE_IDS[round_.defense] for round_ in rounds)
    return attacks, defenses


def summarize(experiment: Experiment) -> dict:
    result = experiment.result
    last = result.history[-1]
    return {
        "eksperyment": experiment.identifier,
        "obrona_poczatkowa": DEFENSE_IDS[result.history[0].defense],
        "obrona_ostatnia": DEFENSE_IDS[last.defense],
        "atak_ostatni": ATTACK_IDS[last.attack],
        "h1_ostatnia_pkt": last.defender_payoff,
        "h2_ostatnia_pkt": last.attacker_payoff,
        "liczba_rund": len(result.history),
        "przyczyna": result.termination.value,
        "dlugosc_cyklu": len(result.cycle),
        "cykl": " -> ".join(
            f"({ATTACK_IDS[round_.attack]}, {DEFENSE_IDS[round_.defense]})"
            for round_ in result.cycle
        ),
    }


def save_tables(base: list[Experiment], sensitivity: list[Experiment], directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    experiments = base + sensitivity
    parameters, history = [], []
    matrices = {"P": [], "H1": [], "H2": []}

    for experiment in experiments:
        model = experiment.parameters
        parameters.append({
            "eksperyment": experiment.identifier,
            "opis": experiment.description,
            "Val_pkt": model.value,
            "Gain_pkt": model.gain,
            **{f"CostAttack_{key}_pkt": cost for key, cost in zip(ATTACK_IDS, model.attack_costs)},
            **{f"CostDef_{key}_pkt": cost for key, cost in zip(DEFENSE_IDS, model.defense_costs)},
        })
        for name, matrix in (
            ("P", model.probabilities),
            ("H1", experiment.defender_payoffs),
            ("H2", experiment.attacker_payoffs),
        ):
            for attack, row in zip(ATTACK_IDS, matrix):
                matrices[name].append({
                    "eksperyment": experiment.identifier,
                    "atak": attack,
                    **dict(zip(DEFENSE_IDS, row)),
                })
        for round_ in experiment.result.history:
            history.append({
                "eksperyment": experiment.identifier,
                "runda": round_.number,
                "obrona": DEFENSE_IDS[round_.defense],
                "atak": ATTACK_IDS[round_.attack],
                "nastepna_obrona": DEFENSE_IDS[round_.next_defense],
                "p_sukcesu": round_.probability,
                "h1_pkt": round_.defender_payoff,
                "h2_pkt": round_.attacker_payoff,
            })

    base_summary = pd.DataFrame(summarize(experiment) for experiment in base)
    sensitivity_summary = pd.DataFrame({
        **summarize(experiment), "opis": experiment.description,
    } for experiment in sensitivity)
    reference = sensitivity_summary.iloc[0]
    for column in ("h1_ostatnia_pkt", "h2_ostatnia_pkt", "liczba_rund"):
        sensitivity_summary[f"roznica_{column}_wzgledem_E0"] = sensitivity_summary[column] - reference[column]

    history_table = pd.DataFrame(history)
    base_history = history_table[history_table["eksperyment"].isin(base_summary["eksperyment"])]
    all_rounds = len(base_history)
    attacks, defenses = strategy_counts(base)
    frequencies = [
        {
            "gracz": player,
            "strategia": key,
            "nazwa": name,
            "liczba_wyborow": counts[key],
            "udzial_rund": counts[key] / all_rounds,
        }
        for player, strategies, counts in (
            ("Atakujący", ATTACK_STRATEGIES, attacks),
            ("Obrońca", DEFENSE_STRATEGIES, defenses),
        )
        for key, name in strategies.items()
    ]
    terminations = base_summary["przyczyna"].value_counts()
    statistics = pd.DataFrame([{
        "liczba_eksperymentow": len(base),
        "liczba_rund_lacznie": all_rounds,
        **{reason.value: terminations.get(reason.value, 0) for reason in Termination},
        "srednia_liczba_rund": base_summary["liczba_rund"].mean(),
        "srednia_h1_ostatnia_pkt": base_summary["h1_ostatnia_pkt"].mean(),
        "srednia_h2_ostatnia_pkt": base_summary["h2_ostatnia_pkt"].mean(),
        "srednia_h1_wszystkie_rundy_pkt": base_history["h1_pkt"].mean(),
        "srednia_h2_wszystkie_rundy_pkt": base_history["h2_pkt"].mean(),
    }])

    tables = {
        "parametry": pd.DataFrame(parameters),
        **{name: pd.DataFrame(rows) for name, rows in matrices.items()},
        "historia_rund": history_table,
        "eksperymenty_podstawowe": base_summary,
        "czestotliwosci": pd.DataFrame(frequencies),
        "statystyki_podstawowe": statistics,
        "analiza_wrazliwosci": sensitivity_summary,
    }
    for name, table in tables.items():
        table.to_csv(directory / f"{name}.csv", index=False, encoding="utf-8-sig", lineterminator="\n")


def save_figure(figure, path: Path) -> None:
    try:
        figure.savefig(path, dpi=150)
    finally:
        plt.close(figure)


def plot_matrices(experiment: Experiment, payoff_limit: float, path: Path) -> None:
    figure, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    figure.suptitle(experiment.description)
    panels = (
        (experiment.parameters.probabilities, "Prawdopodobieństwo sukcesu", "[0–1]", "viridis", 0, 1, ".2f"),
        (experiment.defender_payoffs, "Wypłata obrońcy H1", "Punkty", "RdBu", -payoff_limit, payoff_limit, ".1f"),
        (experiment.attacker_payoffs, "Wypłata atakującego H2", "Punkty", "RdBu", -payoff_limit, payoff_limit, ".1f"),
    )
    for axis, (matrix, title, unit, cmap, lower, upper, precision) in zip(axes, panels):
        heatmap = axis.imshow(matrix, cmap=cmap, vmin=lower, vmax=upper)
        axis.set(title=title, xlabel="Zabezpieczenie", ylabel="Atak")
        axis.set_xticks(range(len(DEFENSE_IDS)), DEFENSE_IDS)
        axis.set_yticks(range(len(ATTACK_IDS)), ATTACK_IDS)
        figure.colorbar(heatmap, ax=axis, label=unit, shrink=0.82)
        for (row, column), value in np.ndenumerate(matrix):
            red, green, blue, _ = heatmap.cmap(heatmap.norm(value))
            brightness = 0.2126 * red + 0.7152 * green + 0.0722 * blue
            axis.text(column, row, format(value, precision), ha="center", va="center",
                      color="black" if brightness > 0.5 else "white", fontsize=9)
    save_figure(figure, path)


def plot_history(experiment: Experiment, path: Path) -> None:
    figure, (strategies, payoffs) = plt.subplots(2, 1, sharex=True, figsize=(8, 6), layout="constrained")
    figure.suptitle(f"{experiment.description} · {experiment.result.termination.value}")
    history = experiment.result.history
    numbers = [round_.number for round_ in history]
    attack_offset = len(DEFENSE_IDS) + 1

    strategies.plot(numbers, [r.defense for r in history], "o-", color=DEFENDER_COLOR,
                    drawstyle="steps-post", label="Bieżąca obrona")
    strategies.plot(numbers, [r.next_defense for r in history], "s--", color="#487b73",
                    markerfacecolor="none", drawstyle="steps-post", label="Następna obrona")
    strategies.plot(numbers, [attack_offset + r.attack for r in history], "o-", color=ATTACKER_COLOR,
                    drawstyle="steps-post", label="Atak")
    positions = [*range(len(DEFENSE_IDS)), *range(attack_offset, attack_offset + len(ATTACK_IDS))]
    strategies.set_yticks(positions, [*DEFENSE_IDS, *ATTACK_IDS])
    strategies.set(title="Strategie graczy", ylabel="Strategia")
    strategies.grid(axis="y", alpha=0.2)
    strategies.legend(loc="center left", bbox_to_anchor=(1, 0.5))

    payoffs.axhline(0, color="#858585", linewidth=0.8)
    payoffs.plot(numbers, [r.defender_payoff for r in history], "o-", color=DEFENDER_COLOR, label="Obrońca H1")
    payoffs.plot(numbers, [r.attacker_payoff for r in history], "o-", color=ATTACKER_COLOR, label="Atakujący H2")
    payoffs.set(title="Oczekiwane wypłaty w bieżącej parze", xlabel="Runda", ylabel="Wypłata [pkt]")
    payoffs.set_xlim(0.75, len(history) + 0.25)
    payoffs.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=10))
    payoffs.grid(axis="y", alpha=0.2)
    payoffs.legend(loc="center left", bbox_to_anchor=(1, 0.5))
    save_figure(figure, path)


def plot_counts(axis, labels, counts, color, title: str, xlabel: str, ylabel: str) -> None:
    bars = axis.bar(labels, counts, color=color)
    axis.bar_label(bars, padding=3)
    axis.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axis.margins(y=0.18)
    axis.set_axisbelow(True)
    axis.yaxis.set_major_locator(MaxNLocator(integer=True))
    axis.grid(axis="y", alpha=0.2)


def save_plots(base: list[Experiment], sensitivity: list[Experiment], directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    experiments = base + sensitivity
    payoff_limit = max(
        float(np.abs(matrix).max()) for experiment in experiments
        for matrix in (experiment.defender_payoffs, experiment.attacker_payoffs)
    )
    for experiment in experiments:
        key = experiment.identifier.zfill(2)
        plot_matrices(experiment, payoff_limit, directory / f"macierze_{key}.png")
        plot_history(experiment, directory / f"historia_{key}.png")

    figure, (attack_axis, defense_axis) = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    figure.suptitle("Częstotliwość wyboru strategii we wszystkich rundach podstawowych")
    attacks, defenses = strategy_counts(base)
    plot_counts(attack_axis, ATTACK_IDS, [attacks[key] for key in ATTACK_IDS], ATTACKER_COLOR,
                "Atakujący", "Strategia ataku", "Liczba wyborów")
    plot_counts(defense_axis, DEFENSE_IDS, [defenses[key] for key in DEFENSE_IDS], DEFENDER_COLOR,
                "Obrońca", "Strategia obrony", "Liczba wyborów")
    save_figure(figure, directory / "czestotliwosci.png")

    figure, axis = plt.subplots(figsize=(8, 4), layout="constrained")
    plot_counts(axis, [e.identifier for e in base], [len(e.result.history) for e in base], DEFENDER_COLOR,
                "Liczba rund w eksperymentach podstawowych", "Eksperyment", "Liczba rund")
    save_figure(figure, directory / "liczba_rund.png")

    figure, axis = plt.subplots(figsize=(7, 4), layout="constrained")
    terminations = Counter(e.result.termination for e in base)
    plot_counts(axis, [reason.value for reason in Termination], [terminations[reason] for reason in Termination],
                DEFENDER_COLOR, "Przyczyny zakończenia eksperymentów podstawowych",
                "Przyczyna zakończenia", "Liczba eksperymentów")
    save_figure(figure, directory / "przyczyny_zakonczenia.png")

    figure, axis = plt.subplots(figsize=(8, 4.5), layout="constrained")
    positions = np.arange(len(sensitivity))
    width = 0.36
    last_rounds = [e.result.history[-1] for e in sensitivity]
    axis.bar(positions - width / 2, [r.defender_payoff for r in last_rounds],
             width, color=DEFENDER_COLOR, label="Obrońca H1")
    axis.bar(positions + width / 2, [r.attacker_payoff for r in last_rounds],
             width, color=ATTACKER_COLOR, label="Atakujący H2")
    axis.set_xticks(positions, [e.identifier for e in sensitivity])
    axis.set(title="Analiza wrażliwości · wypłaty w ostatniej zapisanej rundzie",
             xlabel="Wariant", ylabel="Wypłata [pkt]")
    axis.axhline(0, color="#858585", linewidth=0.8)
    axis.set_axisbelow(True)
    axis.grid(axis="y", alpha=0.2)
    axis.legend(loc="upper left", bbox_to_anchor=(1, 1))
    save_figure(figure, directory / "analiza_wrazliwosci.png")
