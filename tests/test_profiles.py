import unittest
from findings.checks.metabolites import copies, counts


class ProfileTests(unittest.TestCase):
    def test_copies(self):
        rows = [("A", (0,)), ("A", (0,)), ("B", (0,)), ("B", (1,))]
        self.assertEqual(copies(rows), {(0,): {"A": 2, "B": 1}, (1,): {"B": 1}})

    def test_counts(self):
        def person(label, metabolites, blood):
            return label, (metabolites,) * 50 + (blood,) * 17

        people, *_, ill, blood, scaled, once = counts([
            person("Control", 1, 0), person("Non-severe", 2, 0), person("Non-severe", 2, 1), person("Severe", 3, 0), person("Critical", 3, 0),
        ])
        self.assertEqual(people, "5 people, 3 different sets of metabolite values")
        self.assertTrue(ill.endswith("1 sets in 2 people, each at least 2 times, 1 under both labels"))
        self.assertTrue(blood.endswith("2 sets of blood results, 1 of the 1 metabolite sets come with more than one"))
