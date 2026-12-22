from unittest import TestCase

from findings.checks.paired_surveys import runs


class Runs(TestCase):
    def test_each_run_is_followed_by_its_copy(self):
        self.assertEqual(runs([1, 2, 3, 1, 2, 3, 4, 4, 5, 6, 5, 6]), [(0, 3), (6, 1), (8, 2)])
        self.assertEqual(runs([7, 7, 7, 7]), [(0, 2)])

    def test_a_row_without_a_copy_is_not_passed_over(self):
        for rows in ([1, 2, 1, 2, 3], [1, 2, 3, 1, 3, 2]):
            with self.assertRaises(ValueError):
                runs(rows)
