import os
import sys
import unittest
from pathlib import Path

ROOT = Path(os.environ["GVA_WORK"]) if os.environ.get("GVA_WORK") else Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mini.cli import prepare_inputs  # noqa: E402
from mini.train import expand_notes, sample_mask  # noqa: E402


class PublicTests(unittest.TestCase):
    def test_default_fps_expands_one_second(self):
        self.assertEqual(expand_notes(["a"], [1.0]), ["a"] * 50)
        self.assertEqual(prepare_inputs([1.0], ["a"]), ["a"] * 50)

    def test_full_mask_returns_every_index(self):
        self.assertEqual(sample_mask(4, 1, seed=0), [0, 1, 2, 3])


if __name__ == "__main__":
    unittest.main()
