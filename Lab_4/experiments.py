from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from config import BASE_EXPERIMENTS, SEED
from model import Parameters, calculate_payoffs, generate_parameters
from simulation import SimulationResult, simulate


@dataclass(frozen=True)
class Experiment:
    identifier: str
    description: str
    parameters: Parameters
    defender_payoffs: NDArray[np.float64]
    attacker_payoffs: NDArray[np.float64]
    result: SimulationResult


def run_experiment(identifier: str, description: str, parameters: Parameters) -> Experiment:
    defender_payoffs, attacker_payoffs = calculate_payoffs(parameters)
    result = simulate(parameters, defender_payoffs, attacker_payoffs)
    return Experiment(identifier, description, parameters, defender_payoffs, attacker_payoffs, result)


def run_base_experiments() -> list[Experiment]:
    rng = np.random.default_rng(SEED)
    return [
        run_experiment(str(number), f"Eksperyment {number:02d}", generate_parameters(rng))
        for number in range(1, BASE_EXPERIMENTS + 1)
    ]


def run_sensitivity(reference: Parameters) -> list[Experiment]:
    variants = (
        ("E0", "Scenariusz referencyjny", None, 1.0),
        ("E1", "Wartość zasobu × 1,50", "value", 1.50),
        ("E2", "Koszty zabezpieczeń × 1,50", "defense_costs", 1.50),
        ("E3", "Koszty ataków × 1,50", "attack_costs", 1.50),
        ("E4", "Zysk atakującego × 1,50", "gain", 1.50),
        ("E5", "Prawdopodobieństwa sukcesu × 0,70", "probabilities", 0.70),
    )
    results = []
    for identifier, description, parameter_name, factor in variants:
        fields = {
            "value": reference.value,
            "gain": reference.gain,
            "attack_costs": reference.attack_costs.copy(),
            "defense_costs": reference.defense_costs.copy(),
            "probabilities": reference.probabilities.copy(),
        }
        if parameter_name is not None:
            fields[parameter_name] *= factor
        results.append(run_experiment(identifier, description, Parameters(**fields)))
    return results
