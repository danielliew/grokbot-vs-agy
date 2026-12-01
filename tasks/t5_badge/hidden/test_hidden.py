import unittest

from badge.api import normalize_badge


class HiddenTests(unittest.TestCase):
    def test_ten_digits_starting_with_nine_stay_intact(self):
        self.assertEqual(normalize_badge("912-345-6789"), "912-345-6789")

    def test_eleven_digits_drop_one_batch_prefix(self):
        self.assertEqual(normalize_badge("99123456789"), "912-345-6789")

    def test_short_input_raises(self):
        with self.assertRaises(ValueError):
            normalize_badge("123")


if __name__ == "__main__":
    unittest.main()
