import unittest

from boyer_moore_majority_vote_utils import MajorityVoteCounter, majority_vote


class MajorityVoteFunctionTests(unittest.TestCase):
    def test_clear_majority(self):
        self.assertEqual(majority_vote([1, 1, 1, 2, 3]), (1, 3))

    def test_majority_at_exact_half_is_not_majority(self):
        # 3 out of 6 is exactly half; the strict > half rule must reject it.
        self.assertEqual(majority_vote([1, 1, 1, 2, 2, 2]), (None, 0))

    def test_majority_by_one(self):
        self.assertEqual(majority_vote([1, 1, 2]), (1, 2))

    def test_no_majority(self):
        self.assertEqual(majority_vote([1, 2, 3, 4]), (None, 0))

    def test_empty_input(self):
        self.assertEqual(majority_vote([]), (None, 0))

    def test_single_element(self):
        self.assertEqual(majority_vote([42]), (42, 1))

    def test_unhashable_elements(self):
        # The streaming counter does not hash, and verification uses ==.
        self.assertEqual(majority_vote([[1], [1], [2]]), ([1], 2))

    def test_generator_input(self):
        self.assertEqual(majority_vote(x for x in [7, 7, 7, 8]), (7, 3))

    def test_all_same(self):
        self.assertEqual(majority_vote(["a"] * 10), ("a", 10))

    def test_str_elements(self):
        self.assertEqual(majority_vote(["x", "y", "x"]), ("x", 2))

    def test_none_is_a_valid_element(self):
        # None is a legitimate element, not a sentinel for "no majority".
        self.assertEqual(majority_vote([None, None, 1]), (None, 2))


class MajorityVoteCounterTests(unittest.TestCase):
    def test_candidate_after_stream(self):
        counter = MajorityVoteCounter()
        for value in [3, 3, 4, 3, 5]:
            counter.add(value)
        self.assertEqual(counter.candidate, 3)
        self.assertEqual(counter.total, 5)
        self.assertEqual(counter.count, 1)

    def test_count_is_vote_balance_not_frequency(self):
        # 1 appears 3 times but pairs with 2 twice, so the balance is 1.
        counter = MajorityVoteCounter()
        counter.extend([1, 2, 1, 2, 1])
        self.assertEqual(counter.candidate, 1)
        self.assertEqual(counter.count, 1)

    def test_empty_counter(self):
        counter = MajorityVoteCounter()
        self.assertIsNone(counter.candidate)
        self.assertEqual(counter.count, 0)
        self.assertEqual(counter.total, 0)

    def test_first_element_seeds_counter(self):
        counter = MajorityVoteCounter("seed")
        self.assertEqual(counter.candidate, "seed")
        self.assertEqual(counter.count, 1)
        self.assertEqual(counter.total, 1)

    def test_unhashable_elements_are_supported(self):
        counter = MajorityVoteCounter()
        counter.extend([[1], [1], [2]])
        self.assertEqual(counter.candidate, [1])
        self.assertEqual(counter.count, 1)

    def test_candidate_can_be_none(self):
        counter = MajorityVoteCounter()
        counter.extend([None, None, 1])
        self.assertIsNone(counter.candidate)
        self.assertEqual(counter.count, 1)

    def test_unverified_candidate_when_no_majority(self):
        # The raw counter always names a candidate; verification is the
        # caller's job.  This documents that contract.
        counter = MajorityVoteCounter()
        counter.extend([1, 2, 3])
        self.assertIsNotNone(counter.candidate)


if __name__ == "__main__":
    unittest.main()
