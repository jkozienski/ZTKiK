import numpy as np


class HammingDistanceTest:
    @staticmethod
    def run(first_bits: np.ndarray, second_bits: np.ndarray) -> np.ndarray:
        differences = np.bitwise_xor(first_bits, second_bits)
        return differences.sum(axis=1)
