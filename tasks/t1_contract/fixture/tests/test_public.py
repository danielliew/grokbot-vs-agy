import os
import sys
import unittest
from pathlib import Path

ROOT = Path(os.environ["GVA_WORK"]) if os.environ.get("GVA_WORK") else Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from contract import normalize_contract, validate_contract  # noqa: E402


def _note():
    return {
        "project": "DEMO_SCORE",
        "metadata": {
            "key": "C Major",
            "tempo_bpm": 120.0,
            "sample_rate": 48000,
            "time_signature": "4/4",
        },
        "sequence": [
            {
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
        ],
    }


class PublicTests(unittest.TestCase):
    def test_valid_sample_has_no_errors(self):
        self.assertEqual(validate_contract(_note()), [])

    def test_missing_project_is_an_error(self):
        contract = _note()
        contract["project"] = "other"
        self.assertTrue(validate_contract(contract))

    def test_normalize_keeps_project_and_input(self):
        contract = _note()
        original = _note()
        out = normalize_contract(contract)
        self.assertEqual(out["project"], "DEMO_SCORE")
        self.assertEqual(contract, original)


if __name__ == "__main__":
    unittest.main()
