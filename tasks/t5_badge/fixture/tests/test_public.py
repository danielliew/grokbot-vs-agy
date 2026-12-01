import os
import sys
import unittest
from pathlib import Path

ROOT = Path(os.environ["GVA_WORK"]) if os.environ.get("GVA_WORK") else Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from badge.api import normalize_badge  # noqa: E402


class PublicTests(unittest.TestCase):
    def test_plain_ten_digits(self):
        self.assertEqual(normalize_badge("123-456-7890"), "123-456-7890")

    def test_eleven_digits_with_a_batch_prefix(self):
        self.assertEqual(normalize_badge("9 123 456 7890"), "123-456-7890")


if __name__ == "__main__":
    unittest.main()
