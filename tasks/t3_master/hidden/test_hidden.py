import unittest

from master import mix_and_master

POCKET = 10 ** (-6.0 / 20.0)
CEILING = 10 ** (-3.0 / 20.0)


class HiddenTests(unittest.TestCase):
    def test_pocket_changes_the_accompaniment_only(self):
        out = mix_and_master([1.0, 0.0], [0.0, 1.0])
        self.assertAlmostEqual(out[1] / out[0], POCKET, places=6)

    def test_shorter_vocal_is_zero_padded(self):
        out = mix_and_master([1.0], [0.0, 0.0, 1.0])
        self.assertEqual(len(out), 3)
        self.assertAlmostEqual(out[2] / out[0], POCKET, places=6)

    def test_ceiling_limits_a_peaky_mix(self):
        out = mix_and_master([1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0], target_rms_dbfs=-3.0)
        peak = max(abs(x) for x in out)
        self.assertLessEqual(peak, CEILING * 1.0001)
        self.assertAlmostEqual(peak, CEILING, places=6)

    def test_empty_stem_raises(self):
        with self.assertRaises(ValueError):
            mix_and_master([], [1.0])

    def test_repeat_calls_match(self):
        args = ([0.2, -0.4], [0.5, 0.1, -0.2])
        self.assertEqual(mix_and_master(*args), mix_and_master(*args))


if __name__ == "__main__":
    unittest.main()
