import numpy as np


class BitPredictionTest:
    @staticmethod
    def run(digest_bits: np.ndarray) -> np.ndarray:
        return digest_bits.mean(axis=0)
