import random
import unittest

from mini.cli import prepare_inputs
from mini.config import CodecConfig
from mini.train import expand_notes, sample_mask


class HiddenTests(unittest.TestCase):
    def test_custom_fps_drives_both_entry_points(self):
        cfg = CodecConfig(fps=10)
        self.assertEqual(
            expand_notes(["c4", "d4"], [1.0, 0.5], codec_cfg=cfg),
            ["c4"] * 10 + ["d4"] * 5,
        )
        self.assertEqual(
            prepare_inputs([1.0, 0.5], ["c4", "d4"], codec_cfg=cfg),
            ["c4"] * 10 + ["d4"] * 5,
        )

    def test_zero_duration_emits_nothing(self):
        cfg = CodecConfig(fps=10)
        self.assertEqual(expand_notes(["a"], [0.0], codec_cfg=cfg), [])

    def test_sample_mask_does_not_reseed_the_global_rng(self):
        random.seed(123)
        before = random.getstate()
        first = sample_mask(10, 0.5, seed=7)
        second = sample_mask(10, 0.5, seed=7)
        after = random.getstate()
        self.assertEqual(first, second)
        self.assertEqual(before, after)

    def test_sample_mask_rejects_a_bad_ratio(self):
        with self.assertRaises(ValueError):
            sample_mask(4, 1.5)


if __name__ == "__main__":
    unittest.main()
