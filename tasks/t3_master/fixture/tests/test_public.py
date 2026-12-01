import os
import sys
import unittest
from pathlib import Path

ROOT = Path(os.environ["GVA_WORK"]) if os.environ.get("GVA_WORK") else Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from master import mix_and_master  # noqa: E402


class PublicTests(unittest.TestCase):
    def test_length_matches_the_longer_stem(self):
        out = mix_and_master([1.0, 0.0], [0.0, 1.0, 0.0])
        self.assertEqual(len(out), 3)

    def test_rejects_other_sample_rates(self):
        with self.assertRaises(ValueError):
            mix_and_master([1.0], [1.0], sample_rate=16000)


if __name__ == "__main__":
    unittest.main()
