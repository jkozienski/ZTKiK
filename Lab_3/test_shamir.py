"""Testy jednostkowe schematu i walidacji udziałów."""

from itertools import combinations
import json
import unittest
from unittest.mock import call, patch

from shamir import (
    add_number_participant,
    add_text_participant,
    evaluate_polynomial,
    is_prime,
    recover_number,
    recover_text,
    split_number,
    split_text,
)


class NumberTests(unittest.TestCase):
    def setUp(self):
        self.shares = split_number(5, 3, 5, 17)

    def test_exact_threshold(self):
        self.assertEqual(recover_number(self.shares[:3], 3, 17), 5)

    def test_all_threshold_combinations(self):
        for shares in combinations(self.shares, 3):
            with self.subTest(shares=shares):
                self.assertEqual(recover_number(shares, 3, 17), 5)

    def test_above_threshold(self):
        for count in (4, 5):
            with self.subTest(count=count):
                self.assertEqual(recover_number(self.shares[:count], 3, 17), 5)

    def test_below_threshold(self):
        with self.assertRaisesRegex(ValueError, "Za mało udziałów"):
            recover_number(self.shares[:2], 3, 17)

    def test_boundary_secrets(self):
        for secret in (0, 1, 5, 16):
            with self.subTest(secret=secret):
                shares = split_number(secret, 3, 5, 17)
                self.assertEqual(recover_number(shares[1:4], 3, 17), secret)
        self.assertEqual(recover_number(split_number(2, 2, 2, 3), 2, 3), 2)

    def test_known_polynomial_and_lagrange(self):
        expected = [(1, 10), (2, 4), (3, 4), (4, 10), (5, 5)]
        self.assertEqual([(x, evaluate_polynomial([5, 2, 3], x, 17)) for x in range(1, 6)], expected)
        self.assertEqual(recover_number(expected[:3], 3, 17), 5)
        self.assertEqual(add_number_participant(expected[:3], 3, 17, 6), (6, 6))

    def test_highest_coefficient_is_nonzero(self):
        with patch("shamir.secrets.randbelow", return_value=0) as draw:
            shares = split_number(5, 3, 5, 17)
        self.assertEqual(draw.call_args_list, [call(17), call(16)])
        self.assertEqual(shares, [(x, (5 + x * x) % 17) for x in range(1, 6)])

    def test_invalid_dealer_parameters(self):
        for secret, threshold, participants, prime in (
            (5, 1, 5, 17), (5, 6, 5, 17), (5, 3, 17, 17),
            (5, 3, 5.0, 17), (5, True, 5, 17), (-1, 3, 5, 17),
            (17, 3, 5, 17), (False, 3, 5, 17), (5, 3, 5, 15),
        ):
            with self.subTest(arguments=(secret, threshold, participants, prime)):
                with self.assertRaises(ValueError):
                    split_number(secret, threshold, participants, prime)

    def test_invalid_number_shares(self):
        for extra in ((0, 1), (17, 1), (4, -1), (4, 17), (4, True), (4,), (1, 2)):
            with self.subTest(extra=extra):
                with self.assertRaises(ValueError):
                    recover_number([*self.shares[:3], extra], 3, 17)

    def test_new_participant(self):
        with patch("shamir._new_polynomial", side_effect=AssertionError("Ponowne losowanie")):
            new_share = add_number_participant(self.shares[:3], 3, 17, 6, range(1, 6))
        self.assertEqual(new_share[0], 6)
        self.assertEqual(recover_number([self.shares[1], self.shares[4], new_share], 3, 17), 5)

    def test_new_participant_rejects_invalid_or_occupied_x(self):
        for new_x in (0, 17, 1, 5):
            with self.subTest(new_x=new_x):
                with self.assertRaises(ValueError):
                    add_number_participant(self.shares[:3], 3, 17, new_x, {4, 5})
        with self.assertRaisesRegex(ValueError, "już zajęta"):
            add_number_participant(self.shares, 3, 17, 5)
        with self.assertRaisesRegex(ValueError, "Za mało udziałów"):
            add_number_participant(self.shares[:2], 3, 17, 6)

    def test_large_prime_and_secret(self):
        prime = 2**127 - 1
        self.assertTrue(is_prime(prime))
        self.assertFalse(is_prime(prime * prime))
        secret = prime - 2
        shares = split_number(secret, 3, 5, prime)
        self.assertEqual(recover_number(shares[2:], 3, prime), secret)

    def test_primality(self):
        for value in (-7, 0, 1, 4, 15, 561, 997**2, True, 17.0):
            with self.subTest(value=value):
                self.assertFalse(is_prime(value))
        for value in (2, 3, 17, 257, 65537):
            with self.subTest(value=value):
                self.assertTrue(is_prime(value))
        with self.assertRaisesRegex(ValueError, "liczbą pierwszą"):
            recover_number(self.shares, 3, 21)


