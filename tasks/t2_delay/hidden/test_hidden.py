import unittest

from codec_delay import flatten_delay, shift_targets


class HiddenTests(unittest.TestCase):
    def test_short_length_drops_the_tail(self):
        self.assertEqual(flatten_delay([[1, 9], [3, 9]], 1), [1, 3, -100, -100])

    def test_zero_length_is_all_padding(self):
        self.assertEqual(flatten_delay([[7, 7], [8, 8]], 0), [-100, -100, -100, -100])

    def test_length_validation(self):
        with self.assertRaises(ValueError):
            flatten_delay([[1, 2], [3, 4]], 3)
        with self.assertRaises(ValueError):
            flatten_delay([[1, 2], [3]], 1)

    def test_prompt_boundaries(self):
        tokens = [10, 11, 12, 13, -100]
        _, targets = shift_targets(tokens, 1)
        self.assertEqual(targets, [11, 12, 13, -100])
        _, targets = shift_targets(tokens, 3)
        self.assertEqual(targets, [-100, -100, 13, -100])
        _, targets = shift_targets(tokens, 5)
        self.assertEqual(targets, [-100, -100, -100, -100])

    def test_inputs_do_not_alias_and_prompt_len_is_checked(self):
        tokens = [10, 11, 12]
        inputs, _ = shift_targets(tokens, 0)
        inputs[0] = 999
        self.assertEqual(tokens[0], 10)
        with self.assertRaises(ValueError):
            shift_targets(tokens, -1)
        with self.assertRaises(ValueError):
            shift_targets([1], 0)


if __name__ == "__main__":
    unittest.main()
