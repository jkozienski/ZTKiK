from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from config import (
    ATTACK_COST_RANGES,
    DEFENSE_COST_RANGES,
    GAIN_RANGE,
    PROBABILITY_LEVEL_MATRIX,
    PROBABILITY_LEVELS,
    VALUE_RANGE,
)


@dataclass(frozen=True)
class Parameters:
    value: float
    gain: float
    attack_costs: NDArray[np.float64]
    defense_costs: NDArray[np.float64]
    probabilities: NDArray[np.float64]


def generate_parameters(rng: np.random.Generator) -> Parameters:
    attack_min, attack_max = np.asarray(ATTACK_COST_RANGES).T
    defense_min, defense_max = np.asarray(DEFENSE_COST_RANGES).T
    probability_ranges = np.asarray([
        [PROBABILITY_LEVELS[level] for level in row]
        for row in PROBABILITY_LEVEL_MATRIX
    ])

    return Parameters(
        value=rng.uniform(*VALUE_RANGE),
        gain=rng.uniform(*GAIN_RANGE),
        attack_costs=rng.uniform(attack_min, attack_max),
        defense_costs=rng.uniform(defense_min, defense_max),
        probabilities=rng.uniform(probability_ranges[..., 0], probability_ranges[..., 1]),
    )


def calculate_payoffs(
    parameters: Parameters,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    p = parameters.probabilities
    defender = parameters.value * (1 - 2 * p) - parameters.defense_costs
    attacker = p * parameters.gain - parameters.attack_costs[:, None]
    return defender, attacker