class TextTests(unittest.TestCase):
    def test_utf8_roundtrip(self):
        examples = (
            "",
            "Tajny sekret",
            "Zażółć gęślą jaźń",
            "Hasło: ąęćłńóśźż!@#$%",
            "🙂🔑 日本語\n",
            "\x00A\x00\x00ż\x00",
            "\x00\x00",
            "Długi sekret z emoji 🔒. " * 80,
        )
        for text in examples:
            with self.subTest(text=text[:40]):
                shares = split_text(text, 3, 5, 65537)
                first = shares[0]
                self.assertEqual(first["original_length"], len(text.encode("utf-8")))
                self.assertEqual(first["block_size"], 2)
                self.assertEqual(len(first["blocks"]), (first["original_length"] + 1) // 2)
                self.assertEqual(recover_text([shares[4], shares[2], shares[0]]), text)
                self.assertEqual(recover_text(shares), text)

    def test_text_share_json_roundtrip(self):
        text = "\x00Polskie znaki: źń\x00"
        serialized = json.dumps(split_text(text, 3, 5, 65537))
        self.assertEqual(recover_text(json.loads(serialized)), text)

    def test_dynamic_block_size(self):
        for prime, size in ((257, 1), (65521, 1), (65537, 2), (2**31 - 1, 3)):
            with self.subTest(prime=prime):
                shares = split_text("Aź😊\x00", 2, 3, prime)
                self.assertEqual(shares[0]["block_size"], size)
                self.assertEqual(recover_text(shares), "Aź😊\x00")
        with self.assertRaisesRegex(ValueError, "p ≥ 257"):
            split_text("A", 2, 3, 251)

    def test_each_block_gets_independent_coefficients(self):
        with patch("shamir.secrets.randbelow", side_effect=[0, 0, 1, 1, 2, 2]) as draw:
            shares = split_text("AAAAAA", 3, 5, 65537)
        self.assertEqual(draw.call_args_list, [call(65537), call(65536)] * 3)
        self.assertEqual(shares[0]["blocks"], [0x4142, 0x4144, 0x4146])
        self.assertEqual(recover_text(shares), "AAAAAA")

    def test_empty_text_requires_threshold(self):
        shares = split_text("", 3, 5, 65537)
        self.assertEqual(shares[0]["blocks"], [])
        self.assertEqual(recover_text(shares[:3]), "")
        with self.assertRaisesRegex(ValueError, "Za mało udziałów"):
            recover_text(shares[:2])
        with self.assertRaisesRegex(ValueError, "Za mało udziałów"):
            recover_text([])
        extra = add_text_participant(shares[:3], 6, range(1, 6))
        self.assertEqual(recover_text([shares[0], shares[4], extra]), "")

    def test_metadata_of_every_share_is_checked(self):
        shares = split_text("ąbc", 3, 5, 65537)
        for key, value in (
            ("threshold", 2), ("prime", 257), ("original_length", 3), ("block_size", 1),
        ):
            with self.subTest(key=key):
                extra = {**shares[3], key: value}
                with self.assertRaisesRegex(ValueError, "Niezgodne metadane"):
                    recover_text([*shares[:3], extra])
        missing_key = dict(shares[3])
        del missing_key["threshold"]
        with self.assertRaisesRegex(ValueError, "metadane"):
            recover_text([*shares[:3], missing_key])
        with self.assertRaisesRegex(ValueError, "metadanych"):
            recover_text([{**shares[0], "original_length": -1}, *shares[1:]])

    def test_invalid_text_shares(self):
        shares = split_text("ąbc", 3, 5, 65537)
        for overrides in (
            {"x": 1}, {"x": 0}, {"x": 65537}, {"blocks": []},
            {"blocks": [0, -1]}, {"blocks": [0, 65537]}, {"blocks": [0, True]},
        ):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    recover_text([*shares[:3], {**shares[3], **overrides}])

    def test_invalid_recovered_bytes(self):
        for block, error in ((256, "liczbie bajtów"), (255, "UTF-8")):
            with self.subTest(block=block):
                shares = [
                    {
                        "x": x, "threshold": 2, "prime": 65537, "original_length": 1,
                        "block_size": 2, "blocks": [y],
                    }
                    for x, y in split_number(block, 2, 3, 65537)
                ]
                with self.assertRaisesRegex(ValueError, error):
                    recover_text(shares)

    def test_new_participant_for_multiblock_text(self):
        text = "\x00Zażółć gęślą jaźń 🔑\x00" * 20
        shares = split_text(text, 3, 5, 65537)
        with patch("shamir._new_polynomial", side_effect=AssertionError("Ponowne losowanie")):
            new_share = add_text_participant(shares[:3], 6, range(1, 6))
        self.assertGreater(len(new_share["blocks"]), 1)
        self.assertEqual(new_share["x"], 6)
        self.assertEqual(recover_text([new_share, shares[1], shares[4]]), text)

    def test_new_text_participant_validation(self):
        shares = split_text("Tajny sekret", 3, 5, 65537)
        for new_x in (0, 65537, 1, 5):
            with self.subTest(new_x=new_x):
                with self.assertRaises(ValueError):
                    add_text_participant(shares[:3], new_x, {4, 5})
        with self.assertRaisesRegex(ValueError, "Za mało udziałów"):
            add_text_participant(shares[:2], 6)
        with self.assertRaisesRegex(ValueError, "Niezgodne metadane"):
            add_text_participant([*shares[:3], {**shares[3], "prime": 257}], 6)


if __name__ == "__main__":
    unittest.main()
