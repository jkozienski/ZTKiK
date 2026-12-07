import numpy as np


class RunsTest:
    @staticmethod
    def run(digest_bits: np.ndarray) -> np.ndarray:
        sample_count, bit_count = digest_bits.shape
        statistics = np.full(sample_count, np.nan)
        if bit_count < 2:
            return statistics

        runs = 1 + np.count_nonzero(digest_bits[:, 1:] != digest_bits[:, :-1], axis=1)
        ones = digest_bits.sum(axis=1, dtype=np.int64)
        zeros = bit_count - ones

        twice_product = 2 * zeros * ones
        expected = 1 + twice_product / bit_count
        variance = (twice_product * (twice_product - bit_count)) / (
            bit_count**2 * (bit_count - 1)
        )
        standard_deviation = np.sqrt(variance)
        return np.divide(
            runs - expected,
            standard_deviation,
            out=statistics,
            where=standard_deviation > 0,
        )
