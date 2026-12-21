import unittest
from findings.checks.bogota import align


class Alignment(unittest.TestCase):
    def test_conceal_all_disputed_fields(self):
        a, b = list(range(71)), list(range(71))
        b[20] = 101
        changed = a.copy()
        for i in (0, 1, 57, 58, 61, 67, 68, 69, 70):
            changed[i] = None
        self.assertEqual(align([b, a], [changed, b]), [a, b])

    def test_fail_closed(self):
        a, b = list(range(71)), list(range(71))
        b[47] = -1
        for full, selected in (([a, a], [a]), ([a], [b]), ([a], [a, a])):
            with self.assertRaises(ValueError):
                align(full, selected)
