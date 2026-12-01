import os
import sys
import unittest
from pathlib import Path

ROOT = Path(os.environ["GVA_WORK"]) if os.environ.get("GVA_WORK") else Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from codec_delay import flatten_delay, shift_targets  # noqa: E402


class PublicTests(unittest.TestCase):
    def test_full_length_delay(self):
        self.assertEqual(flatten_delay([[1, 2], [3, 4]], 2), [1, 2, 3, 4])

    def test_prompt_len_zero(self):
        inputs, targets = shift_targets([10, 11, 12], 0)
        self.assertEqual(inputs, [10, 11])
        self.assertEqual(targets, [11, 12])


if __name__ == "__main__":
    unittest.main()
