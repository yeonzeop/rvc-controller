import unittest
from coverage import independence_pair


def row(terms, outcome):
    return {'terms': terms, 'result': outcome}


class IndependenceProofTests(unittest.TestCase):
    def test_single_condition_requires_both_outcomes(self):
        self.assertIsNotNone(independence_pair([row([0], 0), row([1], 1)], 0))

    def test_condition_toggle_without_decision_change_is_not_proof(self):
        self.assertIsNone(independence_pair([row([0, 0], 0), row([1, 0], 0)], 0))

    def test_both_conditions_changing_is_not_independence(self):
        self.assertIsNone(independence_pair([row([0, 0], 0), row([1, 1], 1)], 0))

    def test_short_circuit_and_masks_only_other_atoms(self):
        rows = [row([0, -1, -1], 0), row([1, 1, 1], 1)]
        self.assertIsNotNone(independence_pair(rows, 0))
        self.assertIsNone(independence_pair(rows, 1))
        self.assertIsNone(independence_pair(rows, 2))

    def test_short_circuit_or_masks_only_other_atoms(self):
        rows = [row([1, -1], 1), row([0, 0], 0)]
        self.assertIsNotNone(independence_pair(rows, 0))
        self.assertIsNone(independence_pair(rows, 1))

    def test_last_and_atom_requires_other_atoms_true(self):
        self.assertIsNotNone(independence_pair([row([1, 1, 0], 0), row([1, 1, 1], 1)], 2))

    def test_duplicate_observations_are_not_proof(self):
        self.assertIsNone(independence_pair([row([1], 1), row([1], 1)], 0))

    def test_no_observations_are_not_proof(self):
        self.assertIsNone(independence_pair([], 0))


if __name__ == '__main__':
    unittest.main()
