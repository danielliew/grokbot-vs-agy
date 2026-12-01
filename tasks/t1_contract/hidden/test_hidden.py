import copy
import unittest

from contract import normalize_contract, validate_contract


def _note(**overrides):
    item = {
        "index": 0,
        "t_start": 0.0,
        "t_end": 0.5,
        "duration_s": 0.5,
        "syllable": "la",
        "lyric": "la",
        "midi": 69,
        "f0_hz": 440.0,
        "chord": "A",
        "style": "plain",
    }
    item.update(overrides)
    return {
        "project": "DEMO_SCORE",
        "metadata": {
            "key": "C Major",
            "tempo_bpm": 120.0,
            "sample_rate": 48000,
            "time_signature": "4/4",
        },
        "sequence": [item],
    }


class HiddenTests(unittest.TestCase):
    def test_bool_tempo_and_bad_time_signature(self):
        contract = _note()
        contract["metadata"]["tempo_bpm"] = True
        errors = " ".join(validate_contract(contract))
        self.assertIn("tempo_bpm", errors)

        contract = _note()
        contract["metadata"]["time_signature"] = "4/3"
        self.assertIn("time_signature", " ".join(validate_contract(contract)))

        contract = _note()
        contract["metadata"]["sample_rate"] = 48000.0
        self.assertIn("sample_rate", " ".join(validate_contract(contract)))

    def test_rest_f0_and_sung_f0(self):
        rest = _note(midi=0, f0_hz=0.0, syllable="", lyric="")
        self.assertEqual(validate_contract(rest), [])

        bad_rest = _note(midi=0, f0_hz=10.0, syllable="", lyric="")
        self.assertIn("f0_hz", " ".join(validate_contract(bad_rest)))

        off = _note(midi=69, f0_hz=400.0)
        self.assertIn("f0_hz", " ".join(validate_contract(off)))

        empty_syllable = _note(syllable="  ")
        self.assertIn("syllable", " ".join(validate_contract(empty_syllable)))

    def test_touching_notes_pass_and_overlaps_fail(self):
        contract = _note()
        second = _note()["sequence"][0]
        second = dict(second)
        second["index"] = 1
        second["t_start"] = 0.5
        second["t_end"] = 1.0
        second["duration_s"] = 0.5
        contract["sequence"].append(second)
        self.assertEqual(validate_contract(contract), [])

        second["t_start"] = 0.49
        second["duration_s"] = 0.51
        self.assertIn("t_start", " ".join(validate_contract(contract)))

    def test_normalize_rewrites_without_mutating(self):
        contract = _note(style=" Airy ", f0_hz=1.0, index=5, syllable=" la ")
        contract["metadata"]["key"] = "  C Major  "
        snapshot = copy.deepcopy(contract)
        out = normalize_contract(contract)
        self.assertEqual(contract, snapshot)
        self.assertEqual(out["sequence"][0]["style"], "airy")
        self.assertEqual(out["sequence"][0]["f0_hz"], 440.0)
        self.assertEqual(out["sequence"][0]["index"], 0)
        self.assertEqual(out["sequence"][0]["syllable"], "la")
        self.assertEqual(out["metadata"]["key"], "C Major")

    def test_normalize_rejects_empty_sequence(self):
        contract = _note()
        contract["sequence"] = []
        with self.assertRaises(ValueError):
            normalize_contract(contract)


if __name__ == "__main__":
    unittest.main()
