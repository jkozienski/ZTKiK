from dataclasses import dataclass
from enum import StrEnum

import numpy as np
from numpy.typing import NDArray

from config import MAX_ROUNDS, PAYOFF_TOLERANCE
from model import Parameters


class Termination(StrEnum):
    STABLE = "STABLE"
    CYCLE = "CYCLE"
    MAX_ROUNDS = "MAX_ROUNDS"


@dataclass(frozen=True)
class Round:
    number: int
    defense: int
    attack: int
    next_defense: int
    probability: float
    defender_payoff: float
    attacker_payoff: float


@dataclass(frozen=True)
class SimulationResult:
    history: tuple[Round, ...]
    termination: Termination
    cycle: tuple[Round, ...] = ()


def maximizing_indices(payoffs: NDArray[np.float64]) -> NDArray[np.intp]:
    return np.flatnonzero(payoffs.max() - payoffs <= PAYOFF_TOLERANCE)


def simulate(
    parameters: Parameters,
    defender_payoffs: NDArray[np.float64],
    attacker_payoffs: NDArray[np.float64],
    max_rounds: int = MAX_ROUNDS,
) -> SimulationResult:
    if max_rounds < 1:
        raise ValueError("Limit rund musi być dodatni.")

    defense = int(np.argmin(parameters.defense_costs))
    history: list[Round] = []
    visited: dict[int, int] = {}

    for number in range(1, max_rounds + 1):
        visited[defense] = len(history)
        candidates = maximizing_indices(attacker_payoffs[:, defense])
        preferred = maximizing_indices(defender_payoffs[candidates, defense])
        attack = int(candidates[preferred[0]])
        next_defense = int(maximizing_indices(defender_payoffs[attack, :])[0])

        history.append(Round(
            number=number,
            defense=defense,
            attack=attack,
            next_defense=next_defense,
            probability=float(parameters.probabilities[attack, defense]),
            defender_payoff=float(defender_payoffs[attack, defense]),
            attacker_payoff=float(attacker_payoffs[attack, defense]),
        ))

        if next_defense == defense:
            return SimulationResult(tuple(history), Termination.STABLE)

        # Aktualna obrona jednoznacznie wyznacza parę strategii w rundzie.
        if next_defense in visited:
            cycle = tuple(history[visited[next_defense]:])
            return SimulationResult(tuple(history), Termination.CYCLE, cycle)

        defense = next_defense

    return SimulationResult(tuple(history), Termination.MAX_ROUNDS)
